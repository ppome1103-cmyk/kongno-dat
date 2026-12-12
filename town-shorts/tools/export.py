"""Frames + dry dialogue/foley premix + scored music -> clean and captioned MP4."""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from timeline import FPS, SR, parse, require, write


def run(*cmd, cwd=None):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode:
        raise RuntimeError(f"{cmd[0]}: {p.stderr[-1800:]}")
    return p


def ff(*args, cwd=None, level="error"):
    return run("ffmpeg", "-nostdin", "-hide_banner", "-v", level, "-xerror", "-filter_threads", "2",
               *args, cwd=cwd)


def streams(path):
    return json.loads(run("ffprobe", "-v", "error", "-count_frames", "-show_streams",
                          "-of", "json", path).stdout)["streams"]


def duration(s):
    return int(s["duration_ts"])*Fraction(s["time_base"])


def measure(path):
    log = ff("-i", path, "-vn", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json",
             "-f", "null", "-", level="info").stderr
    m = json.JSONDecoder().raw_decode(log[log.rindex("{"):])[0]
    return dict(lufs=m["input_i"], true_peak_dbtp=m["input_tp"])


def check_audio(path, n):
    s, = streams(path)
    require(s["codec_name"] in ("pcm_s16le", "pcm_s24le", "pcm_f32le", "flac"), f"{path.name}: PCM/FLAC")
    require(int(s["sample_rate"]) == SR and s["channels"] == 2, f"{path.name}: 48 kHz stereo")
    require(duration(s)*SR == n*SR//FPS, f"{path.name}: expected {n*SR//FPS} samples per channel")


def faststart(path):
    with path.open("rb") as fp:
        while header := fp.read(8):
            size, tag = struct.unpack(">I4s", header)
            head = 8
            if size == 1:
                size, head = struct.unpack(">Q", fp.read(8))[0], 16
            if tag == b"moov":
                return True
            if tag == b"mdat" or size < head:
                return False
            fp.seek(size-head, 1)
    return False


def verify(path, n, dims):
    v, a = streams(path)
    require(v["codec_name"] == "h264" and v["pix_fmt"] == "yuv420p", "H.264/yuv420p")
    require((v["width"],v["height"]) == dims and Fraction(v["avg_frame_rate"]) == FPS, "size/fps")
    require(all(v.get(k) == "bt709" for k in ("color_space","color_transfer","color_primaries")), "BT.709")
    require(int(v["nb_read_frames"]) == n and duration(v) == Fraction(n, FPS), "frame count/duration")
    require(a["codec_name"] == "aac" and a["channels"] == 2 and int(a["sample_rate"]) == SR, "AAC")
    require(abs(duration(a)-duration(v)) <= Fraction(1,FPS), "A/V length mismatch")
    require(abs(float(a["start_time"])-float(v["start_time"])) <= 1/FPS, "A/V start mismatch")
    require(faststart(path), "missing faststart")
    ff("-i", path, "-map", "0:v", "-map", "0:a", "-f", "null", "-")
    m = measure(path)
    require(-70 < float(m["true_peak_dbtp"]) <= -1, "silent or decoded peak above -1 dBTP; lower stem gain")
    with path.open("rb") as fh:
        sha = hashlib.file_digest(fh, "sha256").hexdigest()
    print(f"PASS {path.name}: {n}f {dims[0]}x{dims[1]} | {m['lufs']} LUFS {m['true_peak_dbtp']} dBTP")
    return dict(file=path.name, sha256=sha, frames=n, size=dims, faststart=True, **m)


def export(source, frames, dry, music, out):
    plan, legacy = parse(json.loads(source.read_text(encoding="utf-8-sig")))
    require(not legacy, "Import legacy captions into a town/1 plan first")
    n = plan["frames"]
    require({x.name for x in frames.glob("*.png")} == {f"{i:04d}.png" for i in range(1, n+1)},
            "expected only PNG frames 0001.png through the last frame (no holes)")
    dims = None
    for i in range(1, n+1):
        with (frames / f"{i:04d}.png").open("rb") as fh:
            h = fh.read(26)
        require(h[:8] == b"\x89PNG\r\n\x1a\n" and h[24:26] == b"\x08\x02", f"frame {i}: use RGB 8-bit PNG")
        wh = struct.unpack(">II", h[16:24])
        dims = dims or wh
        require(wh == dims and wh[0]%2 == wh[1]%2 == 0 and wh[0]*16 == wh[1]*9, f"frame {i}: dimensions")
    require(dry != music, "use separate stems; do not duplicate a mix")
    check_audio(dry, n)
    check_audio(music, n)
    require(float(measure(music)["true_peak_dbtp"]) > -70, "music stem appears silent")
    if plan["captions"]:
        family = run("fc-match", "-f", "%{family}", "Noto Sans CJK KR:style=Bold").stdout
        require("Noto Sans CJK KR" in family, "install Noto Sans CJK KR or adapt the ASS style + check")
    write(plan, out)
    mix = out / "mix.wav"
    ff("-i", dry, "-i", music, "-filter_complex", "amix=inputs=2:duration=longest:normalize=0",
       "-c:a", "pcm_f32le", mix)
    check_audio(mix, n)
    require(float(measure(mix)["true_peak_dbtp"]) <= -1, "lower premix gain; keep at least 1 dBTP headroom")
    report = []
    for name in ("clean", "master"):
        vf = "scale=in_range=full:out_color_matrix=bt709:out_range=tv,format=yuv420p"
        vf += ",setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709"
        if name == "master" and plan["captions"]:
            vf = "ass=captions.ass," + vf
        path = out / (name+".mp4")
        ff("-framerate", str(FPS), "-start_number", "1", "-i", str(frames/"%04d.png"), "-i", mix,
           "-map", "0:v:0", "-map", "1:a:0", "-vf", vf, "-c:v", "libx264", "-threads", "3",
           "-preset", "fast", "-crf", "17", "-g", "60", "-color_primaries", "bt709",
           "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "aac", "-ar", str(SR),
           "-b:a", "192k", "-movflags", "+faststart", "-map_metadata", "-1", path, cwd=out)
        report.append(verify(path, n, dims))
    (out/"qc.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ("plan", "frames", "dry", "music", "out"):
        ap.add_argument(name, type=Path)
    args = ap.parse_args()
    export(*(x.resolve() for x in (args.plan, args.frames, args.dry, args.music, args.out)))
