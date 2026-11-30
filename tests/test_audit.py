import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills/audit-short-video/scripts"
sys.path.insert(0, str(SCRIPTS))
from audit import compare
from tracks import Cue, Track, lex, load_subtitles

FIXTURE = ROOT / "examples/answer-card"


class AuditTests(unittest.TestCase):
    def cli(self, *args):
        return subprocess.run([sys.executable, str(SCRIPTS / "audit.py"), *map(str, args)],
                              capture_output=True, text=True)

    def test_sample(self):
        args = ["--script", FIXTURE / "approved.txt", "--previous", FIXTURE / "previous.txt",
                "--speech", FIXTURE / "speech.srt", "--speech-source", "simulated",
                "--captions", FIXTURE / "captions.srt"]
        result = self.cli(*args, "--format", "json")
        self.assertEqual(result.returncode, 0, result.stderr)
        speech, captions, mixed = json.loads(result.stdout)["comparisons"]
        self.assertTrue(speech["findings"][0]["previous_line_match"])
        self.assertEqual(speech["findings"][1]["left"]["tokens"], ["3"])
        anchor = speech["findings"][2]["right"]
        self.assertEqual((anchor["kind"], anchor["start_ms"], anchor["end_ms"]), ("anchor", 5800, 8000))
        self.assertEqual(captions["findings"], [])
        self.assertEqual(mixed["findings"][-1]["start_delta_ms"], 800)
        self.assertEqual(self.cli(*args).stdout, (FIXTURE / "report.md").read_text(encoding="utf8"))

    def test_resegmentation(self):
        voice = Track("speech", [Cue("1", "Keep it here", 0, 1000)])
        subs = Track("captions", [Cue("1", "Keep it", 0, 300), Cue("2", "here", 500, 1100)])
        result = compare(voice, subs, set(), 500)
        self.assertEqual(result["findings"], [])
        self.assertEqual(result["comparable_timed_cue_pairs"], 0)

    def test_numeric_and_semantic_tokens(self):
        self.assertEqual(lex("二十三秒！"), lex("２３秒"))
        for left, right in [("3.5s", "35s"), ("5%", "5"), ("-5", "5"), ("mW", "MW"), ("不喝", "喝")]:
            self.assertNotEqual(lex(left), lex(right))

    def test_partial_and_same_source(self):
        args = ["--script", FIXTURE / "approved.txt", "--captions", FIXTURE / "captions.srt"]
        partial = json.loads(self.cli(*args, "--format", "json").stdout)
        self.assertEqual(partial["tracks"], ["script", "captions"])
        self.assertEqual(self.cli(*args, "--speech", FIXTURE / "captions.srt").returncode, 2)

    def test_vtt_and_invalid_cue(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "sample.vtt"
            p.write_text("WEBVTT\n\nNOTE note\n\ncue-id\n00:00.250 --> 00:01.375 align:start\n<i>Stop</i> now.\n")
            self.assertEqual(load_subtitles(p), [Cue("#1", "Stop now.", 250, 1375)])
            p.write_text("1\n00:00:02,000 --> 00:00:01,500\nNo\n")
            with self.assertRaises(ValueError):
                load_subtitles(p)


if __name__ == "__main__":
    unittest.main()
