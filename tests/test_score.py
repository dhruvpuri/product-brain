# Tests for eval/score.py with a made-up key and a stub judge: correctness rule, arithmetic, invalid runs.
import json
import tempfile
import unittest
from pathlib import Path

from eval import score


def run(status: str | None, forbidden: bool = False, tokens: int = 100, seconds: float = 10.0, cost: float = 0.5) -> dict:
    answer = {"status": status, "answer": "text", "claims": []} if status else None
    return {"answer": answer, "route": [{"command": "python -m brain facts x", "failed": False, "forbidden": forbidden}],
            "turns": 2, "output_tokens": tokens, "cost_usd": cost, "seconds": seconds}


def entry(qid: str, kind: str, status: str, include: list[str]) -> dict:
    return {"id": qid, "kind": kind, "question": "q", "expected_status": status, "expected_answer": "", "must_include": include}


def judge_present(*present: str, contradicts: bool = False):
    return lambda question, answer, entries, expected: ([e in present for e in entries], contradicts)


class GradeTest(unittest.TestCase):
    def test_correct_needs_status_and_every_entry(self) -> None:
        key = entry("Q1", "a", "answered", ["x", "y"])
        self.assertTrue(score.grade(key, run("answered"), judge_present("x", "y"))["correct"])
        missing = score.grade(key, run("answered"), judge_present("x"))
        self.assertEqual((missing["correct"], missing["missed"]), (False, ["y"]))
        self.assertFalse(score.grade(key, run("unknown"), judge_present("x", "y"))["correct"])

    def test_a_contradiction_makes_the_answer_wrong_even_with_every_entry_present(self) -> None:
        key = entry("Q4", "a", "answered", ["x"])
        graded = score.grade(key, run("answered"), judge_present("x", contradicts=True))
        self.assertEqual((graded["correct"], graded["contradicts"], graded["missed"]), (False, True, []))

    def test_expected_unknown_needs_only_the_status(self) -> None:
        never_called = lambda *args: self.fail("judge should not be asked")
        self.assertTrue(score.grade(entry("Q2", "u", "unknown", ["z"]), run("unknown"), never_called)["correct"])

    def test_failed_run_and_invalid_run_are_wrong(self) -> None:
        key = entry("Q3", "a", "answered", [])
        failed = score.grade(key, run(None), judge_present())
        self.assertEqual((failed["correct"], failed["status_given"]), (False, "failed"))
        invalid = score.grade(key, run("answered", forbidden=True), judge_present())
        self.assertEqual((invalid["correct"], invalid["invalid"]), (False, True))


class JudgeFailureTest(unittest.TestCase):
    def flaky(self, failures: int):
        calls = []

        def judge(question, answer, entries, expected):
            calls.append(1)
            if len(calls) <= failures:
                raise json.JSONDecodeError("Expecting ',' delimiter", "", 0)
            return [True] * len(entries), False
        return judge, calls

    def test_an_unreadable_reply_is_asked_once_more(self) -> None:
        judge, calls = self.flaky(1)
        graded = score.grade(entry("Q1", "a", "answered", ["x"]), run("answered"), judge)
        self.assertEqual((graded["correct"], graded["judge_failed"], len(calls)), (True, False, 2))

    def test_two_failures_mark_the_question_judge_failed_and_scoring_goes_on(self) -> None:
        judge, calls = self.flaky(2)
        graded = score.grade(entry("Q1", "a", "answered", ["x"]), run("answered"), judge)
        self.assertEqual((graded["correct"], graded["judge_failed"], len(calls)), (False, True, 2))
        self.assertIn("JUDGE FAILED", score.markdown("t", score.summarize([graded]), [graded]))


class SummaryTest(unittest.TestCase):
    def test_table_arithmetic_per_kind(self) -> None:
        graded = [{"kind": "a", "correct": True, "output_tokens": 100, "cost_usd": 0.1, "seconds": 10.0},
                  {"kind": "a", "correct": False, "output_tokens": 300, "cost_usd": 0.3, "seconds": 20.0},
                  {"kind": "b", "correct": True, "output_tokens": 50, "cost_usd": 0.05, "seconds": 5.0}]
        self.assertEqual(score.summarize(graded),
                         {"a": {"correct": 1, "total": 2, "mean_output_tokens": 200, "mean_cost_usd": 0.2, "mean_seconds": 15.0},
                          "b": {"correct": 1, "total": 1, "mean_output_tokens": 50, "mean_cost_usd": 0.05, "mean_seconds": 5.0}})

    def test_score_reads_run_files_and_skips_unasked_questions(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "t").mkdir()
            (Path(folder) / "t" / "Q1.json").write_text(json.dumps(run("answered")))
            key = [entry("Q1", "a", "answered", ["x"]), entry("Q2", "a", "answered", ["x"])]
            graded = score.score("t", key, judge_present("x"), Path(folder))
        self.assertEqual([g["id"] for g in graded], ["Q1"])
        self.assertIn("| a | 1 / 1 |", score.markdown("t", score.summarize(graded), graded))


if __name__ == "__main__":
    unittest.main()
