# A product brain for Gitea issue labels: design document

## Summary

This is a knowledge service for one feature area of one product: issue labels in Gitea, at releases v28.0.0 (R1) and v28.4.0 (R2). It captures five sources into a notebook of evidence and facts, answers questions with evidence a reader can check, tries things in the running application when reading is not enough, moves to a new release without being rebuilt, and keeps what it finds out. The sections below are numbered 6 to 15 to match the items of the assignment's Part B.

I chose a narrow slice on purpose. Labels are small enough to cover properly (about 110 functions, 40 tests, 20 API operations, 5 screens, one documentation page, 342 tracker issues, and the 12 pull requests merged between the two releases that touch label files) and they changed between the two releases in ways that are visible only by running the product.

Measured results:

| What | Result |
|---|---|
| Questions answered correctly at R1 | 32 of 38 |
| Questions answered correctly at R2, three separate runs | 35, 32 and 34 of 46 |
| With the graph switched off | 36 of 46 |
| With live investigation switched off | 33 of 46 |
| With memory switched off | 34 of 46 |
| Same questions a second time | 38 of 46, at 82% of the first cost |
| Model work to move R1 to R2, against the first build | 3 calls against 23 |
| Bug reports labelled correctly | 8 of 14 |
| Mean cost of one answer | about one US cent at list price, 50 seconds |

The R2 result is a band because I ran the full set three times, and the runs differ by up to three questions. That spread is as large as any difference the switched-off runs show, so this evaluation cannot say that the graph, live investigation or memory improves accuracy. Section 13 gives the detail.

An earlier version of the system scored 39 of 46 on a single R2 run. I then added a check that each cite supports its claim, a check on conflict links, capture of pull requests, and a comparison of replayed live checks by meaning, and ran everything again. Each addition does what it was built to do, and accuracy did not rise. The switched-off runs scored 36, 34 and 34 before the changes and 36, 33 and 34 after, so I read 39 as the lucky end of the same band. The earlier results are in `eval/results/before-fixes/`.

What did not work as well as I wanted: the triager, six questions that fail in every run, and an evaluation too noisy to separate the parts.

## 6. Agent decomposition

There is one store, the notebook, and every role reads and writes it through six commands. No role talks to another role. An agent's whole view of the product is what the six commands return, so I can say exactly what each one saw.

How the parts connect:

```mermaid
flowchart TD
    S["Five sources at one release<br/>documentation, screens, code, tests, tracker"]
    C["Capture and linker<br/>code"]
    W["Statement writer<br/>model, no tools"]
    U["Updater<br/>settles every fact at a new release"]
    subgraph N["Notebook: one SQLite file"]
        E["Evidence<br/>each piece stored as captured, with a hash"]
        F["Facts<br/>each quotes its evidence and carries its releases"]
        P["Procedures<br/>saved live checks"]
    end
    K["Six commands<br/>facts, search, context, try, answer, correct"]
    A["Answering agent"]
    T["Test author"]
    R["Triager"]
    H["A person"]
    G["Running Gitea"]
    S --> C --> E
    E --> W --> F
    U --> F
    A --> K
    T --> K
    R --> K
    H -- "correct" --> K
    K --> N
    K -- "try" --> G
```

| Command | What it does |
|---|---|
| `facts <words> [--as-of R]` | Facts that match, plus facts one link away, for the current release or an earlier one |
| `search <words> [--source S]` | Word search over all captured evidence, including screens (by their text) and earlier live runs |
| `context <topic> --budget N` | The most trusted matching facts that fit in N tokens |
| `try --intent "..."` | Runs a short browser script against the running application in a throwaway organization and repository; stores what it observed |
| `answer` | Accepts or rejects an answer; an accepted answer's findings are stored |
| `correct <fact> "..." --by NAME` | A person replaces a fact |

The roles:

| Role | Driven by | Sees | Hands over |
|---|---|---|---|
| Capture (docs, code, tests, tracker, screens) | Code | The sources at one release | Evidence rows with a hash |
| Statement writer | Model, no tools | Eight evidence rows at a time | Plain statements, each with a word-for-word quote |
| Linker | Code | Evidence rows | Links: endpoint to handler, function to test, endpoint to its documentation |
| Answering agent | Model with tools | Five of the six commands (`correct` is for a person), plus read-only search of the source at both tags | An answer the notebook accepted, and a log of every command it ran |
| Test author | Model with tools | Facts from `context` under a budget, plus `try` and `search` | One browser test file that has been run once |
| Triager | Model with tools | One report's title and body, and the same commands as the answering agent | A verdict with cites |
| Support check | Model, no tools | The claims of one submitted answer, each beside the text of its cites | For each claim: supported, partly supported or not supported, with a reason |
| Updater | Code; a model for changed rows and for replayed checks whose output differs | Both releases' evidence | Each fact carried forward, retired or held |
| Scorer | Code plus a stronger model as judge | The run files and the answer key | Result tables. It is outside the brain |

### What is decided by code and what by the model

Code decides everything that has a right answer that can be computed: whether a quote really appears in its evidence, whether a cite points at something real, which facts are visible for a release, what happens to a fact when its evidence changes, whether a budget was exceeded. The model does the work that needs reading and judgement: turning a function or a documentation section into plain statements, choosing where to look next, writing the script for a live check, deciding whether it has enough, and wording the answer. It also gives two narrow readings: whether a cite supports a claim, and whether two runs of a live check show the same behaviour.

### Why one answering agent and not a planner, a retriever and a judge

I considered splitting it. The split would mean one prompt writes a plan, another runs it, a third judges the result, and each handover passes a summary. The useful information here is evidence ids and exact observations, and summaries lose those. A single session keeps them in view from the first search to the final cite. I did separate the check that an answer is acceptable. Most of it is code, because "does this cite point at something real" should not depend on a model's opinion. Whether the cited text supports the claim does need reading, so a separate model call decides that, and it sees only the claims and the cited text. In the first R2 run, 19 of 46 answers were rejected at least once before being accepted, most often over the format of a conflict link (section 10).

### Why separate agents for the test author and the triager

Their inputs, outputs and budgets differ, and the assignment asks that they depend on the brain. They share nothing with the answering agent except the commands.

### No framework

A session is one non-interactive run of the Claude command line with a fixed prompt and a short list of allowed command prefixes. The model is Claude Haiku for every role inside the brain, and Claude Sonnet only for judging. One 100-line file starts a session and records the commands it ran, which is also the route log.

## 7. Knowledge schema

The notebook is one SQLite file with four main tables.

```
evidence(id, source, locator, release, sha256, text, file)
   source: doc | ui | code | test | issue | live | human | search
node(id, kind, name)
   kind: feature | endpoint | screen | code | test | doc | issue | pull
fact(id, subject -> node, predicate, object -> node, value, quote, evidence -> evidence,
     confidence, valid_from, valid_to, last_verified, status, origin, conflicts_with -> fact)
   predicate: says | part_of | handled_by | tested_by | documented_in
   status: active | retired | not_found        origin: build | live | human
procedure(id, intent, script, uses, last_ok_release)
```

A full-text index over `evidence.text` sits beside it. Screens are stored as image files and indexed by their visible text.

```
  doc section --part_of--+                      +--part_of-- screen
                         v                      v
  endpoint --part_of--> FEATURE (8 of them) <--part_of-- test
     |  \                 ^   "says" statements, each with a quote and its evidence
     |   documented_in    |
     |        v         part_of
     |   API reference    |
     +--handled_by--> function --tested_by--> test
```

### How the five sources connect

Every captured piece that concerns label behaviour is linked to one of eight features ("scoped label", "label filter", and so on). A feature's statements come from documentation, screens, code and tests, each keeping its own evidence. Three kinds of link are computed without a model: an API endpoint to the function that handles it, a function to a test that calls it, and an endpoint to its entry in the API reference. At R1 the notebook held 551 evidence rows and 531 facts: 304 statements and 227 links.

The tracker is handled differently. Its items (342 issues at R1, plus 12 pull requests added by the update) are evidence that can be searched, and they have nodes, but no facts are drawn from them. The release changelog is treated the same way. A bug report is a claim about some past version, often wrong, and I did not want such claims served as product behaviour. The cost is that "which issue reported this" is answered by search and not by a graph edge.

### How a fact carries its lifetime

`valid_from` is the release whose evidence produced it. `last_verified` is the latest release at which it was confirmed. `valid_to` is set when it is retired. One rule decides visibility: a fact holds at release R when `valid_from <= R`, `last_verified >= R`, and `valid_to` is empty or later than R. A question without a release uses the current one. This rule stops an R1 fact from being served as current. After an update, a fact that was not confirmed at R2 has `last_verified = R1` and drops out of the current view while still answering "as of R1".

### Absence

"Looked and found nothing" is a fact row with status `not_found`. Its evidence has source `search` and its text is the list of what was searched. "Never looked" is the absence of any row. A `not_found` note is returned by `facts`, so the next person asking sees that someone looked and where. It is never carried to a new release, because looking has to be repeated. And an answer of "unknown" is rejected unless it lists what was searched, so the note cannot be empty.

### The schema against the queries it serves

| Query | Where it runs | What it needs from the schema |
|---|---|---|
| Facts matching words, plus one link away | `facts`, on every question | Subject, object and value to match; shared nodes for the hop |
| The same, as of an earlier release | "as of R1" and "what changed" questions | The three lifetime columns |
| Best facts within N tokens | Test author | Confidence to rank |
| Word search within a source and release | Every question; duplicate search in triage | The full-text index, `source`, `release` |
| Does this cite resolve | `answer` | Ids of facts and evidence; path, lines and tag for code |
| Old row against new row | Update | `locator` (or function name) and `sha256` |

### Why one SQLite file

A copy of the file is a snapshot. Every evaluation run works on its own copy, so runs cannot contaminate each other, and the notebooks in `snapshots/` are such copies: the build at each release, and the copies the sample answers and the triage were written into. A graph database would add a server and a query language for a graph of about 600 nodes whose only traversal is one hop.

### Confidence

A fixed number per source: a person's correction 1.0, the running application 0.9, tests 0.8, code 0.7, documentation 0.6, a "looked and found nothing" note 0.5, the tracker 0.4, with 0.05 added when a claim rests on two different sources. It is an ordering, used to rank and to decide which side of a conflict to prefer. I did not calibrate it, so it should not be read as a probability.

## 8. Routing

The answering agent chooses its own route. The prompt gives it an order of preference and a few rules, and the commands make the cheap routes cheap:

1. Stored facts first, then text search when facts are thin.
2. The source code at the right tag when the question is about how something is built.
3. The running application when only running it can tell, after first searching earlier live runs for the same check.
4. For an older release: `--as-of` and the code at that tag. The live application counts only for the release it is running, and every live result names its release.
5. For "what changed": both releases, each through its own view.

In the first R2 run all 46 questions started with `facts`, 45 used text search, 45 read code at a tag, and 33 went to the running application. The mean was 11.8 model turns. Images were reached only through their text. The code graph tool was offered and used in 3 of the 138 answers across the three full runs; the agent preferred plain search of the source, so for answering it did not earn its place. It did earn it in the update, where it finds the callers of changed functions.

### First route wrong, example 1 (Q13, first R2 run)

"In v28.0.0, what does the API return if I delete the same repository label twice?" After reading the v28.0.0 code, the agent ran the check in the running application to confirm. The application was v28.4.0, so the observation could not answer a question about v28.0.0. The live result named its release, the agent went back to the v28.0.0 source, and answered from that, adding: "A live run matched this, but it was on v28.4.0, not v28.0.0." The answer was correct. The wasted step cost one turn.

### First route wrong, example 2 (Q40, practice run)

"How many labels can a repository have before the label picker becomes noticeably slow?" The right answer is "unknown": nothing in the sources states a number. The agent instead created 10, 300 and 1,000 labels in the running application, timed the picker, and answered with its timings. That is an inventive route and the wrong one, because a quick timing on one laptop is not a product fact. The scorer marked it wrong. I added one general rule to the prompt (a number or limit needs a source that states it, and an answer that amounts to "the sources do not say" has the status unknown), and in every later run Q40 came back as unknown.

### A wrong route that the first version did not catch (Q28)

In a practice run the agent cited the comment above the handler, which repeats the API reference's wrong sentence that the filter returns issues with "any" of the labels. The claim was accepted, because the cite was real. The check confirmed that a cite exists and never asked whether it supports the claim.

It now asks. After the code checks pass, one model call without tools reads each claim beside the text of its cites and marks it supported, partly supported or not supported. "Not supported" sends the answer back with the reason. In the three full runs this rejected 5, 2 and 4 submissions. On Q28 in the first run it refused a claim that the filter requires all labels, because the cited live run also held a case (a space after the comma) where an issue with one label came back. The accepted answer separates the two cases.

The check reads at most the first 3,000 characters of a cited text. I saw one confused verdict, on Q33, where the reason ends "the claim is supported" and the verdict says the opposite. If the check itself fails twice, the answer is accepted unchecked and the log says so, which happened 0, 1 and 2 times in the three runs.

## 9. Enough, or not enough

The agent decides it has enough, and the notebook checks the minimum:

- Every claim carries at least one cite, and each cite must resolve to a stored fact, a stored evidence row, or real lines of the source at a named tag.
- The prompt asks the agent to list the parts of a question first (two releases, create and delete) and give each part a claim.
- A number or a limit needs a source that states it.
- Each claim must be supported by the text of its cites, as judged by the check described at the end of section 8.

The path of one submitted answer (if the model check cannot be run, the answer is accepted and the gap is recorded):

```mermaid
flowchart TD
    A["The agent submits an answer<br/>claims, each with cites"]
    B{"Code: is the form right, and does<br/>every cite point at something real?"}
    C{"Model, no tools: does the cited<br/>text support each claim?"}
    X["Rejected<br/>the reasons go back to the agent"]
    D["Accepted<br/>its findings are stored as facts"]
    A --> B
    B -- "no" --> X
    B -- "yes" --> C
    C -- "not supported" --> X
    C -- "supported or partly supported" --> D
    X -- "the agent tries again" --> A
```

### When it stops

When the notebook accepts the answer, or at a ten-minute limit per question. There is no cap on turns; the longest answer in the first R2 run took 23.

### When it says "unknown"

When the sources do not hold the answer and trying could not settle it. The answer must list what was searched, and that list is stored as a `not_found` note. Example, Q43: "What share of Gitea installations use scoped labels?" Unknown after four turns, with the searches listed.

### When it asks a person, and what it asks

When the facts are established but the question turns on a decision that only the team can make. Example, Q07 at R1: "Can a repository have its own label with exactly the same name as an organization-wide label, and is that considered a bug?" The agent established from the code that it is allowed, and then asked: "Should a repository label be allowed to share its name with an organization label (current behaviour in v28.0.0 and v28.4.0), or should Gitea block or warn about it, and is the current behaviour a bug?" The maintainers' actual ruling sits in a tracker issue that I had held out of the brain for the triage test, so asking was the right outcome. At R2 the agent did not ask. In all three full runs it answered the question itself, which the key counts as wrong.

### Where this fails

The status is the agent's own judgement and nothing in code checks it. Three questions show it.

- Q42 asks why two APIs treat multiple labels differently and what the original design reason was. The agent explains the mechanism correctly, states that no design reason is recorded, and still labels the answer "answered". It did this in five of the six R2 runs that started from a fresh notebook.
- Q41 asks when a setting will become available through the API. The key says "unknown". In all three full runs the agent asked a person.
- Q07, above, is answered at R2 where the key expects a question to a person.

## 10. Whom to believe

About what the product does, the running application wins, then the product's tests, then the code, then the documentation, then the tracker. A person's correction outranks all of them. Both sides of a disagreement are kept and linked; nothing is deleted because something else disagreed with it.

### A real conflict

The API reference for listing a repository's issues says of the `labels` parameter: "Fetch only issues that have any of these labels." The application returns only issues that have all of them, on both releases. The notebook holds both:

- Fact 99, from the API reference (documentation, confidence 0.6).
- Fact 675, from a live run during the first R2 run: "On v28.4.0, GET /repos/{owner}/{repo}/issues with labels A,B returns only issues that have both labels (AND), not issues with either label." (running application, 0.9). Its `conflicts_with` column points at fact 99.
- Fact 676, from the code that builds the query (0.7), linked to fact 99 in the same way.

A later question about this filter gets all three, sees which is more trusted and why, and can cite the live run.

### Where the rule is too crude

The New Label screen carries help text suggesting that a name like `scope/item` makes a label exclusive. The statement writer turned that into a fact with the confidence of a screen (0.9), above the code (0.7) that shows the Exclusive option is what matters. Help text on a screen is documentation, and my per-source number could not tell the difference. Section 12 shows a person correcting it.

### Conflict links are checked before they are stored

The answering agent may mark a claim as contradicting a stored fact. In the first version nothing checked that mark, and after one run several of its 19 links joined facts that agree. The agent had used the field to mean "related to".

The support check now reads each proposed link and drops one that is not a real contradiction, keeping the claim. After the first R2 run six links remained. I read all six and each is a real disagreement: three with the API reference's "any of these labels" sentence, two with the documentation's rule that an issue holds only one exclusive label of a scope, and one with its rule about where the slash may sit in a scoped name.

The agent still proposes wrong links (dropped in 14, 11 and 13 answers of the three runs) and still gets the field's format wrong. In the first R2 run 17 of 72 submissions were rejected for the format alone, which costs a turn each time. Rewording the instruction made no difference and I have not found the cause.

## 11. Change

Moving to R2 runs the same capture again at the new release and then settles every fact that was current. Nothing is overwritten: R2 evidence is stored beside R1 evidence. The diagram shows what happens to one fact; the steps below give the detail.

```mermaid
flowchart TD
    F["A fact that was current at R1"]
    O{"Where did it come from?"}
    H{"Is its evidence<br/>the same at R2?"}
    K{"Is it code that calls<br/>a changed function?"}
    RP{"Replay its saved script at R2:<br/>is the behaviour the same?"}
    CARRY["Carried<br/>current at R2"]
    RETIRE["Retired<br/>still answers as of R1"]
    HOLD["Held<br/>out of the current view"]
    F --> O
    O -- "built from a source" --> H
    O -- "learned from a live check" --> RP
    O -- "a person's correction" --> CARRY
    O -- "a note that nothing was found" --> HOLD
    H -- "changed or gone" --> RETIRE
    H -- "yes" --> K
    K -- "no" --> CARRY
    K -- "yes" --> HOLD
    RP -- "same" --> CARRY
    RP -- "different" --> RETIRE
    RP -- "unclear, or the replay failed" --> HOLD
```

1. Pair each R1 row with its R2 counterpart: by function name for code and tests (line numbers shift), by locator for everything else. Unchanged means the same hash.
2. Settle each fact that was current:
   - *Carried* (its `last_verified` becomes R2): its evidence is unchanged. For code there is one more condition: no captured function that it calls has changed. The code graph supplies the callers of every changed function.
   - *Retired* (`valid_to` = R2): its evidence changed or is gone. It still answers "as of R1".
   - *Held* (left as it was, so it drops out of the current view): unchanged code that calls changed code, and every "looked and found nothing" note.
   - Facts learned live are settled by replaying their saved script on the new release. Identical observations carry the fact, once the throwaway names, the application's address and long time-based numbers are masked. When they differ, a model compares the two sets of observations and says whether the behaviour is the same (carry), different (retire) or unclear (hold). A replay that fails holds the fact.
   - A person's corrections are always carried.
3. Read again only the rows that are new or changed. Apart from judging replays, this is the only model work.
4. Add the pull requests merged between the two releases. The git log between the tags, restricted to label files, gives 6 of 179 commits, and the 12 pull requests behind them (each fix and its backport) become tracker evidence.

| | First build (R1) | Update (R1 to R2) |
|---|---|---|
| Model calls | 23 | 3 |
| Tokens through the model | 164,398 | 22,883 |
| Model time | 309 s | 37 s |
| Facts | 531 written | 481 carried, 50 retired, 68 new |

Reading the sources again takes about the same time either way, a few minutes, most of it the tracker. The saving is in model work: about a seventh of the tokens.

### How I know nothing stale survived

A read-only query on the R2 notebook: of 549 current facts, none rests on evidence whose counterpart changed or is gone; all 50 retired facts are still returned with `--as-of v28.0.0`; none of them appears in the current view. The second safeguard is the visibility rule itself: a fact is current only if something confirmed it at R2.

### What the numbers hide

- 46 of the 50 retirements come from evidence that changed and 4 from evidence that is gone. The changelog file does not exist at the v28.4.0 tag, but its rows produce no facts, so its disappearance retires nothing.
- All five screens compared equal, with relative times such as "3 minutes ago" masked. Screens are compared as text, so a change that is only visual would pass unnoticed.
- No fact was held in the clean update. The dependency check looks only at captured functions, so a change deeper in the product that alters label behaviour would be missed.
- On a notebook that had already answered the R1 questions, 24 saved live checks were replayed: 10 gave identical observations, 8 differed in wording and were judged the same behaviour, and 6 were judged different. Of 99 learned facts, 66 were carried and 33 retired, for 17 model calls. Nine other facts were held: five "looked and found nothing" notes and four built facts caught by the rule about callers of changed code.
- I read the six "different" verdicts. Three are real changes: for example, creating a repository with a label set that does not exist answered 422 on R1 and 500 on R2. One is unclear. Two are wrong, because the page footer with its version and render time was part of the observation. A needless retirement costs a repeat investigation and a wrong carry would serve a stale fact, so the error is in the safe direction.

## 12. Memory

### What is kept from an investigation

- The observations of a live run, as evidence with the release it ran on and a screenshot.
- The script that produced them, as a procedure with a use count.
- Each claim of an accepted answer that rests on a live run or on cited source lines, as a fact with origin "live".
- An accepted "unknown", as a `not_found` note listing what was searched.

### When a finding becomes a fact

When the notebook accepts the answer that states it. An observation that no accepted answer used stays as searchable evidence only.

### When an investigation becomes a procedure

I did less here than the assignment describes. Every script that runs successfully is saved at once, and running the same script again raises its use count. Reuse works by search: before trying something, the agent searches earlier live runs, and it can replay a saved script by id. The updater replays them too. There is no step that notices "this has been investigated three times" and promotes it.

### The second time

I ran the 46 R2 questions on a fresh notebook, then ran them again on the notebook the first pass left behind.

| | First pass | Second pass |
|---|---|---|
| Correct | 35 of 46 | 38 of 46 |
| Mean cost per answer | $0.0103 | $0.0084 |
| Mean time | 48.3 s | 39.3 s |
| Mean turns | 11.8 | 9.6 |

The second pass is 18% cheaper and 19% faster, and no less correct. 38 is above all three first-pass runs, but identical runs differ by three questions, so I do not claim an accuracy gain. The saving comes from the agent finding an earlier live run of the same check, or a fact an earlier answer stored, and citing it. It is modest because the agent still re-reads code to be sure.

A notebook that had answered the R1 questions and was then updated to R2 scored 34 of 46 at $0.0099 per answer. That is within 4% of a fresh notebook's cost and no more accurate, so what was learned at R1 gave almost no saving after the update. The update had retired 33 of its 99 learned facts (section 11). I did not look further into why the remaining 66 helped so little.

### How a wrong memory is found and removed

- A person can run `correct`, which retires the fact and adds the person's statement with the highest confidence. In the sample, a QA lead corrects the help-text fact from section 10. The next `context` for "scoped label" puts the correction first, and the next answer to "Is a slash in a label's name enough to make it scoped?" cites it. That answer had been right before the correction as well, because the agent checked the code and the application; the demonstration shows the correction being used, not a wrong answer being fixed.
- An update replays the saved script on the new release and retires what no longer holds.
- A later finding can be linked as conflicting with an old fact, and the more trusted one ranks first.
- Nothing re-checks a learned fact within one release, so a wrong live finding stays until a person or an update removes it.

## 13. Evaluation

### How I know an answer is right

There is an answer key, written before the brain could answer anything, by a separate process that never saw the brain's code. Each of the 46 entries has an expected status, an expected answer, a short list of things a correct answer must contain, and the evidence behind them: a file and line at a tag, an issue number, or the exact calls made. 40 of the 46 expected answers were confirmed by running both releases. An answer is correct when its status matches, every required item is present, and nothing in it contradicts the expected answer.

Presence and contradiction are judged by a model, one question at a time. I started with the same small model that answers. Scoring one unchanged run twice flipped 3 of 38 verdicts, so I moved the judge to a stronger model. I also read every practice answer and every R1 miss myself.

### What reading the misses found

R1 is scored on 38 of the 46 questions: the seven about what changed between the releases, and one that asks about v28.4.0 by name, cannot be asked of a notebook that knows only R1. The first R1 score was 28 of 38. Six of the ten misses were faults in the key: it demanded details the question had not asked for, or assumed test data the agent had no reason to reproduce, and in one case the expected answer rested on a tracker issue that I had deliberately kept out of the brain. I fixed those six entries and listed each change with its reason in `eval/README.md`. The first score is kept beside the corrected one. One miss exposed a fault in my test setup: live checks shared one organization, so labels left by earlier checks changed later results. Each live check now gets its own organization. After the second set of runs I corrected one more entry (Q18), which demanded a detail the question had not asked for. It is in the same list.

### If the system ran 100 times on the same question

I ran all 46 questions three times, each run on a fresh copy of the R2 notebook. The totals were 35, 32 and 34. The 32 includes one question (Q02) that the judge failed to score in two attempts, which counts as wrong.

| Across the three runs | Questions |
|---|---|
| Correct every time | 30 |
| Correct twice | 1 |
| Correct once | 9 |
| Never correct | 6 |

So about two thirds of the set is stable and right, six questions are stable and wrong, and ten depend on the run. Over 100 runs I would expect the first group to be right almost always and the last six almost never. Three runs are too few to put a rate on the ten in between.

The six stable failures fail the same way each time:

- Q06 and Q24 leave out one detail the key requires. Q24 never mentions that an issue created with two exclusive labels of one scope keeps both.
- Q33 asks what happens when two labels in one repository share a name. The agent tests a repository label against an organization label, which is the case a captured pull request describes, and concludes that one label is used. In the application both are attached.
- Q07, Q41 and Q42 give the wrong status (section 9).

Runs can be compared without a person: every claim names its evidence, and the stored observations of live checks can be compared directly. Agreement between runs is not correctness, though. The six stable failures agree with themselves every time.

### Keeping the question set from flattering the system

- The questions were written from the sources, not from what the brain could do. Several are built so that the obvious source gives the wrong answer.
- The process that built the brain never saw the key. It had eight practice questions without answers, and the prompt was adjusted on those. Those eight are in the 46; without them the three R2 runs score 30, 27 and 27 of 38.
- An answering session cannot read the key: it may only run a fixed list of commands, and the scorer invalidates any run whose commands mention the key's folder.
- The 14 bug reports used for triage, and anything that mentions them, are excluded from capture.

What still flatters it: one feature area, one person's view of what a good question is, and a key that I corrected after seeing results.

### The switched-off runs

Each run used the 46 questions at R2 on a fresh copy of the same notebook. The three full runs are shown together because the spread between them is the yardstick for the other three columns.

| Kind | Full, run 1 | Full, run 2 | Full, run 3 | No graph | No live checks | No memory |
|---|---|---|---|---|---|---|
| Joins three or more sources | 4 / 7 | 3 / 7 | 4 / 7 | 6 / 7 | 6 / 7 | 5 / 7 |
| As of R1 | 7 / 7 | 6 / 7 | 6 / 7 | 6 / 7 | 6 / 7 | 6 / 7 |
| Changed between releases | 3 / 7 | 5 / 7 | 5 / 7 | 3 / 7 | 4 / 7 | 4 / 7 |
| Documentation against application | 5 / 6 | 5 / 6 | 5 / 6 | 5 / 6 | 5 / 6 | 5 / 6 |
| Only by trying | 12 / 13 | 10 / 13 | 10 / 13 | 12 / 13 | 9 / 13 | 11 / 13 |
| Unknown | 4 / 6 | 3 / 6 | 4 / 6 | 4 / 6 | 3 / 6 | 3 / 6 |
| Total | 35 / 46 | 32 / 46 | 34 / 46 | 36 / 46 | 33 / 46 | 34 / 46 |
| Mean turns | 11.8 | 11.3 | 12.8 | 14.8 | 13.1 | 13.9 |
| Mean cost | $0.0103 | $0.0094 | $0.0104 | $0.0101 | $0.0102 | $0.0105 |

The full runs span 32 to 35 and the switched-off runs score 36, 33 and 34. No switched-off run falls below the full runs, so on answer accuracy this evaluation does not show that any of the three parts earns its place.

- Live investigation. "Only by trying" is 9 of 13 without it, against 12, 10 and 10 with it. That is the expected direction and it is inside the spread. It also shows that my try-only questions were less try-only than I intended: the agent got 9 of them right by reading the handler code and predicting what it does. Its other jobs are not in this table: the test author explores a page with it, and the update replays its saved checks.
- The graph. Without it the agent took more turns (14.8 against 11.3 to 12.8) and reached the same evidence through text search and code, at the same cost. The switch was not complete: it turns off `facts`, and `context` stayed reachable. All 46 questions tried `facts` and were refused, three then used `context`, and five answers cite a stored fact by number. So this column understates what removing the graph entirely would do. The graph's other jobs are the lifetime rule that keeps R1 facts out of current answers, the ranked context for the test author, and the update.
- Memory. With memory off, the runner restores a fresh notebook before every question, so nothing learned on one question reaches the next. Accuracy is unchanged. A single pass over 46 different questions has little to reuse, so the direct test is the second pass in section 12, where memory saves 18% of the cost.
- One row runs against expectation. The questions that join several sources scored 3 or 4 of 7 in the full runs and 5 or 6 in the switched-off runs. Q06 was wrong in all three full runs and right in all three switched-off runs. I have no explanation other than chance.

### The test author

Given "scoped label", it received the best facts that fit in 3,000 tokens, explored the New Label form with live checks, and wrote a test. The test opens the form, checks its fields and the help text on the Exclusive option, saves `scope/item` and finds it in the label list, and checks that filtering the issue list by a label shows the right issue. The header of the file names the three facts it asserts and their evidence. The test passes against the running application. It used 8,050 output tokens against a budget of 12,000, and about one cent against a cap of $0.15. It is a modest test. It does not check the main rule, that a second exclusive label of the same scope replaces the first, and one of its two filter assertions is weaker than it reads: it looks for the word "one" anywhere on the page, and the page always contains it.

### The triager

It was given 14 real reports, title and body only. Each report has a budget of 15,000 output tokens and $0.15. In the last attempt none went over: the mean was 6,099 tokens and the largest 14,368. What the triager reads is limited per command (25 facts, 20 search results) and has no total limit.

| Attempt | Correct | What changed |
|---|---|---|
| 1 | 4 of 14 | First prompt |
| 2 | 5 of 14 | Rules for telling a defect from designed behaviour; 7 reports left without a verdict |
| 3 | 9 of 14 | A verdict is always given, with a sentence on what could not be checked |
| 4 | 8 of 14 | Same prompt, on the rebuilt notebook |

The prompt was tuned on these same 14 reports, so the last two scores should be read as optimistic. In attempt 4 the triager got 4 of 5 "expected" reports, 3 of 5 regressions and 1 of 4 duplicates. Duplicates are the weak spot. Two were labelled "expected" because the original report lies outside the captured slice and the brain had nothing to match. One (#23545) was recognised as a duplicate and matched to a different earlier report than the one the maintainers chose. One "expected" report (#33509) the brain called a duplicate of an earlier open report, which it is; the maintainers' label was "expected", which it also is.

The larger problem is the test set. Most of the regression reports concern versions (1.22 to 1.24) older than both releases the brain knows. In attempt 2 the agent said so honestly and declined to label them. I think that was the more truthful behaviour, and it scored worse.

## 14. Scope decisions

### Where the depth went

- No fact is stored without a quote found in its evidence, and no claim is accepted without a cite that resolves. Each rule is enforced in one place in the code. A claim is also read against the text it cites before it is accepted.
- Every fact carries its lifetime, one rule decides what is visible at a release, and the update settles each fact.
- The agent writes and runs real browser and API checks in isolation, and their results become evidence.
- The measurement: a key written first, a scorer, three full runs beside three switched-off runs, and reading the misses.

### What I cut or left thin

- One feature area. Nothing shows the approach holds for a second.
- Images are indexed by the text on the screen. There is no search by what a screenshot looks like.
- The tracker is searchable text with no graph edges. "Reported in" and "fixed by" links were planned and not built.
- Pull-request history is thin. The R1 notebook holds 342 issues and no pull requests, because the source checkout starts at R1 and has no earlier log. The update adds the 12 pull requests merged between the releases that touch label files. They are searchable text with no edge to the function they changed, and one of them misleads the agent on Q33.
- A fact's quote is checked when the fact is stored and not again. When the same live check is run a second time on one release, its evidence row is replaced by the new run's observations, so a fact learned from the first run can end up quoting text that is no longer there. Six learned facts in the two notebooks behind the sample answers are in that state (four at R1, two at R2); none of the built facts is. The fix is to keep each run as its own evidence row.
- Function-to-test links use name matching and skip methods.
- The one-link expansion in `facts` is coarse. Every statement hangs off one of eight feature nodes, so one matching fact pulls in most of its feature, and the ranking by matching words does the real selection. This is part of why switching the graph off changes so little.
- Which facts are visible at a release is enforced when facts are fetched. The acceptance check confirms that a cited fact exists and does not check that it is current, because a claim about an older release may rightly cite a retired fact.
- Facts held back by an update are not re-read automatically.
- A procedure is saved on first success, not after repetition.
- The test author produced one test. The triage test set is poorly matched to the two releases.
- Confidence is a fixed number per source.
- The support check and the comparison of replays are model judgements that I spot-checked and did not measure. I found one confused support verdict and two wrong replay verdicts.
- Each switched-off configuration was run once and the full system three times. That is too few to rank the parts.
- The live check runs model-written Python with reduced built-ins. That guards against accidents and is not a sandbox. It is acceptable only because the target is a throwaway local instance.
- Everything was run on Windows. The scripts are written to be portable and were not run elsewhere.
- Cost is reported at list price for comparison. The runs themselves used a subscription.

## 15. With another week

1. Make the evaluation able to tell configurations apart. Three full runs span 32 to 35, so a change worth two questions is invisible, and I could not show whether the support check or the pull-request capture helped or hurt. I would run every configuration five times and report the spread, keep the 30 stable questions as a regression set, and work through the other 16 by cause. Three of the six stable failures are a wrong status, and part of that can be checked in code: an answer whose claims say that no source states the reason should not be accepted as "answered". This comes first because without it I cannot tell whether any later change is an improvement.
2. Give the tracker edges, and test triage on reports the brain can judge. With "reported in" and "fixed by" links from issues and pull requests to features and functions, a regression could be shown from history, and a pull request would be read together with the code it changed. The Q33 failure came from a pull request read without that context. Then rebuild the triage set from reports filed against the releases the brain knows.
3. Remove the known waste, then add a second feature area. The format mistake in conflict links costs a turn in about a third of answers. The page footer makes replayed checks look different when they are not. Facts held back by an update are never read again. After those, a second area such as milestones would show which parts of the capture are specific to labels.
