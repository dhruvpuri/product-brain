# Tests for the readable report (cite resolution, route wording, triage sections) and the comparison tables,
# on a small made-up notebook and made-up results. No model, no network.
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from brain import db
from eval import compare, report


def notebook():
    conn = db.connect(":memory:")
    node = db.get_or_create_node(conn, "feature", "scoped label")
    evidence = db.add_evidence(conn, "ui", "/o/r/labels#form", "v28.4.0", "Exclusive option " + "x " * 300, file="work/screens/a.png")
    fact = db.add_fact(conn, node, "says", "Exclusive option", evidence, value="The form has an Exclusive option.")
    return conn, evidence, fact


class CiteTest(unittest.TestCase):
    def test_evidence_fact_and_code_cites_say_what_they_point_at(self) -> None:
        conn, evidence, fact = notebook()
        text = report.describe_cite(conn, f"evidence:{evidence}")
        self.assertIn("screen, /o/r/labels#form, v28.4.0, screenshot work/screens/a.png", text)
        self.assertLessEqual(len(text.split("Excerpt: ")[1]), report.EXCERPT + 5)
        self.assertIn("The form has an Exclusive option. (from screen", report.describe_cite(conn, f"fact:{fact}"))
        self.assertEqual(report.describe_cite(conn, "code:a/b.go:3-9@v28.0.0"), "code: a/b.go, lines 3 to 9, v28.0.0")
        self.assertIn("not found", report.describe_cite(conn, "fact:999"))

    def test_route_in_words_joins_steps_once_in_order(self) -> None:
        route = [{"command": "python -m brain facts a ; python -m brain search a"}, {"command": "git -C sources/gitea grep x"},
                 {"command": "python -m brain try --intent i"}, {"command": "python -m brain facts b"}]
        self.assertEqual(report.route_in_words(route), "stored facts, then text search, then code, then tried it in the app")


class SectionTest(unittest.TestCase):
    def run_of(self, answer: dict) -> dict:
        return {"id": "Q1", "question": "q?", "answer": answer, "route": [], "turns": 3, "seconds": 5.0, "cost_usd": 0.0123}

    def test_unknown_lists_what_was_searched_and_needs_a_person_gives_the_question(self) -> None:
        conn, _, _ = notebook()
        unknown = "\n".join(report.question_section(conn, self.run_of({"status": "unknown", "answer": "a", "searched": ["looked here"], "claims": []})))
        self.assertIn("Outcome: Unknown", unknown)
        self.assertIn("- looked here", unknown)
        bare = "\n".join(report.question_section(conn, self.run_of({"status": "unknown", "searched": ["x"]})))
        self.assertNotIn("Answer:", bare)
        asked = "\n".join(report.question_section(conn, self.run_of({"status": "needs_human", "answer": "a", "question_for_human": "Who decides?", "claims": []})))
        self.assertIn("Question to ask a person: Who decides?", asked)
        self.assertIn("Cost: $0.012, 3 steps", asked)

    def test_triage_section_splits_the_not_checked_sentence(self) -> None:
        conn, _, fact = notebook()
        run = {"number": 7, "verdict": "duplicate", "duplicate_of": 3, "note": None, "route": [], "turns": 1, "seconds": 1, "cost_usd": 0.01,
               "answer": {"answer": "duplicate of #3: same symptom. Not checked: version 1.2.", "claims": [{"text": "c", "cites": [f"fact:{fact}"]}]}}
        text = "\n".join(report.triage_section(conn, run, "Title"))
        self.assertIn("Verdict: Duplicate of #3", text)
        self.assertIn("Reason: same symptom.", text)
        self.assertIn("\nNot checked: version 1.2.", text)

    def test_a_dropped_contradiction_is_not_printed_but_a_kept_one_is(self) -> None:
        conn, _, fact = notebook()
        claims = [{"text": "a", "cites": [f"fact:{fact}"], "contradicts": f"fact:{fact}"},
                  {"text": "b", "cites": [f"fact:{fact}"], "contradicts": f"fact:{fact}"}]
        checks = [{"accepted": False, "reasons": ["r"], "notes": ["claim 2: the link to fact:1 was dropped because it does not really contradict that fact"]},
                  {"accepted": True, "reasons": [], "notes": ["claim 1: the link to fact:1 was dropped because it does not really contradict that fact"]}]
        run = {**self.run_of({"status": "answered", "answer": "a", "claims": claims}), "answer_checks": checks}
        text = "\n".join(report.question_section(conn, run))
        self.assertEqual(text.count("Disagrees with"), 1)
        self.assertLess(text.index("2. b"), text.index("Disagrees with"))
        del run["answer_checks"]
        self.assertEqual("\n".join(report.question_section(conn, run)).count("Disagrees with"), 2)

    def test_triage_report_starts_with_a_summary_table(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            conn, _, _ = notebook()
            runs = Path(folder)
            (runs / "n").mkdir()
            for number, verdict, dup in ((2, "regression", None), (1, "duplicate", 9)):
                run = {"number": number, "verdict": verdict, "duplicate_of": dup, "note": None, "route": [], "turns": 1, "seconds": 1,
                       "cost_usd": 0.01, "answer": {"answer": f"{verdict}: why.", "claims": []}}
                (runs / "n" / f"{number}.json").write_text(json.dumps(run), encoding="utf-8")
            bugs = runs / "bugs.json"
            bugs.write_text(json.dumps([{"number": 1, "title": "One"}, {"number": 2, "title": "Two"}]), encoding="utf-8")
            with mock.patch.object(report.db, "connect", return_value=conn):
                text = report.build("n", "T", True, bugs, runs)
        self.assertTrue(text.startswith("# T\n\n| Report | Title | Verdict |\n| --- | --- | --- |\n| #1 | One | Duplicate of #9 |\n| #2 | Two | Regression |\n\n## Report #1"))


class CompareTest(unittest.TestCase):
    def test_kind_table_with_totals_and_cost_and_question_table(self) -> None:
        a = {"table": {"x": {"correct": 1, "total": 2}, "y": {"correct": 1, "total": 1}},
             "questions": [{"id": "Q1", "kind": "x", "correct": True, "cost_usd": 0.1}, {"id": "Q2", "kind": "x", "correct": False, "cost_usd": 0.3},
                           {"id": "Q3", "kind": "y", "correct": True, "cost_usd": 0.2}]}
        b = {"table": {"x": {"correct": 0, "total": 1}}, "questions": [{"id": "Q1", "kind": "x", "correct": False, "cost_usd": 0.5}]}
        out = compare.tables({"A": a, "B": b})
        self.assertIn("| x | 1 / 2 | 0 / 1 |", out)
        self.assertIn("| y | 1 / 1 | - |", out)
        self.assertIn("| **Total** | 2 / 3 | 0 / 1 |", out)
        self.assertIn("| Mean cost USD | 0.2 | 0.5 |", out)
        self.assertIn("| Q1 | x | yes | no |", out)
        self.assertIn("| Q3 | y | yes | - |", out)


if __name__ == "__main__":
    unittest.main()
