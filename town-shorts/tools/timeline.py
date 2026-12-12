"""Validate town/1 or extract legacy Korean subtitles. No media, AI or packages needed."""
import argparse
import csv
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path
import re

FPS, SR = 30, 48000


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def frame(sec):
    return int((Decimal(str(sec)) * FPS).to_integral_value(rounding=ROUND_HALF_UP))


def stamp(f, ass=False):
    unit = 100 if ass else 1000
    s, fraction = divmod(f * unit // FPS, unit)
    h, rem = divmod(s, 3600)
    m, s = divmod(rem, 60)
    if ass:
        return f"{h}:{m:02}:{s:02}.{fraction:02}"
    return f"{h:02}:{m:02}:{s:02},{fraction:03}"


def parse(data):
    schema = data.get("schema")
    require(schema in (None, "town/1"), "unknown schema")
    legacy = schema is None
    if legacy:
        require("subtitles" in data, "legacy: missing subtitles (seconds)")
        require(data.get("fps", data.get("frame_rate", FPS)) == FPS, "legacy: expected 30 fps")
        require(data.get("sample_rate", data.get("sampleRate", SR)) == SR, "legacy: expected 48 kHz")
        n = data.get("frames", data.get("frame_count"))
        if n is None:
            n = frame(data["duration"])
        if "duration" in data:
            require(n == frame(data["duration"]), "frames vs duration")
        captions = []
        for row in data["subtitles"]:
            a, b, text = (row["start"], row["end"], row["text"]) if isinstance(row, dict) else row
            captions.append(dict(start0=frame(a), end0=frame(b), text=text))
        data = dict(fps=FPS, frames=n, sample_rate=SR, captions=captions)
    require(data["fps"] == FPS and data["sample_rate"] == SR, "expected 30 fps / 48 kHz")
    n = data["frames"]
    require(type(n) is int and n > 0, "frames must be a positive integer")
    for key in (["captions"] if legacy else ["captions", "shots"]):
        prev, ids = 0, set()
        for i, row in enumerate(data[key]):
            a, b = row["start0"], row["end0"]
            where = f"{key}[{i}]"
            require(type(a) is type(b) is int and prev <= a < b <= n, f"{where}: range/order/overlap")
            if key == "shots":
                require(a == prev and row["id"] not in ids, f"{where}: gap/duplicate ID")
                require(re.fullmatch(r"[a-zA-Z0-9_-]+", row["id"]), f"{where}: invalid shot ID")
                require(row["view"].strip() and row["action"].strip(), f"{where}: missing direction")
                ids.add(row["id"])
            else:
                y = row.get("y", 1190)
                require(type(y) is int and 0 < y < 1920, f"{where}: y must be on the canvas")
                lines = row["text"].split("\n")
                require(1 <= len(lines) <= 2 and all(x.strip() for x in lines), f"{where}: use 1–2 lines")
                require(not re.search(r"[\\{}<>\x00-\x09\x0b-\x1f]", row["text"]), f"{where}: markup/control")
            prev = b
        if key == "shots":
            require(prev == n, "shots must cover all frames")
    if not legacy:
        for event in data["marks"]:
            require(type(event["at0"]) is int and 0 <= event["at0"] < n, "mark outside timeline")
            require(event["kind"].strip() and event["note"].strip(), "empty mark")
    return data, legacy


def write(data, out, legacy=False):
    out.mkdir(parents=True, exist_ok=False)
    filename = "import.json" if legacy else "plan.json"
    (out / filename).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    srt, ass = [], ["""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,Noto Sans CJK KR,98,&H00FFFFFF,&H00FFFFFF,&H00161010,&H80000000,-1,0,0,0,100,100,0,0,1,8,1,5,100,126,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"""]
    for i, row in enumerate(data["captions"], 1):
        a, b, text = row["start0"], row["end0"], row["text"]
        srt.append(f"{i}\n{stamp(a)} --> {stamp(b)}\n{text}\n")
        text = text.replace("\n", r"\N")
        ass.append(f"Dialogue: 0,{stamp(a, True)},{stamp(b, True)},Main,,0,0,0,,"
                   + r"{\pos(520," + str(row.get("y", 1190)) + ")}" + text)
    for ext, lines in (("srt", srt), ("ass", ass)):
        (out / ("captions." + ext)).write_text("\n".join(lines) + "\n", encoding="utf-8")
    if not legacy:
        with (out / "cuts.csv").open("w", encoding="utf-8-sig", newline="") as fp:
            w = csv.writer(fp)
            w.writerow(["id", "blender_first", "blender_last", "start_sample", "end_sample_exclusive"])
            for shot in data["shots"]:
                a, b = shot["start0"], shot["end0"]
                w.writerow([shot["id"], a+1, b, a*SR//FPS, b*SR//FPS])
    print(f"{'IMPORT' if legacy else 'PLAN'} {data['frames']}f | {len(data['captions'])} captions | {out}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=Path)
    ap.add_argument("out", type=Path, help="new directory")
    args = ap.parse_args()
    plan, imported = parse(json.loads(args.source.read_text(encoding="utf-8-sig")))
    write(plan, args.out, imported)
