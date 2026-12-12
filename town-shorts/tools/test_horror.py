"""No engine, network, or Blender required. Run with Python 3.11+."""
from math import atan2, radians
from pathlib import Path
import struct
import tempfile
import unittest
import wave

from horror_motion import Cue, direct_town, gate_wav, SAMPLES, RATE


def frame():
    a = {"loc": (1,0,0), "yaw": radians(31), "joints": {"Head":[0,0,0], "Torso":[0,0,0]}}
    return {"cam":{"pos":(0,6,5), "target":(0,0,3)}, "actors":{"test":a}}


class Checks(unittest.TestCase):
    def test_threshold(self):
        c = Cue()
        for f, m in [(0,1), (28,0), (42,1), (56,0)]:
            self.assertAlmostEqual(c.gains(f)[0], m)
        self.assertTrue(all(0 <= v <= 1 for j in range(960) for v in c.gains(j/10)))
        with self.assertRaises(ValueError):
            Cue(rise=(1, 5))

    def test_order_and_angle(self):
        c = Cue()
        self.assertEqual(c.look(61, -40), (0, 0))
        self.assertEqual(c.look(63, -40), (0, 1))
        self.assertEqual(c.look(84, -40), (-40, 0))
        self.assertEqual(c.look(90, 350), (-10, 0))
        self.assertEqual(c.look(90, 110), (72, -1))

    def test_bake_copy_and_trim(self):
        src = {"fps":30, "frames":[frame() for _ in range(106)]}
        edit, eyes = direct_town(src, ["test"], drop=1.5, start0=5, end0=101)
        self.assertEqual(src["frames"][50], frame())
        self.assertEqual(edit["frames"][101], frame())
        self.assertEqual(edit["frames"][33]["cam"]["pos"], (0,6,3.5))
        self.assertGreater(eyes[68]["test"], 0)
        a = edit["frames"][100]["actors"]["test"]
        self.assertAlmostEqual(a["yaw"]+a["joints"]["Head"][2], atan2(1,6))
        with self.assertRaises(ValueError):
            direct_town(src, "test", drop=5)

    def test_sound(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)
            inputs = [p/name for name in ("a.wav", "b.wav", "c.wav")]
            for path, value in zip(inputs, (900, 2000, 4000)):
                with wave.open(str(path), "wb") as w:
                    w.setparams((2,2,RATE,0,"NONE",""))
                    w.writeframes(struct.pack("<hh",value,-value) * (SAMPLES*7))
            cue = Cue(descend=(0,1), rise=(2,3), settle=(4,5))
            gate_wav(*inputs, p/"out", cue=cue)
            for name, expected in (("music", [900,0,900,0]), ("dry", [2000,4100,2000,4100])):
                with wave.open(str(p/"out"/(name+".wav"))) as w:
                    self.assertEqual(w.getnframes(), 7*SAMPLES)
                    for f, value in zip([0,1,3,5], expected):
                        w.setpos(f*SAMPLES)
                        self.assertEqual(struct.unpack("<hh", w.readframes(1)), (value,-value))
            with self.assertRaises(FileExistsError):
                gate_wav(*inputs, p/"out", cue=cue)


if __name__ == "__main__":
    unittest.main()
