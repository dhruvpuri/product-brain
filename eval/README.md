# Evaluation set: issue labels

This folder holds the questions and bug reports used to check the product brain. The answer key lives in `private/`. `dev_questions.json` holds 8 of the questions, without answers, for use during development.

## How the questions were written

Every question is about one feature area of Gitea, issue labels, on v28.0.0 (R1) and v28.4.0 (R2). Each expected answer comes from a source that was opened or run while the key was written, never from memory of Gitea. Those sources are:

- the Gitea source at both tags (code, tests, the API reference, the label sets);
- the saved labels documentation;
- the go-gitea/gitea tracker;
- the two running test instances.

Questions use the words a QA person would use, and the evidence field holds the file, line, tag, issue number or exact API call behind each answer. Several questions are written so that the obvious source gives the wrong answer: the API reference on the labels filter, the scoped-label rules in the docs, and the documented status codes. A few look answerable but are not (Q39, Q42).

`private/bugs.json` holds 14 real reports. Each verdict rests on a maintainer's label, close reason, comment or fixing pull request, which is quoted with its link. The `grounds` field says what in the product supports the verdict.

## What "verified" means

- `ran`: the exact API calls were sent to both running versions, and the result is recorded. Raw results are in `private/runs/` (the `label_experiments*.json` files, plus the scripts that produced them). The scripts started and stopped the two local instances and wrote only to throwaway repositories named `ev2*`. They are kept as a record: they read a token file that is not in the repository, so they do not run as they are.
- `read`: the answer comes from code, the tracker or a pull request read at the cited tag or URL. Nothing was run for it.

## Known weak spots

- Only three questions (Q44 to Q46) rest on the web pages; the other live checks used the REST API. Those three were run on both versions with the same result.
- Each live check was run once per version, on SQLite, as an admin user. Permission-dependent behaviour and other databases are not covered.
- Q11 and Q17 depend on a coincidence in the test data: the repository number equals the organization number. The expected answers say so.
- Q21 (sorting duplicates) is `read`, not `ran`.
- Four "duplicate" bug reports are in the set. For two of them (#34548, #35740) the original report is outside the captured issue history, so the brain has nothing to match them against; they are kept to show that case. #33509 is still open, and its "expected" verdict rests on one maintainer comment. #34548 and #30226 cannot be reproduced on the running versions.
- Tracker facts (open pull requests, missing milestones) were checked on 2026-12-04 and may change.
- The 8 development questions are visible to the builder, so scores on them say little.

## Changes to the answer key after the first full run

The first full run on v28.0.0 scored 28 of 38 against the key as first written (saved as `results/before-fixes/r1_first_key`). Reading the ten misses showed that six were faults in the key, not in the answers. Each change is listed here. One more miss came from the test setup (below), and the other three stand.

| Question | Change | Reason |
|---|---|---|
| Q05 | Dropped "unknown names are silently ignored" | The question does not ask about unknown names. |
| Q09 | Dropped "label create/delete in archived repo also allowed" | The question asks only about labels on issues. |
| Q27 | "v28.0.0: 422" and "v28.4.0: 500" became one entry, "422 (on v28.0.0) or 500 (on v28.4.0)" | The question names no release, so a correct answer gives the code of the release it is asked on. |
| Q29 | "all issues returned" now also accepts "the name is split at the comma" | "All issues returned" is only true when no labels named x and y exist; the answer's own setup had them. |
| Q46 | "New Label button is not shown" now also accepts "the page refuses the action" | The question asks whether the page lets you add labels; both observations answer it. |
| Q07 | Expected status changed from answered to needs_human | The maintainers' ruling is in issue #37192, which is one of the held-out bug reports, so the brain cannot hold it. |
| Q18 | Dropped "reading still works in v28.4.0" (changed after the second round of runs) | The question asks whether labels can be changed, not whether they can be read. |

One miss (Q08) came from the test setup, not the agent: all live checks shared one organization, so organization labels made by earlier checks were still there. Live checks now get their own throwaway organization, and the run was repeated.
