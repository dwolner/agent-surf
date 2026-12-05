"""Offline tests: sharp_fetch.load and run_scripts are stubbed, so nothing touches the network."""

import contextlib
import io
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
import sharp_fetch  # noqa: E402
import agent_surf  # noqa: E402

URL = "https://example.com/post"
ARTICLE = "<html><head><title>Post</title></head><body><main>" + "<p>Real words about the topic. </p>" * 60 + "</main></body></html>"
CHALLENGE = "<html><head><title>Reddit</title></head><body><script>/* js_challenge */ location.href='/post?solved=1'</script></body></html>"
SHELL = "<html><body><div id=app></div><script src=app.js></script><script>boot()</script></body></html>"


class Stubbed(unittest.TestCase):
    """Each test sets self.pages: a list of (status, html) served in order, or a callable(session, address)."""

    def setUp(self):
        self.seen_agents = []
        self.solver = {"method": "GET", "url": URL + "?solved=1"}
        self._load, self._run = sharp_fetch.load, sharp_fetch.run_scripts

        def load(session, deadline, method, address, data=None, headers=None):
            self.seen_agents.append(session.headers.get("user-agent", ""))
            status, html = self.pages(session, address) if callable(self.pages) else self.pages.pop(0)
            sharp_fetch.check_blocked(status)
            body = html.encode()
            sharp_fetch.check_blocked(status, body)
            if status >= 400:
                raise sharp_fetch.Unreadable(f"could not load the page: HTTP {status}")
            return address, "text/html", "utf-8", body

        sharp_fetch.load = load
        sharp_fetch.run_scripts = lambda address, html: self.solver

    def tearDown(self):
        sharp_fetch.load, sharp_fetch.run_scripts = self._load, self._run

    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = agent_surf.main([*args, URL])
        return code, out.getvalue(), err.getvalue()


class ExitCodes(Stubbed):
    def test_real_page_is_exit_0(self):
        self.pages = [(200, ARTICLE)]
        code, out, _ = self.run_cli()
        self.assertEqual(code, 0)
        self.assertIn("Real words about the topic.", out)

    def test_refusal_status_is_exit_2(self):
        self.pages = lambda session, address: (403, "denied")
        code, _, err = self.run_cli()
        self.assertEqual(code, 2)
        self.assertIn("403", err)

    def test_rate_limit_is_exit_2(self):
        self.pages = lambda session, address: (429, "slow down")
        self.assertEqual(self.run_cli()[0], 2)

    def test_bot_page_with_error_status_is_exit_2(self):
        # Amazon answers bots with a 503 page that asks them to contact its API team (seen 2026-12-05).
        self.pages = lambda session, address: (503, "<title>Sorry! Something went wrong!</title>To discuss automated access to Amazon data please contact api-services-support@amazon.com.")
        code, _, err = self.run_cli()
        self.assertEqual(code, 2)
        self.assertIn("503", err)

    def test_plain_server_error_is_exit_1(self):
        self.pages = lambda session, address: (503, "<title>Service Unavailable</title>Back soon.")
        self.assertEqual(self.run_cli()[0], 1)

    def test_challenge_marker_is_exit_2(self):
        # The solver's navigation leads back to another challenge page every round.
        self.pages = lambda session, address: (200, CHALLENGE)
        code, _, err = self.run_cli()
        self.assertEqual(code, 2)
        self.assertIn("bot check", err)

    def test_sparse_after_solver_is_exit_2(self):
        self.solver = None
        self.pages = lambda session, address: (200, SHELL)
        self.assertEqual(self.run_cli()[0], 2)

    def test_missing_solver_is_blocked(self):
        sharp_fetch.run_scripts = self._run
        saved = sharp_fetch.CHALLENGE
        sharp_fetch.CHALLENGE = os.path.join(ROOT, "build", "no-such-solver")
        try:
            self.pages = lambda session, address: (200, CHALLENGE)
            self.assertEqual(self.run_cli()[0], 2)
        finally:
            sharp_fetch.CHALLENGE = saved

    def test_expect_missing_is_exit_3(self):
        self.pages = [(200, ARTICLE)]
        self.assertEqual(self.run_cli("--expect", "EntropyMagnets")[0], 3)

    def test_expect_present_is_exit_0(self):
        self.pages = [(200, ARTICLE)]
        self.assertEqual(self.run_cli("--expect", "about the topic")[0], 0)

    def test_empty_text_is_exit_3(self):
        self.pages = [(200, "<html><head><title>t</title></head><body></body></html>")]
        self.assertEqual(self.run_cli()[0], 3)


class Agents(Stubbed):
    def test_agents_off_by_default(self):
        self.pages = lambda session, address: (403, "denied")
        self.run_cli()
        self.assertFalse(any("Slackbot" in a or "facebookexternalhit" in a for a in self.seen_agents))

    def test_agents_on_with_flag(self):
        self.pages = lambda session, address: (200, ARTICLE) if "Slackbot" in session.headers.get("user-agent", "") else (403, "denied")
        code, out, _ = self.run_cli("--allow-preview-agents")
        self.assertEqual(code, 0)
        self.assertTrue(any("Slackbot" in a for a in self.seen_agents))


class Output(Stubbed):
    def test_html_flag_prints_final_html(self):
        self.pages = [(200, CHALLENGE), (200, ARTICLE)]
        code, out, _ = self.run_cli("--html")
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("<html><head><title>Post</title>"))

    def test_json_has_layers(self):
        self.pages = [(200, CHALLENGE), (200, ARTICLE)]
        code, out, _ = self.run_cli("--json")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["layers"], ["safari", "solver:ok"])
        self.assertEqual(data["url"], URL)
        self.assertEqual(data["final_url"], URL + "?solved=1")
        self.assertEqual(data["title"], "Post")
        self.assertIn("Real words", data["text"])


class Solver(unittest.TestCase):
    def test_solver_path_is_build_dir(self):
        self.assertEqual(sharp_fetch.CHALLENGE, os.path.join(ROOT, "build", "challenge"))

    @unittest.skipUnless(os.path.exists(os.path.join(ROOT, "build", "challenge")), "solver not built")
    def test_real_solver_answers_on_this_os(self):
        step = sharp_fetch.run_scripts("https://example.com/", "<html><script>location.href='/next'</script></html>")
        self.assertEqual(step and step.get("url"), "https://example.com/next")


if __name__ == "__main__":
    unittest.main()
