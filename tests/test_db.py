# Tests for brain/db.py on an in-memory database: the quote rule, evidence dedupe and refresh, vocab checks.
import unittest

from brain import db

RELEASE = "v28.0.0"


class DbTest(unittest.TestCase):
    def setUp(self) -> None:
        self.conn = db.connect(":memory:")
        self.node = db.get_or_create_node(self.conn, "feature", "label management")

    def evidence(self, text: str = "Labels have a mandatory name,\n a mandatory color.", source: str = "doc") -> int:
        return db.add_evidence(self.conn, source, "page#x", RELEASE, text)

    def test_fact_whose_quote_is_not_in_the_evidence_is_refused(self) -> None:
        with self.assertRaisesRegex(ValueError, "quote not found"):
            db.add_fact(self.conn, self.node, "says", "labels are optional", self.evidence(), value="x")

    def test_quote_is_compared_after_collapsing_whitespace(self) -> None:
        fact_id = db.add_fact(self.conn, self.node, "says", "mandatory name, a mandatory", self.evidence(), value="x")
        fact = db.get_fact(self.conn, fact_id)
        self.assertEqual((fact["confidence"], fact["valid_from"], fact["last_verified"], fact["status"]), (0.6, RELEASE, RELEASE, "active"))

    def test_confidence_follows_the_evidence_source(self) -> None:
        fact_id = db.add_fact(self.conn, self.node, "says", "mandatory name", self.evidence(source="code"), value="x")
        self.assertEqual(db.get_fact(self.conn, fact_id)["confidence"], 0.7)

    def test_same_fact_twice_is_one_fact(self) -> None:
        evidence_id = self.evidence()
        first = db.add_fact(self.conn, self.node, "says", "mandatory name", evidence_id, value="x")
        self.assertEqual(db.add_fact(self.conn, self.node, "says", "mandatory name", evidence_id, value="x"), first)

    def test_unknown_predicate_node_kind_and_shape_are_refused(self) -> None:
        evidence_id = self.evidence()
        with self.assertRaises(ValueError):
            db.add_fact(self.conn, self.node, "likes", "mandatory name", evidence_id, value="x")
        with self.assertRaises(ValueError):
            db.get_or_create_node(self.conn, "colour", "red")
        with self.assertRaises(ValueError):
            db.add_fact(self.conn, self.node, "says", "mandatory name", evidence_id)

    def test_same_evidence_captured_twice_is_one_row(self) -> None:
        self.assertEqual(self.evidence(), self.evidence())
        self.assertEqual(db.count_evidence(self.conn, RELEASE), {"doc": 1})

    def test_changed_evidence_updates_text_hash_and_search_index(self) -> None:
        evidence_id = self.evidence("old words here")
        before = db.get_evidence(self.conn, evidence_id)["sha256"]
        self.assertEqual(self.evidence("new words here"), evidence_id)
        self.assertNotEqual(db.get_evidence(self.conn, evidence_id)["sha256"], before)
        self.assertEqual(db.search_evidence(self.conn, ["old"], RELEASE, None, 5), [])
        self.assertEqual(len(db.search_evidence(self.conn, ["new"], RELEASE, None, 5)), 1)

    def test_procedure_saved_twice_counts_a_use(self) -> None:
        first = db.save_procedure(self.conn, "intent", "procedures/a.py", RELEASE)
        self.assertEqual(db.save_procedure(self.conn, "intent", "procedures/a.py", RELEASE), first)
        self.assertEqual(db.find_procedure(self.conn, first)["uses"], 2)


if __name__ == "__main__":
    unittest.main()
