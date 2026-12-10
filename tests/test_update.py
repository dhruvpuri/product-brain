# Tests for moving the notebook to a new release: pairing by identity, the carried/retired/held decision,
# observation masking, and settling facts end to end on an in-memory notebook with stubbed replay and file reads.
import json
import subprocess
import unittest
from unittest import mock

from brain import db, recall
from capture import pairing, update

R1, R2 = "v28.0.0", "v28.4.0"


def row(source: str, locator: str, text: str, sha: str, row_id: int = 1) -> dict:
    return {"id": row_id, "source": source, "locator": locator, "text": text, "sha256": sha}


def fact(origin: str = "build", status: str = "active") -> dict:
    return {"origin": origin, "status": status}


class PairingTest(unittest.TestCase):
    def test_code_rows_pair_by_name_even_when_line_numbers_shift(self) -> None:
        old = [row("code", "a/label.go:10-20", "func Keep() {\n}", "s1", 1), row("code", "a/label.go:30-40", "func Edit() {\n}", "s2", 2),
               row("code", "a/label.go:50-60", "func Drop() {\n}", "s3", 3)]
        new = [row("code", "a/label.go:12-22", "func Keep() {\n}", "s1", 4), row("code", "a/label.go:32-45", "func Edit() {\n x\n}", "s9", 5),
               row("code", "a/label.go:70-80", "func Add() {\n}", "s4", 6)]
        paired = pairing.pair_rows(old, new)
        self.assertEqual([o["id"] for o, _ in paired["unchanged"]], [1])
        self.assertEqual([o["id"] for o, _ in paired["changed"]], [2])
        self.assertEqual([r["id"] for r in paired["gone"]], [3])
        self.assertEqual([r["id"] for r in paired["new"]], [6])

    def test_other_rows_pair_by_locator_and_earliest_row_wins_a_shared_identity(self) -> None:
        old = [row("doc", "page#a", "t", "s1", 1)]
        new = [row("doc", "page#a", "t", "s1", 2), row("doc", "page#b", "u", "s2", 3)]
        paired = pairing.pair_rows(old, new)
        self.assertEqual((len(paired["unchanged"]), [r["id"] for r in paired["new"]]), (1, [3]))
        twins = [row("code", "a.go:1-2", "func Same() {\n}", "x", 9), row("code", "a.go:5-6", "func Same() {\n}", "y", 4)]
        self.assertEqual(pairing.index_rows(twins)["a.go:Same"]["id"], 4)

    def test_method_identity_keeps_its_type_but_the_code_key_does_not(self) -> None:
        method = row("code", "m/label.go:1-3", "func (l *Label) Save() {\n}", "s")
        self.assertEqual(pairing.identity(method), "m/label.go:Label.Save")
        self.assertEqual(pairing.code_key(method), ("m/label.go", "Save"))


class DecideTest(unittest.TestCase):
    def setUp(self) -> None:
        self.old = row("code", "a/label.go:1-3", "func Keep() {\n}", "s1")
        self.same = row("code", "a/label.go:5-7", "func Keep() {\n}", "s1", 2)

    def test_unchanged_evidence_is_carried(self) -> None:
        self.assertEqual(pairing.decide(fact(), self.old, self.same, set()), "carried")

    def test_changed_or_missing_evidence_is_retired(self) -> None:
        changed = {**self.same, "sha256": "other"}
        self.assertEqual(pairing.decide(fact(), self.old, changed, set()), "retired")
        self.assertEqual(pairing.decide(fact(), self.old, None, set()), "retired")

    def test_unchanged_code_that_calls_changed_code_is_held(self) -> None:
        self.assertEqual(pairing.decide(fact(), self.old, self.same, {("a/label.go", "Keep")}), "held")
        doc = row("doc", "page#a", "t", "s")
        self.assertEqual(pairing.decide(fact(), doc, doc, {("a/label.go", "Keep")}), "carried")  # only code evidence is held

    def test_not_found_is_held_and_human_is_carried_even_when_the_evidence_is_gone(self) -> None:
        self.assertEqual(pairing.decide(fact(status="not_found"), self.old, self.same, set()), "held")
        self.assertEqual(pairing.decide(fact(origin="human"), row("human", "c", "t", "h"), None, set()), "carried")

    def test_live_facts_are_not_decided_here(self) -> None:
        with self.assertRaises(ValueError):
            pairing.decide(fact(origin="live"), self.old, self.same, set())


class ObservationComparisonTest(unittest.TestCase):
    def test_app_address_and_long_digit_runs_are_masked_but_ids_are_not(self) -> None:
        a = "http://127.0.0.1:3201/o/try-0123abcd/labels name lbl1796384118 id 42"
        b = "http://127.0.0.1:3202/o/try-ffffffff/labels name lbl1796999999 id 42"
        self.assertTrue(pairing.same_observations(a, b))
        self.assertFalse(pairing.same_observations(a, b.replace("id 42", "id 43")))

    def test_ui_rows_compare_without_relative_times_other_rows_by_hash(self) -> None:
        old = row("ui", "/o/r#x", "opened 3 minutes ago by a\nupdated now", "s1")
        same = row("ui", "/o/r#x", "opened 1 hour ago by a\nupdated just now", "s2", 2)
        other = row("ui", "/o/r#x", "opened 3 minutes ago by b", "s3", 3)
        self.assertTrue(pairing.same_content(old, same))
        self.assertFalse(pairing.same_content(old, other))
        self.assertFalse(pairing.same_content(row("doc", "p", "a", "s1"), row("doc", "p", "a", "s2")))
        self.assertEqual(len(pairing.pair_rows([old], [same])["unchanged"]), 1)


class MaskingTest(unittest.TestCase):
    def test_throwaway_repository_names_are_masked(self) -> None:
        a = 'intent\n{"repo": "o/try-0123abcd", "n": 2}'
        b = 'intent\n{"repo": "o/try-ffffffff", "n": 2}'
        self.assertTrue(pairing.same_observations(a, b))
        self.assertFalse(pairing.same_observations(a, b.replace('"n": 2', '"n": 3')))

    def test_excerpt_must_appear_unchanged(self) -> None:
        self.assertTrue(pairing.excerpt_present("b\nc", "a\nb\nc\nd"))
        self.assertFalse(pairing.excerpt_present("b\nX", "a\nb\nc\nd"))


class SettleFactsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.conn = db.connect(":memory:")
        self.node = db.get_or_create_node(self.conn, "feature", "label filter")
        self.old_doc = db.add_evidence(self.conn, "doc", "page#a", R1, "doc text one")
        self.old_changed = db.add_evidence(self.conn, "doc", "page#b", R1, "doc text two")
        self.fact_same = db.add_fact(self.conn, self.node, "says", "doc text one", self.old_doc, value="same")
        self.fact_changed = db.add_fact(self.conn, self.node, "says", "doc text two", self.old_changed, value="changed")
        self.live_ev = db.add_evidence(self.conn, "live", "procedure:1", R1, 'intent\n{"repo": "o/try-00000001", "k": 1}')
        self.fact_live = db.add_fact(self.conn, self.node, "says", "intent", self.live_ev, value="live", origin="live")
        self.human_ev = db.add_evidence(self.conn, "human", "correction", R1, "a person says so")
        self.fact_human = db.add_fact(self.conn, self.node, "says", "a person says so", self.human_ev, value="h", origin="human")
        self.fact_unknown = db.add_fact(self.conn, self.node, "says", "Searched", db.add_evidence(self.conn, "search", "s", R1, "Searched, nothing"),
                                        value="n", status="not_found")
        db.add_evidence(self.conn, "doc", "page#a", R2, "doc text one")
        db.add_evidence(self.conn, "doc", "page#b", R2, "doc text TWO")
        self.new_index = {"doc": pairing.index_rows(db.list_evidence(self.conn, "doc", R2))}

    def settle(self, observed: str, judged: str = "different") -> dict:
        def replay(conn, procedure_id):
            return {"ok": True, "evidence_id": db.add_evidence(conn, "live", "procedure:1", R2, observed)}
        return update.settle_facts(self.conn, R1, R2, self.new_index, set(), replay, lambda release, path: None, lambda old, new: judged)

    def state(self, fact_id: int) -> tuple:
        f = db.get_fact(self.conn, fact_id)
        return f["status"], f["last_verified"], f["valid_to"]

    def test_each_current_fact_gets_one_outcome(self) -> None:
        counts = self.settle('intent\n{"repo": "o/try-99999999", "k": 1}')
        self.assertEqual({k: counts[k] for k in ("carried", "retired", "held", "carried_human", "live_carried", "procedures_replayed")},
                         {"carried": 2, "retired": 1, "held": 1, "carried_human": 1, "live_carried": 1, "procedures_replayed": 1})
        self.assertEqual({k: counts[k] for k in ("retired_changed", "retired_gone", "replays_equal", "replays_different")},
                         {"retired_changed": 1, "retired_gone": 0, "replays_equal": 1, "replays_different": 0})
        self.assertEqual(self.state(self.fact_same), ("active", R2, None))
        self.assertEqual(self.state(self.fact_changed), ("retired", R1, R2))
        self.assertEqual(self.state(self.fact_live), ("active", R2, None))
        self.assertEqual(self.state(self.fact_unknown), ("not_found", R1, None))

    def test_live_fact_whose_observations_differ_is_retired(self) -> None:
        self.settle('intent\n{"repo": "o/try-99999999", "k": 2}')
        self.assertEqual(self.state(self.fact_live)[0], "retired")

    def test_different_observations_go_to_the_judge_and_only_the_same_behaviour_carries(self) -> None:
        differing = 'intent\n{"repo": "o/try-99999999", "k": 2}'
        counts = self.settle(differing, "same")
        self.assertEqual((self.state(self.fact_live), counts["replays_same"], counts["replays_equal"]), (("active", R2, None), 1, 0))

    def test_unsure_holds_the_fact(self) -> None:
        counts = self.settle('intent\n{"repo": "o/try-99999999", "k": 2}', "unsure")
        self.assertEqual((counts["live_held"], counts["live_retired"], counts["replays_unsure"]), (1, 0, 1))
        self.assertEqual(self.state(self.fact_live), ("active", R1, None))

    def test_a_replay_that_could_not_run_holds_the_fact(self) -> None:
        counts = update.settle_facts(self.conn, R1, R2, self.new_index, set(), lambda conn, procedure_id: {"ok": False},
                                     lambda release, path: None, lambda old, new: self.fail("no judge when the replay failed"))
        self.assertEqual((counts["live_held"], counts["live_retired"]), (1, 0))
        self.assertEqual(self.state(self.fact_live), ("active", R1, None))

    def test_retired_fact_still_answers_as_of_the_earlier_release(self) -> None:
        self.settle("")
        fact = db.get_fact(self.conn, self.fact_changed)
        self.assertTrue(recall.is_visible(fact, R2, R1))


class ChangedFunctionsTest(unittest.TestCase):
    def test_only_real_functions_count_as_changed(self) -> None:
        function = row("code", "a/label.go:1-3", "func Edit() {\n}", "s1", 1)
        excerpt = row("code", "modules/model.go:5-9", "some lines\nof a file", "s2", 2)
        label_set = row("code", "options/label/Default:1-7", "labels:\n - name: x", "s3", 3)
        pairs = {"changed": [(function, function), (excerpt, excerpt)], "gone": [label_set]}
        self.assertEqual(update.changed_functions(pairs), {("a/label.go", "Edit")})

    def test_an_unknown_symbol_has_no_callers_and_a_known_one_lists_them(self) -> None:
        def fake(stdout: str):
            return mock.patch.object(update.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, stdout=stdout, stderr=""))
        with fake('Symbol "model" not found - did you mean: x?'):
            self.assertEqual(update.find_callers("a.go", "model"), set())
        listing = json.dumps(dict(definitions=[dict(callers=[dict(filePath="b.go", name="T.Run")])]))
        with fake(listing):
            self.assertEqual(update.find_callers("a.go", "Edit"), {("b.go", "Run")})


class JudgeBehaviourTest(unittest.TestCase):
    def ask(self, text: str):
        return lambda prompt, message: {"final_text": text, "tokens": 10, "seconds": 2.0}

    def judge(self, ask) -> str:
        conn = db.connect(":memory:")
        verdict = update.judge_behaviour(conn, R2, "intent\nold", "new", ask)
        self.assertEqual(db.meta_get(conn, f"facts_calls:{R2}"), "1.0" if verdict != "unsure" else None)
        return verdict

    def test_verdicts_are_read_from_the_reply(self) -> None:
        self.assertEqual(self.judge(self.ask('{"verdict": "same behaviour", "reason": "x"}')), "same")
        self.assertEqual(self.judge(self.ask('text {"verdict": "Different behaviour"} text')), "different")

    def test_an_unreadable_reply_or_a_failed_session_is_unsure(self) -> None:
        self.assertEqual(self.judge(self.ask("no json")), "unsure")
        self.assertEqual(self.judge(self.ask('{"verdict": "maybe"}')), "unsure")

        def crashing(prompt: str, message: str) -> dict:
            raise RuntimeError("no session")
        self.assertEqual(self.judge(crashing), "unsure")

    def test_the_session_sees_the_intent_and_both_observation_sets(self) -> None:
        seen: list = []
        conn = db.connect(":memory:")
        update.judge_behaviour(conn, R2, "check x\n{}", "after text", lambda p, m: seen.append(json.loads(m)) or {"final_text": "", "tokens": 0, "seconds": 0})
        self.assertEqual((seen[0]["intent"], seen[0]["after"]), ("check x", "after text"))


class LiveCodeExcerptTest(unittest.TestCase):
    def test_cited_excerpt_is_carried_only_when_the_lines_still_exist(self) -> None:
        conn = db.connect(":memory:")
        node = db.get_or_create_node(conn, "feature", "label filter")
        evidence = db.add_evidence(conn, "code", "a/b.go:2-3", R1, "two\nthree")
        fact_id = db.add_fact(conn, node, "says", "two", evidence, value="v", origin="live")
        for text, expected in (("one\ntwo\nthree\nfour", "active"), ("one\ntwo\nTHREE", "retired")):
            conn.execute("UPDATE fact SET status = 'active', valid_to = NULL, last_verified = ? WHERE id = ?", (R1, fact_id))
            update.settle_facts(conn, R1, R2, {}, set(), lambda *a: {}, lambda release, path: text, lambda old, new: "unsure")
            self.assertEqual(db.get_fact(conn, fact_id)["status"], expected)


if __name__ == "__main__":
    unittest.main()
