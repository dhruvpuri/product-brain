# Tests for facts, context, search and correct: release filtering and replacing a fact.
import os
import unittest
from unittest import mock

from brain import correct, db, recall, search, switches

R1, R2 = "v28.0.0", "v28.4.0"


class RecallTest(unittest.TestCase):
    def setUp(self) -> None:
        self.conn = db.connect(":memory:")
        db.meta_set(self.conn, "current_release", R2)
        self.node = db.get_or_create_node(self.conn, "feature", "label filter")

    def add(self, release: str, text: str, source: str = "doc", origin: str = "build") -> int:
        evidence_id = db.add_evidence(self.conn, source, f"loc-{text}", release, text)
        return db.add_fact(self.conn, self.node, "says", text, evidence_id, value=text, origin=origin)

    def statements(self, as_of: str | None = None) -> list[str]:
        return [f["statement"] for f in recall.facts(self.conn, ["filter"], as_of)["facts"]]

    def test_default_view_shows_only_facts_rechecked_at_the_current_release(self) -> None:
        self.add(R1, "filter matches any label")
        still_true = self.add(R1, "filter takes names")
        self.conn.execute("UPDATE fact SET last_verified = ? WHERE id = ?", (R2, still_true))
        self.assertEqual(self.statements(), ["label filter: filter takes names"])

    def test_as_of_returns_facts_valid_at_that_release(self) -> None:
        old = self.add(R1, "filter matches any label")
        db.retire_fact(self.conn, old, R2)  # valid_to = R2: held up to, not including, R2
        self.add(R2, "filter matches all labels")
        self.assertEqual(self.statements(R1), ["label filter: filter matches any label"])
        self.assertEqual(self.statements(R2), ["label filter: filter matches all labels"])

    def test_a_held_fact_is_not_current_and_not_visible_as_of_the_current_release(self) -> None:
        self.add(R1, "filter held for checking")
        carried = self.add(R1, "filter carried forward")
        self.conn.execute("UPDATE fact SET last_verified = ? WHERE id = ?", (R2, carried))
        self.assertEqual(self.statements(), ["label filter: filter carried forward"])
        self.assertEqual(self.statements(R2), ["label filter: filter carried forward"])
        self.assertEqual(len(self.statements(R1)), 2)
        self.assertNotIn("label filter: filter held for checking", self.statements())
        self.assertNotIn("label filter: filter held for checking", self.statements(R2))

    def test_graph_off_refuses_facts(self) -> None:
        with mock.patch.dict(os.environ, {"BRAIN_OFF": "graph"}), self.assertRaises(switches.Refused):
            recall.facts(self.conn, ["filter"], None)

    def test_correct_retires_the_fact_and_adds_a_human_one_that_outranks_it(self) -> None:
        old = self.add(R2, "filter matches any label")
        result = correct.correct(self.conn, old, "filter matches all labels", "QA lead")
        self.assertEqual(db.get_fact(self.conn, old)["status"], "retired")
        new = db.get_fact(self.conn, result["new_fact"])
        self.assertEqual((new["origin"], new["confidence"], new["evidence_source"]), ("human", 1.0, "human"))
        self.assertEqual(self.statements(), ["label filter: filter matches all labels"])

    def test_context_stops_at_the_budget_and_prefers_trusted_facts(self) -> None:
        self.add(R2, "filter from docs")
        self.add(R2, "filter from code", source="code")
        everything = recall.context(self.conn, ["filter"], 1000, None)
        self.assertEqual(everything["facts"][0]["source"], "code")
        tight = recall.context(self.conn, ["filter"], everything["tokens_used"] - 1, None)
        self.assertEqual(len(tight["facts"]), 1)

    def test_unknown_release_is_refused(self) -> None:
        with self.assertRaises(switches.Refused):
            recall.facts(self.conn, ["filter"], "v1.0.0")


if __name__ == "__main__":
    unittest.main()
