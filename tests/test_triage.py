# Tests for the triager's verdict parsing and the triage scoring arithmetic. No model, no network.
import json
import tempfile
import unittest
from pathlib import Path

from agents import triage
from eval import score_triage


class VerdictTest(unittest.TestCase):
    def test_prefixes(self) -> None:
        self.assertEqual(triage.parse_verdict("duplicate of #34548: same crash"), ("duplicate", 34548))
        self.assertEqual(triage.parse_verdict("  regression: worked in 28.0.0"), ("regression", None))
        self.assertEqual(triage.parse_verdict("expected: scoped labels are exclusive"), ("expected", None))

    def test_anything_else_has_no_verdict(self) -> None:
        for text in ("Duplicate of #1: x", "This is a duplicate of #1:", "duplicate of 1: x", "duplicate of #12", ""):
            self.assertEqual(triage.parse_verdict(text), (None, None), text)

    def test_a_duplicate_must_name_a_smaller_number(self) -> None:
        self.assertEqual(triage.check_duplicate(100, "duplicate", 99), ("duplicate", 99, None))
        for named in (100, 101):
            verdict, number, note = triage.check_duplicate(100, "duplicate", named)
            self.assertEqual((verdict, number), (None, None))
            self.assertIn("not an earlier report", note)
        self.assertEqual(triage.check_duplicate(100, "expected", None), ("expected", None, None))

    def test_report_message_uses_only_number_title_body(self) -> None:
        message = triage.report_message({"number": 7, "title": "T", "body": "B", "verdict": "expected"})
        self.assertEqual(message, "Bug report #7: T\n\nB")


def run(verdict: str | None, duplicate_of: int | None = None, tokens: int = 100, cost: float = 0.1, over: bool = False) -> dict:
    return {"verdict": verdict, "duplicate_of": duplicate_of, "output_tokens": tokens, "cost_usd": cost, "over_budget": over}


class ScoreTest(unittest.TestCase):
    def test_duplicate_needs_the_number_too(self) -> None:
        key = {"number": 1, "verdict": "duplicate", "duplicate_of": 5}
        self.assertTrue(score_triage.grade(key, run("duplicate", 5))["correct"])
        self.assertFalse(score_triage.grade(key, run("duplicate", 6))["correct"])
        self.assertFalse(score_triage.grade(key, run("expected"))["correct"])
        self.assertFalse(score_triage.grade(key, run(None))["correct"])

    def test_other_verdicts_ignore_the_number(self) -> None:
        self.assertTrue(score_triage.grade({"number": 2, "verdict": "expected", "duplicate_of": None}, run("expected"))["correct"])

    def test_summary_arithmetic_and_misses(self) -> None:
        graded = [{"expected": "duplicate", "correct": True, "output_tokens": 100, "cost_usd": 0.1, "over_budget": False},
                  {"expected": "duplicate", "correct": False, "output_tokens": 300, "cost_usd": 0.3, "over_budget": True},
                  {"expected": "regression", "correct": True, "output_tokens": 200, "cost_usd": 0.2, "over_budget": False}]
        summary = score_triage.summarize(graded)
        self.assertEqual(summary["per_verdict"], {"duplicate": {"correct": 1, "total": 2}, "regression": {"correct": 1, "total": 1}})
        self.assertEqual((summary["correct"], summary["total"], summary["mean_output_tokens"], summary["mean_cost_usd"], summary["over_budget"]),
                         (2, 3, 200, 0.2, 1))

    def test_score_reads_run_files_for_asked_reports_only(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "t").mkdir()
            (Path(folder) / "t" / "1.json").write_text(json.dumps(run("duplicate", 5)))
            key = [{"number": 1, "verdict": "duplicate", "duplicate_of": 5}, {"number": 2, "verdict": "expected", "duplicate_of": None}]
            graded = score_triage.score("t", key, Path(folder))
        self.assertEqual([g["number"] for g in graded], [1])
        self.assertIn("Correct 1 / 1", score_triage.markdown("t", score_triage.summarize(graded), graded))


if __name__ == "__main__":
    unittest.main()
