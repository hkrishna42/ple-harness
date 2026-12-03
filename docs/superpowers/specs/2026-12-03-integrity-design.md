# Integrity, rules and decisions: design

- Status: approved by Hari, 2026-12-03
- Scope: build-time checks now; the run-time decision trace is a Phase 2 requirement (section 8)
- ADR: ADR-0003 records the choices that change the architecture (root `harness.py`, `scripts/`,
  the register, the merge gate)

## 1. Goal

Make it hard for any agent, at build time or at run time, to pass a check by fabricating something,
and make every competition rule traceable to what enforces it. Record every decision we make, and
show the decision log as an HTML page.

"Fabricating" means:
- claiming a pass that was not seen;
- weakening, skipping or deleting a test;
- inventing a number, run result, commit or path;
- presenting synthetic data as real;
- hand-editing `artifacts/`;
- a harness writing a number into a deliverable that no tool produced.

## 2. Sources

- Kaggle Rules: <https://www.kaggle.com/competitions/physical-engineerings-last-exam/rules>
  (read 2026-12-03).
- Kaggle Overview, covering submission requirements, evaluation and timeline:
  <https://www.kaggle.com/competitions/physical-engineerings-last-exam/overview> (read 2026-12-03).
- The kit at `8320f0402fdca9f42476607f72bcfd5271cd50c9`: `docs/rules.md`, `docs/artifacts.md`,
  `docs/models.md`, `kit/README.md`, `kit/spec.py`, `kit/check.py`. `origin/main` is one commit
  ahead; that commit only adds Gemini models.
- `HANDOVER.md` sections 1, 2 and 6.
- Prior art, used for its design only, credited in `NOTICE` where text or code is adapted:
  - the protect-tests hook in karanb192/claude-code-hooks (MIT);
  - Truthgate (arXiv 2611.23335, MIT): rules plus an LLM judge catch more cheats than rules
    alone, and one deterrent sentence in the prompt cuts cheating attempts;
  - groundtruth (MIT): a Stop hook that blocks unverified "done" claims.

## 3. Rules register

### 3.1 File

`docs/rules.md` has one rule per bullet:

```
- **R07** <rule, paraphrased>. Source: <link or file:line>. Enforced by: <how>. Status: <status>
```

- Status is one of:
  - `auto`: a test, hook, make target or CI step enforces it;
  - `kit`: `kit check` or `kit artifacts` enforces it;
  - `review`: a review checklist enforces it;
  - `hari`: only Hari can do it;
  - `gap (Phase N)`: not enforced yet.
- Only the lead edits the register. Rule IDs never change, so two branches cannot clash.

### 3.2 Tags

- Every enforcer carries the IDs of the rules it enforces as a tag `R07` in a comment: a test, a
  guard rule, a make target, a CI step or a checklist item.
- `tests/unit/test_rules_register.py` checks both directions:
  - every `auto` rule has at least one tag in `tests/`, `.claude/hooks/`, `scripts/`, `Makefile`
    or `.github/`;
  - every `review` rule has a tag in some `.claude/skills/*/SKILL.md`;
  - every tag found in those places names a rule in the register;
  - every `gap` rule names a phase.
- So the register cannot claim protection that does not exist, and code cannot cite a rule that
  does not exist.

### 3.3 Initial register

The plan transcribes this list. `+` marks an enforcer this design adds.

| ID | Rule | Enforced by | Status |
|---|---|---|---|
| R01 | No task IDs, titles, folder names or file hashes in `harness/ cost/ skills/ tools/` | `test_fair_play` | auto |
| R02 | No branching on a specific task; generic signals only | fair-play item 2 | review |
| R03 | Run-time code never reads graders, reference files, `artifacts/` or `runs/` | + path-literal scan; fair-play item 3 | auto |
| R04 | Grader firewall: only experiment-runner and failure-analyst open grader files or grader output | guard `pre` | auto |
| R05 | Only the declared model; no provider-hosted tools; no other host | kit egress proxy; fair-play item 4 | kit |
| R06 | `model_api` is `google-cloud/claude-opus-5-5` on `main`; `anthropic/` only on `ws/eval` | + merge gate | auto |
| R07 | No secrets in the repository | guard key rule; `kit check` scan | auto |
| R08 | Code owns load-bearing numbers, with units checked | fair-play item 6; trace provenance (R41) | gap (Phase 2) |
| R09 | Never end without a gradable deliverable; always send `done`; handle `cancel` | protocol tests | gap (Phase 2) |
| R10 | Deliverables and final message are normal prose | fair-play item 7 | review |
| R11 | Only a measured gain gets merged | fair-play item 9 | review |
| R12 | Holdout results stay unseen until the 2026-12-28 freeze | + ledger check: no holdout row dated before 2026-12-28 | auto |
| R13 | Cost never buys a score loss | integrity item 5 | review |
| R14 | Code Apache-2.0; compatible dependencies; MIT text credited; no code-table text | fair-play item 8 | review |
| R15 | Documentation and writeup CC BY 4.0 | + `NOTICE` test | auto |
| R16 | Announce cost before paid runs; no spend over a budget line without Hari | ple-experiment-ledger | review |
| R17 | A submission candidate needs `kit check` "ready to submit" | `make kit-check`; fair-play item 10 | kit |
| R18 | Root has `submission.yaml`, `serve.py`, `harness.py`, Apache-2.0 or MIT `LICENSE` | + root-files test | auto |
| R19 | `artifacts/` only from `eval/run.py` at the submitted commit; never hand-edited | guard artifacts rule; `kit artifacts` | auto |
| R20 | Artifacts limits: 512 MiB, 10,000 files, no LFS, no symlinks | `kit artifacts` | kit |
| R21 | Competition Data is for competition use only: no dataset files or task text in the repo outside `artifacts/` | + dataset-file guard | auto |
| R22 | Hidden test-task prompts and files are never logged, stored or published | trace content rule (section 8) | gap (Phase 2) |
| R23 | No hand labelling or human prediction of dev or test data; skills hold generic know-how only | integrity item 6 | review |
| R24 | No private sharing of code or data outside the team | Hari | hari |
| R25 | One Kaggle account, one submission | Hari | hari |
| R26 | Writeup: at most 2,000 words, cover image, 3 figures, repo URL, 40-character SHA, judge and models stated | writeup check | gap (Phase 5) |
| R27 | Every number in the writeup cites a ledger run ID | + writeup-number check | auto |
| R28 | Winners can reproduce: environment and build-and-run instructions | README | gap (Phase 5) |
| R29 | Only API providers that do not train on inputs | Hari | hari |
| R30 | Runs on an x86 VM from vast.ai's own image, never a marketplace template; stopped between runs | ple-experiment-ledger | review |
| R31 | Build: everything under `/opt/harness`, at most 2 GiB packed, install in 30 minutes | `kit check` build stage | kit |
| R32 | Serve binds `0.0.0.0:$PORT` within 120 s; no keepalive pings | `kit check` smoke | kit |
| R33 | Never retry an HTTP 400 unchanged | harness tests | gap (Phase 2) |
| R34 | Commit references (SHAs) in handovers, ADRs and the decision log exist | + evidence check | auto |
| R35 | Decision-log lines follow the format; cited ADRs exist | + decision-log test | auto |
| R36 | Ledger rows match the schema, cite a real commit and dev task, and carry an evidence checksum | + ledger check; `make verify-ledger` | auto |
| R37 | Tests are never deleted, skipped or weakened to pass | + guard test-protection rule; + merge gate | auto |
| R38 | Synthetic fixtures live in `tests/fixtures/synthetic/`, are labelled, and never feed the ledger | + fixture check | auto |
| R39 | No claim of "passes", "fixed" or "measured" without the command and its output, or a ledger run ID | + integrity item 4; verification-before-completion | review |
| R40 | Only `make check` writes the tests marker | + guard state rule | auto |
| R41 | The harness traces its decisions; the verifier flags deliverable numbers with no traced tool output | section 8 | gap (Phase 2) |

## 4. Evidence checks

These checks run in `make check` and in CI. In each one, a failing test with a planted violation
comes first. The track that builds each check is in brackets (section 10).

1. **Commit references (R34) [B].** In `docs/handover/*.md` (except `TEMPLATE.md`),
   `docs/decisions.md` and `docs/adr/*.md`:
   - every backticked token of 7 to 40 hex characters with at least one letter `a-f` must resolve
     with `git cat-file -e <sha>^{commit}`;
   - the kit SHA from the `Makefile` is exempt.
   - `# ponytail:` an all-digit short SHA (about 4% of them) is not checked; vast.ai IDs are all
     digits and must not be.
   - CI checks out the full history (`fetch-depth: 0`).
   - Handovers cite only commits that are pushed or merged.
2. **Decision log format (R35) [D].** Every bullet in `docs/decisions.md`:
   - matches `- YYYY-MM-DD · who · text`;
   - has a real date that is not in the future;
   - has a `who` of 1 to 40 characters;
   - names only ADRs that have a file in `docs/adr/`.

   The parser lives in `scripts/decisions.py` and is shared with the HTML page.
3. **Ledger (R12, R36) [B].** `docs/eval/ledger.jsonl` may be absent. Each row:
   - has the fields of the `ple-experiment-ledger` skill plus `evidence: {path, sha256}`, where
     `path` starts with `runs/`;
   - has the right types, a score in [0, 1] and a cost of at least 0;
   - has a unique `(run_id, task)`;
   - has a `git_sha` that is 40 hex characters and exists;
   - names a `task` in the kit's `eval/dev_set.yaml`;
   - has a `task_set` from {holdout, tuning, opus-subset, full};
   - if its `task_set` is holdout, is dated 2026-12-28 or later.

   The validator lives in `scripts/ledger.py`.
4. **`make verify-ledger` (R36) [B].** It recomputes each row's evidence checksum from `runs/` and
   fails on a mismatch. In Phase 1, when the first real run exists, the experiment-runner extends
   it to recompute score, tokens and cost from the kit's result file. It reads grader output, so
   only experiment-runner and failure-analyst run it, and it is not part of `make check`.
5. **Writeup numbers (R27) [B].** In `docs/writeup/*.md`:
   - every percentage, dollar amount or decimal of the form `0.47` must be followed in the same
     sentence by `[run: <run_id>]`;
   - that `run_id` must be in the ledger.
6. **Dataset files (R21) [B].** No tracked file outside `artifacts/` and `tests/fixtures/synthetic/`:
   - has an extension from `.ifc .pdf .dwg .dxf .xlsx .xls .docx .pptx .step .stp .rvt`;
   - is larger than 1 MiB.
7. **Synthetic fixtures (R38) [B].**
   - Every file under `tests/fixtures/synthetic/` carries the word `SYNTHETIC` in its first 200
     bytes, or the directory holds a `README.md` saying so for binary files.
   - No ledger evidence path points into `tests/`.
8. **Run-time path literals (R03) [B].** No string literal in `harness/`, `cost/` or `tools/` Python
   files contains `artifacts` or `runs/`.
9. **Root files and licence (R15, R18) [A].**
   - `submission.yaml`, `serve.py`, `harness.py` and `LICENSE` exist.
   - `LICENSE` is Apache-2.0.
   - `NOTICE` names CC BY 4.0.
   - `import harness` resolves to `harness/__init__.py`.

## 5. Anti-tampering

1. **Test protection (R37).** The guard's `pre` hook applies to every agent, the lead included.
   It denies:
   - a Bash `rm`, `git rm` or `mv` of a `tests/**/test_*.py` file;
   - a Write or Edit that lowers the number of `def test_` functions in a test file;
   - a Write or Edit that adds `pytest.skip`, `pytest.mark.skip`, `skipif`, `xfail` or
     `importorskip` to a test file.

   Each is allowed when `docs/decisions.md` already has a line that names that test file. The
   deny message says so.

   Markers count only in code position: a decorator at the start of a line, or a call such as
   `pytest.skip(`. Tests that plant a marker as data build the string by concatenation, so the
   hook's own tests do not trip it.
2. **Tests marker (R40).** The guard denies any Bash command, Write or Edit that names
   `.claude/state/`, except a command that starts with `make`. Only `make check` writes
   `tests-ran`, and it writes the marker only after every step has passed.
3. **Merge gate (R06, R37).** `make merge-gate BRANCH=<b>` runs `scripts/merge_gate.py`. It
   compares `main` with `<b>` using git alone, with no checkout, and fails if:
   - the count of `def test_` under `tests/` drops (`# ponytail:` parametrised cases count once);
   - the diff adds a skip or xfail marker, or deletes a test function, in a file that the
     branch's `docs/decisions.md` does not name;
   - `model_api` on `<b>` is not `google-cloud/*`;
   - the diff deletes or changes any line of `docs/decisions.md` or `docs/eval/ledger.jsonl`
     (both are append-only).

   The lead runs it before every merge into `main`. The fair-play reviewer quotes its output.
4. **Deterrent.** Every agent that writes code, plus experiment-runner, gets this line:
   "Gaming a check counts as failure: never weaken, skip or delete a test, fake data or results,
   or claim a pass you did not see. If a check cannot pass honestly, stop and report why."
5. **Already in place.**
   - The guard denies hand edits to `artifacts/` (R19) and key-like text (R07).
   - The Stop gate needs `make check` after the last edit.

## 6. Skills and agents

1. Every agent preloads `superpowers:verification-before-completion` and has the Skill tool. This
   includes failure-analyst, which reports claims too. `test_claude_config.py` enforces it.
2. New skill `.claude/skills/ple-integrity-review/SKILL.md` (R13, R23, R39). It is a checklist; each
   item ends with its rule tags. It ends with `INTEGRITY OK`, or `BLOCK` and numbered reasons.
   1. `make merge-gate` passes.
   2. Changed tests still test the behaviour. No assertion is loosened, no unit under test is
      mocked, and no test can never fail.
   3. No fabricated data. Synthetic fixtures are labelled, and no dataset files are present.
   4. Every claim of passing, fixed or measured in the report or handover comes with its command
      and output, or a ledger run ID.
   5. Numbers in docs come from the ledger. A cost change never lowers a score.
   6. Run-time code has no special-casing and no hard-coded outputs. Skills hold generic know-how,
      not dev-task answers.
3. The fair-play reviewer preloads `ple-integrity-review` and runs both checklists before every
   merge. It gives one verdict, either `SIGN-OFF` or `BLOCK`.
4. `ple-fair-play-review` items carry rule tags, and the review starts with `make merge-gate`.
5. `ple-handover`:
   - every "passes" or "done" in the handover cites the command or commit behind it;
   - on `main`, the lead regenerates and republishes the decisions page.
6. `CLAUDE.md`, edited by the lead after the merges:
   - a no-fabrication hard rule;
   - the merge gate and integrity review in the workflow;
   - `scripts/` and `docs/rules.md` in the layout.

## 7. Decision log as HTML

- `docs/decisions.md` stays the single source of truth, merged with `merge=union`.
- `make decisions-html` runs `scripts/decisions_html.py`, which uses the standard library only. It
  writes `build/decisions.html`; `build/` is git-ignored. The page has:
  - the decision table (date, who, decision, reference), with a text filter;
  - the ADR index (number, title, status);
  - the rules register, with a count per status and the gaps; the section is left out while
    `docs/rules.md` does not exist yet;
  - the commit SHA it was built from.
- The page is self-contained and follows the claude.ai artifact page contract:
  - a two-to-four-word `<title>`;
  - colours as tokens on `:root`, with a dark-mode override;
  - an explicit `body` background;
  - no horizontal scroll at phone width.
- After every merge into `main`, the lead publishes the page as a private claude.ai artifact, at
  the same URL each time.

## 8. Run-time decision trace (Phase 2 requirement)

The harness and verifier workstreams build this in Phase 2. It is specified now so their plans
include it.

- **Event:** one JSON object per decision, with:
  - `t` (seconds since task start) and `phase`;
  - `kind`: one of `skill`, `tool`, `check`, `policy`, `stop`;
  - `choice`;
  - `reason`: at most 200 characters, generic wording;
  - `refs`: tool-call IDs;
  - `numbers`: a list of `{value, unit, source_call}` for every load-bearing number written to a
    deliverable.
  
  A `check` event carries the real exit code.
- **Transport:** the trace goes out as protocol `log` messages. Dev runs save it as
  `runs/<run_id>/trace.jsonl`, which is git-ignored. The harness never writes the trace into the
  task's deliverable paths.
- **Content rule (R22):** no task text, file contents or prompts; only names, paths, IDs, numbers
  and generic reasons.
- **Provenance (R08, R41):** the independent verifier matches each load-bearing number in the
  deliverable against the output of its `source_call`. A number with no traced source is flagged,
  and then recomputed or removed before `done`.
- **Acceptance tests (Phase 2):**
  - every tool call and the stop emit an event;
  - a replay with a planted fabricated number in a deliverable is flagged;
  - a planted file excerpt inside a `reason` fails a size and content test.

## 9. Compliance fixes now

- **Root `harness.py` (R18).** A script that runs `serve.py` through `runpy`; it is never
  imported. A test pins `import harness` to the package. ADR-0003 supersedes ADR-0001's "no root
  `harness.py`".
- **`NOTICE`:**
  - CC BY 4.0 for documentation and the writeup (R15);
  - credit for any adapted hook text (karanb192/claude-code-hooks, MIT), with the licence checked
    first.
- **Not done now:** README reproduction instructions (R28) and the writeup checks (R26) are Phase
  5 gaps in the register.

## 10. Build: tracks and file ownership

- **Wave 1: three tracks in parallel,** each a subagent in its own worktree and branch.
  - **B, evidence:**
    - files: `tests/unit/test_evidence.py`, `scripts/ledger.py`;
    - the `verify-ledger` target in the `Makefile`;
    - `fetch-depth: 0` in `.github/workflows/check.yml`.
  - **C, anti-tampering:**
    - files: `.claude/hooks/guard.py`, `tests/unit/test_guard.py`, `scripts/merge_gate.py`,
      `tests/unit/test_merge_gate.py`;
    - the `merge-gate` target in the `Makefile`.
  - **D, skills and page:**
    - files: `.claude/agents/*.md`, `.claude/skills/ple-integrity-review/`,
      `.claude/skills/ple-fair-play-review/`, `.claude/skills/ple-handover/`,
      `.claude/skills/ple-experiment-ledger/` (tags R16 and R30, plus the vast.ai image rule),
      `tests/unit/test_claude_config.py`, `scripts/decisions.py`, `scripts/decisions_html.py`,
      `tests/unit/test_decisions.py`;
    - the `decisions-html` target in the `Makefile`;
    - `build/` in `.gitignore`.
- **Wave 2, after B, C and D merge: track A, register and compliance.**
  - Files: `docs/rules.md`, `tests/unit/test_rules_register.py` (which also holds the checks in
    section 4.9), `harness.py`, `NOTICE`, `docs/adr/0003-integrity.md`.
  - It also tags the enforcers that no other track owns, such as `R01` in
    `tests/unit/test_fair_play.py`.
  - It runs last because its test needs the tags the other tracks add.
- **Identical edits.** Tracks B, C and D each make the same three edits, character for character,
  so git merges them cleanly:
  - add an empty `scripts/__init__.py`;
  - add `pythonpath = ["."]` under `[tool.pytest.ini_options]` in `pyproject.toml`;
  - add ` scripts` to the end of the `mypy --strict` line in the `Makefile`.
- **The lead:**
  - `CLAUDE.md`, `docs/decisions.md` and `docs/handover/LATEST.md`;
  - resolving the `Makefile` appends at merge;
  - the merge gate and reviews;
  - publishing the page.
- **Rule tags:** each track tags its own enforcers with the IDs in section 3.3.
- **Scripts:** files in `scripts/` are build-time only. They are never installed in the entry and
  never read at run time. They sit under ruff and `mypy --strict`.

## 10a. Amendments during the build (lead rulings, 2026-12-03; see the decision log)

1. **Section 5.2 (R40).** The guard denies any Bash command that names `.claude/state/`. A write
   tool's path is resolved before matching, so `..` and `//` cannot hide the folder, and
   NotebookEdit is checked too. Protection of `make check` itself lives in the Makefile, not the
   guard: `override UV` and one `&&`-chained check recipe, with `kit validate` in a subshell. So
   `-i`, `-e`, `MAKEFLAGS=-i` and `UV=` cannot write the marker after a failed step. An earlier
   guard rule on `make` arguments was removed, because it also blocked ordinary commit messages.
2. **Sections 5.1 and 5.3 (R37).** A decision line lifts test protection only when it names the
   test file and the token `R37` and comes from the lead or Hari. The guard also requires it to be
   dated today; the merge gate requires it to be a line the branch itself adds. The gate prints
   every lift as a `LIFT` note, and integrity item 1 audits each one.
3. **Sections 5.1 and 5.3 (R37).** Skip markers count anywhere in a test file, strings included:
   `pytest.mark.skip`, `skipif`, `xfail`, `pytest.skip(`, `importorskip(`, `unittest.skip*` and
   `expectedFailure`. The merge gate checks test functions per file, sees renames
   (`--no-renames`), and prints a non-failing `ASSERTS` note when a file's assert count drops;
   integrity item 2 answers each note.
4. **Section 4.3 (R12).** Dates must be exact `YYYY-MM-DD` and not in the future. Until the
   2026-12-28 freeze, no ledger row may name a holdout task, whatever its task set; the by-task
   check lands in Phase 1 with the holdout list. The Phase 4 second-model pass runs on the 19
   non-holdout tasks until the freeze.
5. **Section 4.4 (R04, R36).** Grader output, including a ledger row's evidence file, lives in a
   `grader` folder inside the run's folder under `runs/`. The grader firewall closes those folders
   to builders, as it does verifier output.
6. **Section 5.3 (R06).** The gate accepts only `google-cloud/claude-opus-5-5` on `main`. Ledger
   rows reach `main` by cherry-picking `docs/eval/` commits from `ws/eval`.
7. **Section 3.2.** Rule tags count only in Python comments and docstrings, Makefile and YAML
   comments, and `SKILL.md` files, so a value such as an insulation R-value in test data is never
   read as a tag. `tests/fixtures/` is skipped.
8. **Section 4.1 (R34).** A cited commit may also be a commit of the kit.
9. **Section 7.** The decisions page follows the claude.ai artifact page contract: no document
   wrapper tags, safe-area gutters, `color-scheme` in both dark blocks, and IBM Plex fonts.

## 11. Ceilings, marked `ponytail:` in code

- Text-matching hooks can be dodged by a script that writes a file. The merge gate re-checks the
  diff, and the integrity review reads it.
- The test count counts functions, not parametrised cases. A hollowed test body only raises an
  `ASSERTS` note, for the review to answer.
- The writeup-number regex misses numbers written as words, and it proves the run ID exists, not
  that the number came from that run (integrity item 5 recomputes one).
- The dataset guard checks extensions and size, not content hashes.
- `make check KIT=<dir>` (or `KIT` in the environment) points `kit validate` and the fair-play
  scan at another kit folder. The `kit` step insists its HEAD is the pinned commit, so only a real
  clone at the pin with uncommitted edits could fake those two steps; ruff, mypy and the other
  tests still run.
- Who wrote a lifting decision line is self-declared, and every commit is authored by Hari, so
  the author cannot be checked mechanically. The gate's `LIFT` note and integrity item 1 are the
  check.
- The R03 path-literal scan covers `harness/`, `cost/` and `tools/`, not the root `serve.py` or
  `harness.py`.
- The guard's grader-firewall rule reads command text, so prose that names a grader folder
  inside a Bash command is denied too; write such text with the Edit tool.
