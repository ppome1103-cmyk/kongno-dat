"""Offline checks for shot coverage, timing conversions and legacy inputs."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from timeline import frame, parse, stamp, write


class Tests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((Path(__file__).resolve().parents[1] / "templates/episode.json")
                               .read_text(encoding="utf-8"))

    def test_frame_math(self):
        self.assertEqual(frame("0.05"), 2)
        self.assertEqual(stamp(32), "00:00:01,066")
        self.assertEqual(stamp(32, True), "0:00:01.06")

    def test_legacy(self):
        old = {"duration": 1, "subtitles": [[0, .5, "하나"], dict(start=.5, end=1, text="둘")]}
        plan, legacy = parse(old)
        self.assertTrue(legacy)
        self.assertEqual(plan["captions"][1], dict(start0=15, end0=30, text="둘"))

    def test_gap(self):
        self.data["shots"][1]["start0"] += 1
        with self.assertRaisesRegex(ValueError, "gap"):
            parse(self.data)

    def test_overlap(self):
        self.data["captions"][1]["start0"] = 24
        with self.assertRaisesRegex(ValueError, "overlap"):
            parse(self.data)

    def test_unsafe_caption(self):
        self.data["captions"][0]["text"] = r"{\an8}제목"
        with self.assertRaisesRegex(ValueError, "markup"):
            parse(self.data)

    def test_write_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "result"
            plan, legacy = parse(self.data)
            write(plan, target, legacy)
            self.assertIn("B,33,72,51200,115200", (target/"cuts.csv").read_text(encoding="utf-8-sig"))
            self.assertIn(r"{\pos(520,1375)}", (target/"captions.ass").read_text(encoding="utf-8"))
            with self.assertRaises(FileExistsError):
                write(plan, target, legacy)


if __name__ == "__main__":
    unittest.main()
