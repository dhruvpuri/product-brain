# A product brain for Gitea issue labels

A knowledge service for one feature area of one product: issue labels in [Gitea](https://github.com/go-gitea/gitea), at releases v28.0.0 (R1) and v28.4.0 (R2).

It captures five sources (documentation, screens of the running application, code, tests, issue and pull-request history; the pull requests are added by the move to R2) into a notebook of evidence and facts. It answers questions with evidence a reader can check, tries things in the running application when reading is not enough, moves to a new release without being rebuilt, and keeps what it finds out. Two agents depend on it: one writes a browser test for a feature, one labels bug reports.

The design, the trade-offs and the results are in [docs/design.md](docs/design.md).

## Where to look first

| If you want | Open |
|---|---|
| The brain's answers with their evidence, at R1 (38 questions, run `r1`) and at R2 (46 questions, run `r2a`, the first of three full runs). Which answers were scored correct is in `eval/results/r1.md` and `eval/results/r2a.md` | [samples/answers-v28.0.0.md](samples/answers-v28.0.0.md), [samples/answers-v28.4.0.md](samples/answers-v28.4.0.md) |
| The runs with one part switched off, beside the three full runs (columns `r2a`, `r2b`, `r2c`) | [samples/switched-off.md](samples/switched-off.md) |
| The browser test the test author wrote | [generated_tests/test_scoped_label.py](generated_tests/test_scoped_label.py) |
| The triager's labels on 14 real bug reports. How each compares with the maintainers' own label is in `eval/results/triage4.md` | [samples/triage.md](samples/triage.md) |
| The same questions asked a second time | [samples/second-pass.md](samples/second-pass.md) |
| A person's correction changing what the brain holds | [samples/correction.md](samples/correction.md) |
| The notebook itself at R1 and R2 (SQLite), and the copies the samples were written into | [snapshots/](snapshots/) |
| The question set, the answer key and how it was written | [eval/](eval/), [eval/README.md](eval/README.md) |
| Score tables for every run (`dev4` is the eight practice questions; an earlier round of runs is in `before-fixes/`) | [eval/results/](eval/results/) |

Fact and evidence numbers in a sample file refer to the notebook that run wrote into: `snapshots/answers-v28.0.0.db` for the R1 answers, `snapshots/answers-v28.4.0.db` for the R2 answers, `snapshots/triage-v28.4.0.db` for the triage and `snapshots/correction-v28.4.0.db` for the correction. Any SQLite viewer can look one up (`select * from fact where id = 675`). The screenshots those samples name are in `work/screens/`. Each is the browser page as the live check left it, so a check made only through the API shows the dashboard with its activity list; the observations themselves are in the notebook.

## How it is laid out

| Folder | What it holds |
|---|---|
| `brain/` | The notebook and its six commands. `db.py` is the only file that runs SQL; `schema.sql` and `vocab.py` define what can be stored. |
| `capture/` | One file per source, the links between them, the statement writer (`facts.py`) and the move to a new release (`update.py`, `pairing.py`). |
| `agents/` | The prompts and the small programs that start a model session: answering, test author, triager. |
| `eval/` | Questions, answer key, runner, scorer, report writers, results. |
| `setup/` | Downloads, starts, seeds and upgrades a local Gitea; fetches its source. |
| `tests/` | Unit tests. No network, no model, no running application needed. |
| `evidence/` | The saved documentation page and the captured screenshots. |

The six commands, each `python -m brain <command>`, each printing JSON:

| Command | What it does |
|---|---|
| `facts <words> [--as-of RELEASE]` | Facts that match, plus facts one link away |
| `search <words> [--source S] [--as-of RELEASE]` | Word search over captured evidence |
| `context <topic> --budget N` | The most trusted matching facts that fit in N tokens |
| `try --intent "..."` | Runs a short script (from standard input) against the running application |
| `answer` | Accepts or rejects an answer given on standard input |
| `correct <fact id> "<statement>" --by NAME` | A person replaces a fact |

Setting `BRAIN_OFF` to `graph` or `live` switches that part off (`graph` turns off `facts`; `context` stays available, see section 13 of the design document). `BRAIN_DB` chooses the notebook file. The memory-off comparison is done by the runner: `eval.run --off memory` restores a fresh copy of the snapshot before every question.

## Running it yourself

You need: Python 3.12, git, Node.js, the Claude command line installed and signed in (the brain uses Claude Haiku; scoring uses Claude Sonnet; tested with version 2.1.332 installed as a native program, which the scripts start as `claude`), [CodeGraph](https://www.npmjs.com/package/@colbymchenry/codegraph) on the path (`npm install -g @colbymchenry/codegraph`), and for the tracker step a GitHub token in `GITHUB_TOKEN`.

Everything below was run on Windows 11 only. The scripts are plain Python and written to be portable, but they have not been run on another system. On Linux or macOS replace `.venv\Scripts\activate` with `source .venv/bin/activate`.

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m playwright install chromium

python -m unittest discover -s tests              # 133 tests, a few seconds

python -m setup.gitea download v28.0.0            # the two Gitea programs, checksum verified
python -m setup.gitea download v28.4.0
python -m setup.source                            # Gitea source at both tags with the commits between them, plus the code index (a few minutes)

python -m setup.gitea start v28.0.0               # http://127.0.0.1:3201, local only
python -m setup.gitea seed v28.0.0

python -m capture v28.0.0                         # builds the R1 notebook: about 9 minutes, 23 model calls
python -m agents.ask "Is a slash in a label's name enough to make it a scoped label?"

python -m setup.gitea upgrade                     # copies the data and starts v28.4.0 on port 3202
python -m capture.update v28.4.0                  # moves the notebook to R2: a handful of model calls
python -m brain facts archived repository
python -m brain facts archived repository --as-of v28.0.0
python generated_tests/test_scoped_label.py       # the generated browser test, against the running application

python -m setup.gitea stop v28.4.0
```

To skip the build and look around, point `BRAIN_DB` at a snapshot: `facts`, `search` and `context` need nothing else. `try` and the agents need the application running.

The evaluation:

```
python -m eval.run --questions eval/questions.json --name myrun --db-from snapshots/brain-v28.4.0.db
python -m eval.score --name myrun --key eval/private/questions.json
python -m eval.report --name myrun --out myrun.md --title "My run"
python -m eval.run --questions eval/questions.json --name nograph --db-from snapshots/brain-v28.4.0.db --off graph   # or live, or memory
python -m agents.write_test "scoped label"
python -m agents.triage --bugs eval/bugs.json --name mytriage --db-from snapshots/brain-v28.4.0.db
```

A run of the 46 questions takes about 40 minutes.

## Results in brief

| What | Result |
|---|---|
| Questions correct at R1 | 32 of 38 (the other eight questions concern R2) |
| Questions correct at R2, three separate runs | 35, 32 and 34 of 46 |
| Without the graph / without live checks / without memory | 36 / 33 / 34 of 46 |
| Same questions a second time | 38 of 46, at 82% of the first cost |
| Model work to move R1 to R2, against the first build | 3 calls against 23 |
| Bug reports labelled correctly | 8 of 14 |
| Generated browser test | Passes against the running application |

Identical runs differ by up to three questions, so on accuracy the switched-off runs cannot be told apart from the full runs. The design document discusses this and what else did not work well.

## Things to know before trusting it

- It covers issue labels only.
- `try` runs Python written by a model against the application, with reduced built-ins. That guards against accidents and is not a sandbox. Use it only against the throwaway local instance this repository sets up.
- The local Gitea listens on 127.0.0.1 only, with SSH and registration switched off.
- `eval/private/` holds the answer key. Answering sessions cannot read it: they may only run a fixed list of commands, and the scorer invalidates a run whose commands mention that folder.
