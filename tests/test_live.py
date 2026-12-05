# Tests for brain/live.py, live_child.py and cli.py without a browser: a stub page and a stubbed child process.
import json
import subprocess
import unittest
from unittest import mock

from brain import cli, live, live_child


class StubPage:
    def __init__(self) -> None:
        self.visited: list[str] = []

    def goto(self, url: str) -> None:
        self.visited.append(url)


class RunSnippetTest(unittest.TestCase):
    def test_observations_are_collected(self) -> None:
        page = StubPage()
        observations, error = live_child.run_snippet(
            'page.goto(base_url + "/" + repo + "/labels")\nobserve("n", 2)', {"page": page, "base_url": "http://x", "repo": "o/r"})
        self.assertIsNone(error)
        self.assertEqual(observations, {"n": 2})
        self.assertEqual(page.visited, ["http://x/o/r/labels"])

    def test_error_keeps_earlier_observations(self) -> None:
        observations, error = live_child.run_snippet('observe("a", 1)\nraise ValueError("boom")', {})
        self.assertEqual(observations, {"a": 1})
        self.assertIn("boom", error or "")

    def test_dangerous_builtins_are_removed(self) -> None:
        for snippet in ("import os", "open('x')", "eval('1')", "exec('1')", "compile('1', 'x', 'eval')", "input()"):
            _, error = live_child.run_snippet(snippet, {})
            self.assertIsNotNone(error, snippet)

    def test_json_re_and_time_are_ready_made(self) -> None:
        observations, error = live_child.run_snippet('observe("v", json.dumps(re.findall("a", "aa")) + str(type(time.time())))', {})
        self.assertIsNone(error)
        self.assertEqual(observations["v"], "[\"a\", \"a\"]<class 'float'>")

    def test_syntax_error_is_reported_not_raised(self) -> None:
        _, error = live_child.run_snippet("def (", {})
        self.assertIn("SyntaxError", error or "")


class StubReply:
    ok = True
    status = 201


class StubApi:
    def __init__(self) -> None:
        self.posts: list[tuple[str, dict]] = []

    def post(self, path: str, data: dict) -> StubReply:
        self.posts.append((path, data))
        return StubReply()


class ThrowawayWorkspaceTest(unittest.TestCase):
    def test_each_run_gets_its_own_organization_and_repository_with_maskable_names(self) -> None:
        api = StubApi()
        org = live_child.make_org(api)
        repo = live_child.make_repo(api, org)
        self.assertRegex(org, r"^try-[0-9a-f]{8}$")
        self.assertRegex(repo, r"^try-[0-9a-f]{8}/try-[0-9a-f]{8}$")
        self.assertEqual(api.posts[0][0], "/api/v1/orgs")
        self.assertEqual(api.posts[1][0], f"/api/v1/orgs/{org}/repos")
        self.assertNotEqual(live_child.make_org(api), org)


class ParseChildOutputTest(unittest.TestCase):
    def test_last_line_is_the_result(self) -> None:
        self.assertEqual(live.parse_child_output('browser noise\n{"ok": true}\n'), {"ok": True})

    def test_empty_output_is_an_error(self) -> None:
        with self.assertRaises(ValueError):
            live.parse_child_output("  \n")


class RunInChildTest(unittest.TestCase):
    APP = {"release": "v28.0.0", "base_url": "http://x", "token": "t", "username": "u", "password": "p", "org": "o"}

    def test_timeout_returns_failure(self) -> None:
        with mock.patch.object(live, "load_app", return_value=self.APP), \
             mock.patch.object(live.subprocess, "run", side_effect=subprocess.TimeoutExpired("x", 1)):
            result = live.run_in_child("find out", "pass")
        self.assertFalse(result["ok"])
        self.assertIn("timed out", result["error"])

    def test_child_result_is_passed_through(self) -> None:
        done = subprocess.CompletedProcess([], 0, stdout=json.dumps({"ok": True, "observations": {"k": "v"}, "error": None}), stderr="")
        with mock.patch.object(live, "load_app", return_value=self.APP), mock.patch.object(live.subprocess, "run", return_value=done):
            result = live.run_in_child("find out", "pass")
        self.assertEqual(result["observations"], {"k": "v"})
        self.assertEqual(result["release"], "v28.0.0")
        self.assertEqual(result["intent"], "find out")


class CliTest(unittest.TestCase):
    def test_try_requires_an_intent(self) -> None:
        with self.assertRaises(SystemExit):
            cli.build_parser().parse_args(["try"])

    def test_try_parses(self) -> None:
        self.assertEqual(cli.build_parser().parse_args(["try", "--intent", "x"]).intent, "x")


if __name__ == "__main__":
    unittest.main()
