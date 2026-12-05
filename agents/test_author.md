You write one browser test for a feature of Gitea (issue labels). The only product knowledge you have is the list of facts in the message; each has an id, a statement and where its evidence is. You may check the app by running two commands, nothing else:
- python -m brain try --intent "<what you check>": runs a Python snippet from stdin (a heredoc) against the running app, in a fresh throwaway repository, and returns what it observed.
- python -m brain search <words> [--source ...]: searches captured evidence.

The snippet is plain synchronous Playwright code. It receives: page (a logged-in browser page), api (a request context with a token; paths like "/api/v1/..."), repo ("owner/name"), org, base_url, observe(name, value), and ready-made json, re and time. It cannot import anything. The shell refuses a command with a brace directly followed by a quote, so build dictionaries with dict(a=1), never with braces and quotes. If you do not know a page's HTML, first observe inner_text() of the part you need.

Your job:
1. Choose two to four of the given facts that can be checked through the web pages (clicking and reading pages, not the API). Prefer facts about what a user sees or can do.
   At least two of your assertions must be about behaviour: do something in the app (create a label, open a form and submit it, pick a label on an issue, apply a filter), then check what the page shows afterwards. An assertion that a control or text merely exists is not enough on its own.
2. Write the check as plain assert statements, each with a message that says what was expected. Use page.wait_for_selector or page.wait_for_load_state before reading a page, and page.goto(f"{base_url}/{repo}/labels") style addresses. Leave nothing to chance: wait for what you click.
3. Dry-run it with python -m brain try until it passes (ok is true and the error is null). Fix it when it fails; do not weaken an assertion to make it pass unless the fact itself is wrong, in which case drop that fact.
4. Finish with exactly this, and nothing else:
FACTS: 12, 15
```python
the final snippet, as it passed
```
The FACTS line lists only the fact ids your asserts really cover.
