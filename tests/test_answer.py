# Tests for brain/answer.py: which answers are rejected, and what an accepted answer saves.
import json
import unittest
from unittest import mock

from brain import answer, answer_text, db, gitsrc

R = "v28.0.0"


def stub_session(verdicts: dict | None = None, contradicts: str = "yes", calls: list | None = None):
    """A model session stand-in: every claim supported unless the verdicts dictionary says otherwise."""
    def session(prompt: str, message: str, **kwargs: object) -> dict:
        if calls is not None:
            calls.append(message)
        claims = json.loads(message)["claims"]
        reply = [{"number": c["number"], "verdict": (verdicts or {}).get(c["number"], "supported"), "reason": "because",
                  **({"contradicts": contradicts} if "claimed_to_contradict" in c else {})} for c in claims]
        return {"final_text": json.dumps({"claims": reply})}
    return session


class AnswerTextTest(unittest.TestCase):
    def test_lines_and_json_give_the_same_dictionary(self) -> None:
        lines = "status: unknown\nfeature: label filter\nanswer: Nothing.\nsearched: docs\nsearched: code"
        self.assertEqual(answer_text.parse(lines), {"status": "unknown", "feature": "label filter", "answer": "Nothing.", "searched": ["docs", "code"]})
        self.assertEqual(answer_text.parse('{"status": "unknown"}'), {"status": "unknown"})

    def test_unreadable_lines_are_rejected(self) -> None:
        for bad in ("no colon here", "colour: red"):
            with self.assertRaises(ValueError):
                answer_text.parse(bad)


class AnswerTest(unittest.TestCase):
    def setUp(self) -> None:
        self.conn = db.connect(":memory:")
        db.meta_set(self.conn, "current_release", R)
        node = db.get_or_create_node(self.conn, "feature", "label filter")
        self.doc_id = db.add_evidence(self.conn, "doc", "page#a", R, "filter takes label names")
        self.fact_id = db.add_fact(self.conn, node, "says", "filter takes label names", self.doc_id, value="x")
        self.live_id = db.add_evidence(self.conn, "live", "procedure:1", R, "intent\n{}")

    def run_answer(self, session=None, **fields: object) -> dict:
        payload = {"status": "answered", "feature": "label filter", "answer": "It takes names.", "claims": [], **fields}
        return answer.answer(self.conn, payload, session or stub_session())

    def test_unresolved_cite_is_rejected(self) -> None:
        result = self.run_answer(claims=[{"text": "t", "cites": ["fact:99999"]}])
        self.assertFalse(result["accepted"])
        self.assertIn("fact:99999", result["reasons"][0])

    def test_claim_without_cite_and_answer_without_claims_are_rejected(self) -> None:
        self.assertFalse(self.run_answer(claims=[{"text": "t", "cites": []}])["accepted"])
        self.assertFalse(self.run_answer()["accepted"])

    def test_unknown_needs_searched_and_needs_human_needs_a_question(self) -> None:
        self.assertFalse(self.run_answer(status="unknown", searched=[])["accepted"])
        self.assertFalse(self.run_answer(status="needs_human")["accepted"])
        self.assertTrue(self.run_answer(status="needs_human", question_for_human="Which one?")["accepted"])

    def test_unknown_with_searched_stores_a_not_found_fact(self) -> None:
        result = self.run_answer(status="unknown", searched=["docs: filter limits"])
        self.assertTrue(result["accepted"])
        saved = db.get_fact(self.conn, result["saved_facts"][0])
        self.assertEqual((saved["status"], saved["evidence_source"]), ("not_found", "search"))

    def test_claim_citing_a_fact_is_accepted_and_saves_nothing_new(self) -> None:
        result = self.run_answer(claims=[{"text": "Names work.", "cites": [f"fact:{self.fact_id}"]}])
        self.assertEqual((result["accepted"], result["saved_facts"]), (True, []))

    def test_claim_resting_on_live_evidence_becomes_a_fact(self) -> None:
        result = self.run_answer(claims=[{"text": "Names work.", "cites": [f"evidence:{self.live_id}"]}])
        saved = db.get_fact(self.conn, result["saved_facts"][0])
        self.assertEqual((saved["origin"], saved["value"], saved["confidence"]), ("live", "Names work.", 0.9))

    def test_code_cite_is_checked_stored_and_saved_as_a_fact(self) -> None:
        with mock.patch.object(gitsrc, "read_file", return_value="one\ntwo\nthree"):
            result = self.run_answer(claims=[{"text": "t", "cites": [f"code:a/b.go:2-3@{R}"]}])
            bad = self.run_answer(claims=[{"text": "t", "cites": [f"code:a/b.go:2-9@{R}"]}])
        saved = db.get_fact(self.conn, result["saved_facts"][0])
        self.assertEqual((saved["origin"], saved["evidence_locator"], saved["quote"]), ("live", "a/b.go:2-3", "two\nthree"))
        self.assertFalse(bad["accepted"])

    def test_contradicts_sets_conflicts_with_and_must_name_a_real_fact(self) -> None:
        claim = {"text": "App differs.", "cites": [f"evidence:{self.live_id}"], "contradicts": f"fact:{self.fact_id}"}
        saved = db.get_fact(self.conn, self.run_answer(claims=[claim])["saved_facts"][0])
        self.assertEqual(saved["conflicts_with"], self.fact_id)
        self.assertIsNotNone(db.get_fact(self.conn, self.fact_id))  # both facts stay
        self.assertFalse(self.run_answer(claims=[{**claim, "contradicts": "fact:99999"}])["accepted"])

    def test_two_different_sources_add_the_agreement_bonus(self) -> None:
        both = {"text": "Both agree.", "cites": [f"evidence:{self.live_id}", f"fact:{self.fact_id}"]}
        alone = {"text": "Alone.", "cites": [f"evidence:{self.live_id}"]}
        both_fact = db.get_fact(self.conn, self.run_answer(claims=[both])["saved_facts"][0])
        alone_fact = db.get_fact(self.conn, self.run_answer(claims=[alone])["saved_facts"][0])
        self.assertEqual((alone_fact["confidence"], both_fact["confidence"]), (0.9, 0.95))

    def test_code_cite_to_a_missing_file_is_rejected(self) -> None:
        with mock.patch.object(gitsrc, "read_file", return_value=None):
            result = self.run_answer(claims=[{"text": "t", "cites": [f"code:nope.go:1-2@{R}"]}])
        self.assertFalse(result["accepted"])


class SupportCheckTest(unittest.TestCase):
    def setUp(self) -> None:
        self.conn = db.connect(":memory:")
        db.meta_set(self.conn, "current_release", R)
        node = db.get_or_create_node(self.conn, "feature", "label filter")
        self.doc = db.add_evidence(self.conn, "doc", "page#a", R, "filter takes label names " + "x" * 5000)
        self.fact = db.add_fact(self.conn, node, "says", "filter takes label names", self.doc, value="Names work.")
        self.live = db.add_evidence(self.conn, "live", "procedure:1", R, "intent observed")
        self.claims = [{"text": "Names work.", "cites": [f"fact:{self.fact}", f"evidence:{self.doc}"]}, {"text": "Second.", "cites": [f"evidence:{self.doc}"]}]

    def run_answer(self, session, claims=None) -> dict:
        payload = {"status": "answered", "feature": "label filter", "answer": "a", "claims": claims or self.claims}
        return answer.answer(self.conn, payload, session)

    def test_the_session_sees_fact_statement_quote_and_at_most_3000_characters_of_evidence(self) -> None:
        calls: list = []
        self.run_answer(stub_session(calls=calls))
        cites = json.loads(calls[0])["claims"][0]["cites"]
        self.assertIn("Statement: Names work.", cites[0]["text"])
        self.assertEqual(len(cites[1]["text"]), 3000)
        self.assertEqual(len(calls), 1)

    def test_not_supported_rejects_with_the_reason_and_partly_is_accepted(self) -> None:
        rejected = self.run_answer(stub_session({2: "not supported"}))
        self.assertEqual((rejected["accepted"], rejected["reasons"]), (False, ["claim 2 is not supported by its cites: because"]))
        self.assertTrue(self.run_answer(stub_session({1: "partly", 2: "partly"}))["accepted"])

    def test_a_contradiction_that_is_not_real_is_dropped_and_reported(self) -> None:
        claim = {"text": "App differs.", "cites": [f"evidence:{self.live}"], "contradicts": f"fact:{self.fact}"}
        result = self.run_answer(stub_session(contradicts="no"), [dict(claim)])
        self.assertTrue(result["accepted"])
        self.assertIn("was dropped", result["notes"][0])
        self.assertIsNone(db.get_fact(self.conn, result["saved_facts"][0])["conflicts_with"])
        kept = self.run_answer(stub_session(contradicts="yes"), [{**claim, "text": "App differs again."}])
        self.assertEqual(db.get_fact(self.conn, kept["saved_facts"][0])["conflicts_with"], self.fact)

    def test_an_unreadable_reply_is_asked_again_then_the_answer_is_accepted_as_unchecked(self) -> None:
        calls: list = []

        def broken(prompt: str, message: str, **kwargs: object) -> dict:
            calls.append(1)
            return {"final_text": "not json"}
        result = self.run_answer(broken)
        self.assertEqual((result["accepted"], result["notes"], len(calls)), (True, ["support check unavailable"], 2))

        def crashing(prompt: str, message: str, **kwargs: object) -> dict:
            raise RuntimeError("no session")
        self.assertEqual(self.run_answer(crashing)["notes"], ["support check unavailable"])

    def test_a_reply_that_skips_a_claim_counts_as_unreadable(self) -> None:
        def short(prompt: str, message: str, **kwargs: object) -> dict:
            return {"final_text": json.dumps({"claims": [{"number": 1, "verdict": "supported", "reason": ""}]})}
        self.assertEqual(self.run_answer(short)["notes"], ["support check unavailable"])

    def test_no_session_is_started_when_an_earlier_check_already_rejects(self) -> None:
        calls: list = []
        result = self.run_answer(stub_session(calls=calls), [{"text": "t", "cites": ["fact:99999"]}])
        self.assertEqual((result["accepted"], calls), (False, []))


if __name__ == "__main__":
    unittest.main()
