"""Eye lead, eye-height dolly and synchronized music gate. Pure Python 3.11+.

One cue per continuous shot; all animation times are zero-based frame positions.
The adapter works on a COPY of a Town Story / Bounce Scene.bake(30) dictionary.
"""
from array import array
from contextlib import ExitStack
from copy import deepcopy
from dataclasses import dataclass
from math import atan2, degrees, radians
from pathlib import Path
import sys
import wave

FPS = 30
RATE = 48000
SAMPLES = RATE // FPS


def clamp(n, lo=0.0, hi=1.0):
    return max(lo, min(hi, n))


def smooth(n, a, b):
    x = clamp((n-a)/(b-a))
    return x*x*(3-2*x)


@dataclass(frozen=True)
class Cue:
    """Default: a 96-frame exercise. These are timing controls, not scene scale."""
    descend: tuple = (6, 28)
    rise: tuple = (33, 42)
    settle: tuple = (45, 56)
    rebound: float = 0.52
    band: tuple = (0.60, 0.78)
    eye0: int = 61
    eye_frames: int = 4
    head_lag: int = 3
    head_frames: int = 20

    def __post_init__(self):
        a, b, c, d, e, f = (*self.descend, *self.rise, *self.settle)
        if not 0 <= a < b <= c < d <= e < f:
            raise ValueError("Expected three ordered camera moves")
        lo, hi = self.band
        if not (0 <= lo < hi <= 1 and 0 <= self.rebound <= 1):
            raise ValueError("Invalid normalized height range")
        if min(self.eye_frames, self.head_frames, self.head_lag) <= 0 or self.eye0 < 0:
            raise ValueError("Invalid eye/head timing")

    def depth(self, frame):
        """0 = normal height, 1 = low. A short lift exposes the upper room again."""
        return clamp(smooth(frame, *self.descend)
                     - self.rebound * smooth(frame, *self.rise)
                     + self.rebound * smooth(frame, *self.settle))

    def gains(self, frame):
        """Linear amplitudes: uninterrupted music transport, ordinary room, low scene."""
        low = smooth(self.depth(frame), *self.band)
        return (1-low)**1.28, 1-0.95*low, low

    def look(self, frame, delta_deg, eye_range=20.0, neck_limit=72.0):
        """Relative yaw in degrees and bounded local eye-X offset, in [-1,1].

        Neutral facing is +Y, so positive yaw turns toward local -X. Normalize
        across the signed angle seam before interpolating the shorter arc.
        """
        if eye_range <= 0 or not 0 < neck_limit < 180:
            raise ValueError("Invalid rig range")
        delta = (delta_deg+180) % 360-180
        eyes = smooth(frame, self.eye0, self.eye0+self.eye_frames)
        h0 = self.eye0 + self.head_lag
        head = smooth(frame, h0, h0+self.head_frames)
        turn = clamp(delta, -neck_limit, neck_limit)*head
        pupil = clamp((turn-delta*eyes)/eye_range, -1, 1)
        return turn, pupil


def direct_town(bake, names, *, drop, cue=Cue(), aim_fraction=0.15, floor=0.30,
                target_xy=None, start0=0, end0=None):
    """Return (edited bake, pupil map per frame) for one shot [start0,end0).

    The input units are preserved. Use an upright rig with its neutral head
    facing +Y, radians for joint angles. A camera aimed at the actor by default
    is the look target; target_xy overrides it. No private rig is imported.
    """
    n = len(bake["frames"])
    end0 = n if end0 is None else end0
    if bake.get("fps") != FPS or not 0 <= start0 < end0 <= n:
        raise ValueError("Expected 30 fps and a valid shot range")
    if drop <= 0 or not 0 <= aim_fraction <= 1:
        raise ValueError("Check dolly distance and aim fraction")
    if isinstance(names, str):
        names = [names]
    names = tuple(dict.fromkeys(names))
    if not names:
        raise ValueError("Select at least one actor")
    result = {k: deepcopy(v) for k, v in bake.items() if k != "frames"}
    result["frames"] = [deepcopy(f) for f in bake["frames"]]
    pupils = [{} for _ in range(n)]
    for i in range(start0, end0):
        fr = result["frames"][i]
        c = fr["cam"]
        k = i-start0
        dz = drop*cue.depth(k)
        x, y, z = c["pos"]
        if z-dz < floor:
            raise ValueError(f"Camera crosses floor at frame {i}; reduce drop")
        c["pos"] = (x, y, z-dz)
        tx, ty, tz = c["target"]
        c["target"] = (tx, ty, tz-aim_fraction*dz)
        gx, gy = (x, y) if target_xy is None else target_xy
        for name in names:
            a = fr["actors"][name]
            if not a.get("vis", True):
                continue
            ax, ay, _ = a["loc"]
            if abs(gx-ax)+abs(gy-ay) < 1e-8:
                raise ValueError("Target lies on the actor's vertical axis")
            joints = a["joints"]
            hx, hy, hz = joints["Head"]
            base = a["yaw"] + joints["Torso"][2] + hz
            yaw = atan2(ax-gx, gy-ay)
            extra, pupil = cue.look(k, degrees(yaw-base))
            joints["Head"] = [hx, hy, hz+radians(extra)]
            pupils[i][name] = pupil
    return result, pupils


def gate_wav(music, room, low, out, *, cue=Cue(), start0=0, end0=None):
    """Gate aligned stereo PCM16 WAVs. No resampling, track restart or overwrite.

    Use a fresh output path. dry.wav contains room + low, never music. Add
    dialogue and unaffected Foley to dry.wav in the editor before export.
    """
    with ExitStack() as stack:
        src = [stack.enter_context(wave.open(str(p), "rb")) for p in (music, room, low)]
        size = src[0].getnframes()
        fmt = (2, 2, RATE, size, "NONE")
        if not size or size % SAMPLES or any(tuple(w.getparams()[:5]) != fmt for w in src):
            raise ValueError("Need equal, frame-aligned 48 kHz stereo PCM16 WAVs")
        end0 = size//SAMPLES if end0 is None else end0
        if not 0 <= start0 < end0 <= size//SAMPLES:
            raise ValueError("Invalid audio shot range")
        out = Path(out)
        out.mkdir(parents=True, exist_ok=False)
        dst = [stack.enter_context(wave.open(str(out/name), "wb"))
               for name in ("music.wav", "dry.wav")]
        for w in dst:
            w.setparams((*fmt, "not compressed"))
        # Gain interpolation at sample rate, not 30 Hz volume jumps.
        for frame in range(size//SAMPLES):
            rows = [array("h", w.readframes(SAMPLES)) for w in src]
            if any(len(row) != SAMPLES*2 for row in rows):
                raise ValueError("Truncated WAV")
            if sys.byteorder == "big":
                for row in rows:
                    row.byteswap()
            m, r, b = rows
            for j in range(SAMPLES):
                gm, gr, gb = cue.gains(frame-start0+j/SAMPLES) if start0 <= frame < end0 else (1,1,0)
                # Fade back to the ordinary bed over 8 ms at an internal shot cut.
                if frame == end0-1 and end0 < size//SAMPLES:
                    kf = smooth(j, SAMPLES-384, SAMPLES-1)
                    gm, gr, gb = gm+(1-gm)*kf, gr+(1-gr)*kf, gb*(1-kf)
                for k in (2*j, 2*j+1):
                    m[k] = round(m[k]*gm)
                    dry = round(r[k]*gr+b[k]*gb)
                    if not -32768 <= dry <= 32767:
                        raise ValueError(f"Audio clipping at frame {frame}; lower room/low gains")
                    r[k] = dry
            for w, row in zip(dst, (m,r)):
                if sys.byteorder == "big":
                    row.byteswap()
                w.writeframesraw(row.tobytes())
