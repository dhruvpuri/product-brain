# Tests for agents/run_agent.py: the session command line and the log parser, using a recorded event stream.
import json
import unittest

from agents import run_agent


def event(**fields: object) -> str:
    return json.dumps(fields)


STREAM = "\n".join([
    event(type="system", subtype="init"),
    event(type="assistant", message={"content": [{"type": "tool_use", "id": "t1", "name": "Bash", "input": {"command": "python -m brain try --intent x"}}]}),
    event(type="user", message={"content": [{"type": "tool_result", "tool_use_id": "t1", "is_error": False, "content": "{}"}]}),
    event(type="assistant", message={"content": [{"type": "tool_use", "id": "t2", "name": "Bash", "input": {"command": "ls"}}]}),
    event(type="user", message={"content": [{"type": "tool_result", "tool_use_id": "t2", "is_error": True, "content": "denied"}]}),
    event(type="result", result="done", num_turns=3, total_cost_usd=0.01, is_error=False, usage={"input_tokens": 5, "output_tokens": 7}),
])


class ParseStreamTest(unittest.TestCase):
    def test_fields_and_commands(self) -> None:
        log = run_agent.parse_stream(STREAM)
        self.assertEqual(log["final_text"], "done")
        self.assertEqual(log["turns"], 3)
        self.assertEqual(log["usage"]["output_tokens"], 7)
        self.assertEqual([c["command"] for c in log["commands"]], ["python -m brain try --intent x", "ls"])
        self.assertEqual([c["error"] for c in log["commands"]], [False, True])
        self.assertEqual(log["commands"][1]["output"], "denied")
        self.assertEqual(log["tokens"], 12)

    def test_cut_off_stream_can_be_parsed_as_partial(self) -> None:
        log = run_agent.parse_stream(STREAM.rsplit("\n", 1)[0], partial=True)
        self.assertEqual((log["final_text"], len(log["commands"])), ("", 2))

    def test_stream_without_result_is_an_error(self) -> None:
        with self.assertRaises(ValueError):
            run_agent.parse_stream(event(type="system"))


class BuildCommandTest(unittest.TestCase):
    def test_only_listed_prefixes_are_allowed(self) -> None:
        cmd = run_agent.build_command("sys", ["python -m brain", "ls"])
        self.assertEqual(cmd[cmd.index("--allowedTools") + 1], "Bash(python -m brain *),Bash(ls *)")
        self.assertEqual(cmd[cmd.index("--tools") + 1], "Bash")
        self.assertIn("--no-session-persistence", cmd)

    def test_model_is_a_parameter_with_haiku_as_the_default(self) -> None:
        self.assertEqual(run_agent.build_command("sys", None)[run_agent.build_command("sys", None).index("--model") + 1], run_agent.MODEL)
        cmd = run_agent.build_command("sys", None, model="claude-sonnet-5-5")
        self.assertEqual(cmd[cmd.index("--model") + 1], "claude-sonnet-5-5")

    def test_budget_becomes_the_spending_cap(self) -> None:
        cmd = run_agent.build_command("sys", ["ls"], 0.15)
        self.assertEqual(cmd[cmd.index("--max-budget-usd") + 1], "0.15")
        self.assertNotIn("--max-budget-usd", run_agent.build_command("sys", ["ls"]))

    def test_no_prefixes_means_no_tools(self) -> None:
        cmd = run_agent.build_command("sys", None)
        self.assertEqual(cmd[cmd.index("--tools") + 1], "")
        self.assertNotIn("--allowedTools", cmd)

    def test_json_object_is_found_inside_a_fence_or_words(self) -> None:
        self.assertEqual(run_agent.json_object('Here:\n```json\n{"a": {"b": 1}}\n```\nDone'), {"a": {"b": 1}})
        with self.assertRaisesRegex(ValueError, "the reply holds no JSON object"):
            run_agent.json_object("no braces here")


if __name__ == "__main__":
    unittest.main()
