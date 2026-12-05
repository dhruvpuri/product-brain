# Tests for the facts step and the row-to-node rule, with the model's reply faked (no model calls).
import json
import unittest

from brain import db
from capture import facts, links, nodes

R = "v28.0.0"
GO_TEXT = "// Doc.\nfunc NewLabel(ctx int) {\n}"


def reply(*rows: dict) -> dict:
    return {"final_text": "Here you go:\n```json\n" + json.dumps({"rows": list(rows)}) + "\n```", "tokens": 100, "seconds": 2.5}


class FactsStepTest(unittest.TestCase):
    def setUp(self) -> None:
        self.conn = db.connect(":memory:")
        self.doc = db.add_evidence(self.conn, "doc", "page#scoped", R, "A scoped label must contain a slash.")
        self.code = db.add_evidence(self.conn, "code", "models/issues/label.go:1-3", R, GO_TEXT)
        self.other = db.add_evidence(self.conn, "code", "models/x/db.go:1-3", R, "func Plumbing() {\n}")
        self.issue = db.add_evidence(self.conn, "issue", "#1", R, "an issue about labels")

    def run_step(self, *rows: dict) -> int:
        return facts.capture(self.conn, R, lambda prompt, message: reply(*rows))

    def good_rows(self) -> list[dict]:
        return [{"id": self.doc, "feature": "scoped label", "statements": [{"text": "Needs a slash.", "quote": "must contain a slash"}]},
                {"id": self.code, "feature": "label management", "statements": []},
                {"id": self.other, "feature": None, "statements": []}]

    def test_good_row_becomes_a_statement_fact_and_a_link_fact(self) -> None:
        written = self.run_step(*self.good_rows())
        self.assertEqual(written, 3)  # doc: statement + link, code: link; the null row writes nothing
        by_predicate = {f["predicate"]: f for f in db.all_facts(self.conn) if f["evidence_id"] == self.doc}
        self.assertEqual((by_predicate["says"]["subject"], by_predicate["says"]["value"]), ("scoped label", "Needs a slash."))
        link = by_predicate["part_of"]
        self.assertEqual((link["subject"], link["object"]), ("page#scoped", "scoped label"))

    def test_refused_quote_is_counted_and_the_step_carries_on(self) -> None:
        rows = self.good_rows()
        rows[0]["statements"].append({"text": "Invented.", "quote": "this is not in the row"})
        self.run_step(*rows)
        self.assertEqual(float(db.meta_get(self.conn, f"facts_refused:{R}")), 1)
        self.assertEqual(len([f for f in db.all_facts(self.conn) if f["value"] == "Invented."]), 0)

    def test_rows_are_marked_done_issue_rows_are_never_sent_and_calls_are_counted(self) -> None:
        sent = []
        facts.capture(self.conn, R, lambda prompt, message: sent.append(message) or reply(*self.good_rows()))
        facts.capture(self.conn, R, lambda prompt, message: sent.append(message) or reply())
        self.assertEqual(len(sent), 1)  # the rerun found nothing left to do
        self.assertNotIn("#1", sent[0])
        self.assertEqual(db.meta_get(self.conn, f"facts_calls:{R}"), "1.0")
        self.assertEqual(db.meta_get(self.conn, f"facts_tokens:{R}"), "100.0")

    def test_unknown_feature_and_unparseable_reply_leave_rows_for_a_rerun(self) -> None:
        self.run_step({"id": self.doc, "feature": "colour", "statements": []})
        self.assertIsNone(db.meta_get(self.conn, f"facts_done:{R}:{self.doc}"))
        facts.capture(self.conn, R, lambda prompt, message: {"final_text": "no json", "tokens": 1, "seconds": 1})
        self.assertEqual(db.meta_get(self.conn, f"facts_failed_calls:{R}"), "1.0")


class RowNodeTest(unittest.TestCase):
    def setUp(self) -> None:
        self.conn = db.connect(":memory:")

    def node_name(self, source: str, locator: str, text: str) -> str:
        row = {"source": source, "locator": locator, "text": text}
        node_id = nodes.row_node(self.conn, row)
        return self.conn.execute("SELECT kind || ' ' || name FROM node WHERE id = ?", (node_id,)).fetchone()[0]

    def test_rule_per_source(self) -> None:
        self.assertEqual(self.node_name("code", "models/issues/label.go:1-3", GO_TEXT), "code models/issues/label.go:NewLabel")
        self.assertEqual(self.node_name("test", "a/label_test.go:1-2", "func TestX(t int) {\n}"), "test a/label_test.go:TestX")
        self.assertEqual(self.node_name("code", "options/label/Default:1-7", "labels:\n - name: x"), "code options/label/Default:Default")
        self.assertEqual(self.node_name("doc", "api-reference:GET /labels", "GET /labels"), "doc api-reference:GET /labels")
        self.assertEqual(self.node_name("ui", "/o/r/labels#new-label-form", "x"), "screen /{owner}/{repo}/labels")

    def test_endpoint_documented_in_its_api_reference_row(self) -> None:
        db.add_evidence(self.conn, "doc", "api-reference:GET /repos/{owner}/{repo}/labels", R, "GET /repos/{owner}/{repo}/labels\nSummary: List")
        self.assertEqual(links.capture(self.conn, R), 1)
        fact = db.all_facts(self.conn)[0]
        self.assertEqual((fact["subject"], fact["predicate"], fact["object"]),
                         ("GET /repos/{owner}/{repo}/labels", "documented_in", "api-reference:GET /repos/{owner}/{repo}/labels"))


if __name__ == "__main__":
    unittest.main()
