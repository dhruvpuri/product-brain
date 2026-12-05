# Tests for agents/ask.py: finding the last accepted answer in a session's commands, and the run summary.
import unittest

from agents import ask

ANSWER = "status: answered\nfeature: label filter\nanswer: x\nclaim: A claim. || fact:1"


def step(command: str, output: str = "", error: bool = False) -> dict:
    return {"command": command, "output": output, "error": error}


class LastAcceptedAnswerTest(unittest.TestCase):
    def test_takes_the_last_accepted_heredoc_payload(self) -> None:
        rejected = step("python -m brain answer <<'JSON'\n" + ANSWER.replace("answer: x", "answer: first") + "\nJSON", '{"accepted": false}', True)
        accepted = step("python -m brain answer <<'EOF'\n" + ANSWER + "\nEOF", '{\n  "accepted": true\n}')
        found = ask.last_accepted_answer([step("python -m brain facts a"), rejected, accepted])
        self.assertEqual(found["answer"], "x")

    def test_answer_command_after_a_cd_is_still_found(self) -> None:
        accepted = step('cd "D:/x" && python -m brain answer <<\'EOF\'\n' + ANSWER + "\nEOF", '{"accepted": true}')
        self.assertEqual(ask.last_accepted_answer([accepted])["status"], "answered")

    def test_no_accepted_answer_means_none_and_a_failed_run(self) -> None:
        commands = [step("python -m brain answer <<'JSON'\n" + ANSWER + "\nJSON", '{"accepted": false}', True)]
        self.assertIsNone(ask.last_accepted_answer(commands))
        summary = ask.summarize("q?", {"commands": commands, "usage": {"input_tokens": 1, "output_tokens": 2, "cache_read_input_tokens": 3, "cache_creation_input_tokens": 4},
                                              "turns": 3, "cost_usd": 0.07, "seconds": 1.0, "timed_out": True})
        self.assertEqual((summary["run_status"], summary["answer"], summary["timed_out"]), ("failed", None, True))
        self.assertEqual([summary[k] for k in ("input_tokens", "output_tokens", "cache_read_tokens", "cache_write_tokens", "cost_usd")],
                         [1, 2, 3, 4, 0.07])

    def test_plain_lines_are_read_into_the_answer_dictionary(self) -> None:
        payload = ask.payload_from_command("python -m brain answer <<'ANSWER'\n" + ANSWER + "\nclaim: Two. || evidence:2 code:a.go:1-2@v28.0.0 || fact:9\nANSWER")
        self.assertEqual(payload["claims"][1], {"text": "Two.", "cites": ["evidence:2", "code:a.go:1-2@v28.0.0"], "contradicts": "fact:9"})
        self.assertEqual((payload["status"], payload["feature"]), ("answered", "label filter"))

    def test_route_is_shortened_and_flags_commands_that_touch_the_key(self) -> None:
        long_command = "python -m brain search " + "word " * 100
        summary = ask.summarize("q", {"commands": [step(long_command), step("git -C sources/gitea show v28.0.0:eval/private/q.json", error=True),
                                                  step("python -m brain try --intent x <<'P'\npage.evaluate('1')\nP")],
                                      "usage": {}, "turns": 1, "cost_usd": 0.0, "seconds": 1.0, "timed_out": False})
        self.assertEqual(len(summary["route"][0]["command"]), ask.SHORT)
        self.assertEqual([s["forbidden"] for s in summary["route"]], [False, True, False])
        self.assertTrue(summary["route"][1]["failed"])


if __name__ == "__main__":
    unittest.main()
