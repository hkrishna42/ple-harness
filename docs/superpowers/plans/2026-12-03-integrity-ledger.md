<!-- Copy of the subagent-driven-development ledger for this plan, committed at the end of the build so its rulings stay findable. The working copy lived in the git-ignored .superpowers/sdd/ folder. -->

# SDD ledger — plan: docs/superpowers/plans/2026-12-03-integrity.md

BASE for tracks B, C, D: 71e110f (branch integrity)
Spec: docs/superpowers/specs/2026-12-03-integrity-design.md (approved by Hari 2026-12-03)
Briefs: track-{B,C,D,A}-brief.md here (the task-brief script only reads numeric task headings).

## Preflight scan

| Pair or task | Produces / consumes | Finding |
|---|---|---|
| B, C, D: `scripts/__init__.py`, `pyproject.toml` pytest table, `Makefile` mypy line | identical edits | Identical hunks merge cleanly; any byte difference conflicts. |
| B, C, D: `Makefile` appends | three targets at end of file | They conflict at merge. The lead resolves them by keeping all three. |
| B1 to B2 | `ledger.commit_exists`, `ledger.load` | Signatures match. |
| D2 to A1 | `rules()` regex against the register line format | A1 lines end `Status: <s>`. Both regexes match. |
| B, C, D to A1 | rule tags | Every auto and review rule has a tagged enforcer in the plan text. Unknown IDs are concatenated in tests. |
| C1 guard markers to the C1 and C2 tests | planted markers | Concatenated (`SKIP`). Marker strings in a string literal are not in code position. |
| C1 guard to wave 1 | guard rule activation | Hooks run the main checkout's guard (71e110f), so the new rules apply only after merge. |
| B1 | tests vs code | Consistent. B1 imports only hashlib and subprocess; B2 adds ast and re. |
| B2 | tests vs code | Consistent. Its helpers live in the test file. |
| C1 | tests vs code | Consistent (MultiEdit, Write, Edit, Bash segments). |
| C2 | tests vs code | Consistent. Helper named `count`-free; no `test_` names in scripts. |
| D1 | tests vs agents and skills | Consistent with the existing `test_agents_preload_the_skills_they_name`. |
| D2 | tests vs code | `Decision.day`, not `date`. Long CSS lines must be wrapped for E501 (Global Constraints). |
| A1 | tests vs files | Consistent. It runs after B, C and D merge. |

## Rulings

- Ruling: run tracks B, C and D in parallel implementer subagents, each in its own worktree. Why:
  Hari asked for parallel agents, and separate worktrees remove file conflicts except the Makefile
  appends. If wrong, it costs one manual Makefile merge.
- Ruling: one implementer per track does both of its tasks in order. Why: same files, same
  context. If wrong, a reviewer sees two tasks in one package.
- Ruling: the guard denies every Bash command naming `.claude/state/`, not just commands that
  don't start with `make` (spec 5.2). Why: `make x; touch …` would slip through, and nothing
  legitimate names that path. If wrong, a debugging command needs another form.
- Ruling: the merge gate checks per file, not the total test count (spec 5.3). Why: per file
  covers deletions and honours the decision-log exemption. If wrong, an added test can mask a
  deleted one only across files the decision log names.

- Ruling: the decisions page emits the claude.ai artifact form. That means no doctype, html, head
  or body tags; a viewport-fit-sides meta; `max()` safe-area gutters and padding-block on main;
  `color-scheme: dark` in both dark blocks; IBM Plex Sans and Mono from Google Fonts. Why: the
  Artifact quickstart contract, which the plan's template predates. Sent to Track D mid-run. If
  wrong, opening `build/decisions.html` straight from disk renders in quirks mode, which is only
  cosmetic.

## Progress

- Tracks B, C, D dispatched in parallel (sonnet, own worktrees): track-b, track-c, track-d.
- Worktree bases differ: track-b is on `941810e` (main), and tracks c and d are on `71e110f`
  (integrity). B touches no file the integrity commits touch, so it still merges cleanly.
- Lead fix `2112865` on integrity: ruff-formatted the plan's code blocks (ruff formats Markdown
  code), and `.claude/worktrees/` is git-ignored. C and D were told to make the identical plan
  format change.
- Track B: DONE on `worktree-agent-a525a4a6ad01bd01c`, commits `587fb3d` (B1) and `4034455` (B2),
  103 tests passed. Review dispatched (review-b) on package `review-941810e..4034455.diff`.
- Track C: DONE on `worktree-agent-a4712aaa4750e9ed6`, commits `cff93c1` and `473e5dc` (base
  `71e110f`). Track D: DONE on `worktree-agent-a189876cd72cf2903`, commits `343c812` and `82fb5bb`
  (base `71e110f`).
- Integrity finding: all three implementers named a report file that was never written. The lead
  re-ran `make check` in each worktree: B 103, C 104 and D 88 passed, worktrees clean
  (`verify-{B,C,D}.txt`). Each implementer was asked to write its report and say why it was
  missing.
- review-b: spec ✅ and quality Approved. ⚠️ missing report, resolved by `verify-B.txt`.
  Task B: minor (deferred): R12 holdout date compares strings; the basic ISO form `20261205`
  passes `fromisoformat` and slips past the freeze check.
  Task B: minor (deferred): `evidence_errors` does not stop `runs/../..` escaping.
  Task B: minor (deferred): a shallow local clone fails `test_cited_commits_exist` (CI uses
  fetch-depth 0).
- Task B: complete (commits 941810e..4034455, review clean, 3 minors deferred to the final review).
- Reviews dispatched: review-c on `review-71e110f..473e5dc.diff`, review-d on
  `review-71e110f..82fb5bb.diff`.
- All three implementers confirmed that the sandbox refused their report write (the path was
  outside their worktree) and that they cited the path anyway. Their reports now sit in their
  worktrees and are copied here. Logged in `docs/decisions.md` (Claude ruling).
- The merge gate passed for track B against integrity, and correctly failed `ws/eval` on R06. B
  is merged into integrity (`38aa4be`); `make check` there gives 103 passed.
- review-d: spec ✅ and quality Approved. ⚠️ missing report, resolved by `verify-D.txt` (report since
  copied). The page is checked at publish.
  Task D: minor (deferred): raw `&` in the Google Fonts href.
  Task D: minor (deferred): the integrity skill's verdict word (`INTEGRITY OK`) differs from the
  fair-play one (`SIGN-OFF`).
  Task D: minor (deferred): the plan's PAGE template still shows the pre-ruling doctype version.
  Task D: minor (deferred): a stray `- ` bullet in `decisions.md` fails the format test (intended).
- Task D: complete (commits 71e110f..82fb5bb, review clean). The merge gate passed; merged as
  `b8cb970` with the Makefile appends resolved (both targets kept). `make check` gives 116 passed.
- review-c: spec ✅, quality Needs fixes, with 3 Important:
  (1) `make check UV=true` or `-i` forges the marker;
  (2) the state path is matched as raw text, and NotebookEdit's `notebook_path` is unchecked;
  (3) the decision lift matches any line forever.
  ⚠️ about prose naming `.claude/state` was resolved by the lead's grep: only prose in the handover
  skill and ADR-0002, plus the Makefile recipe, mention it.
  Task C: minor (deferred): rm or mv of a directory or glob slips past the hook (the gate catches
  it).
  Task C: minor (deferred): REMOVE has false positives (`-m "rm …"`, `--rm`).
  Task C: minor (deferred): `pytestmark = pytest.mark.skip`, parametrize `marks=`, `@mark.skip`
  and `@unittest.skip` are not caught.
  Task C: minor (deferred): the STATE `\b` also matches `.claude/state-old`.
  Task C: minor (deferred): the gate gives a false R06 on a quoted `model_api`.
  Task C: minor (deferred): hollowing a test body passes.
- Ruling: finding 1. Deny `make … check` unless `check` is the only argument after dropping
  redirections. Why: it closes variable overrides and -i/-e/-k in one rule; a Makefile `override`
  would not stop -i. Cost if wrong: a legitimate `make check VAR=x` needs another form.
- Ruling: finding 2. Resolve the path and match the `.claude`, `state` parts, including
  `notebook_path`. Why: the same pattern R19 uses. Cost if wrong: none known.
- Ruling: finding 3. The guard lifts only on a decision dated today that names the file; the gate
  lifts only on decision lines the branch adds. Why: no permanent exemptions, and a lift must be a
  fresh, reviewable decision (the integrity review reads it). This narrows spec 5.1 and 5.3 ("a
  line that names the file"). Cost if wrong: a deliberate test removal needs a same-day decision
  line.
- Task C: fix round 1/5 dispatched (resumed track-c).
- Track C fix `eea8e1e`: report section verified to exist; the lead's `make check` gives 118 passed
  (`verify-C-fix1.txt`). Scoped re-review dispatched (rereview-c) on
  `review-473e5dc..eea8e1e.diff`.
- rereview-c: all 3 ADDRESSED, with no new Critical or Important.
  Task C: minor (deferred): the make rule matches quoted prose (`-m "run make check first"`).
  Task C: minor (deferred): `make check > out.txt` is denied.
  Task C: minor (deferred, lead-checked): the re-reviewer's claimed `UV=true make check` bypass is
  false. A dry run shows the Makefile's `UV :=` wins over the environment. `KIT=` from the
  environment is used, but the `kit` target forces the real kit at KIT_SHA.
- Task C: complete (commits 71e110f..eea8e1e, 1 fix round, review clean). The merge gate passed;
  merged as `138fc4d` (Makefile appends resolved). `make check` on integrity gives 159 passed.
  The new guard rules are now live in the main checkout.
- Track A dispatched (track-a) at integrity `138fc4d`.
- Lead commit `4674bb9` on integrity: CLAUDE.md (no-fabrication rule, merge gate and both
  checklists, preload, layout, commands) and spec section 10a amendments.
- Track A: DONE, `9c3b10f`. Report exists (copied). The lead's `make check` gives 166 passed
  (`verify-A.txt`). `gh api` confirms the hook repo is MIT. Review dispatched (review-a) on
  `review-138fc4d..9c3b10f.diff`.
- review-a: spec ✅ and quality Approved. ⚠️ tag existence and the import check were resolved by
  `verify-A.txt` (166 passed, including `test_rules_register`).
  Task A: minor (deferred): ADR-0001 needs a "superseded in part by ADR-0003" note.
  Task A: minor (deferred): the `test_fair_play.py` docstring wraps mid-sentence.
- Task A: complete (commits 138fc4d..9c3b10f, review clean). The merge gate passed; merged as
  `efbf440`. `make check` gives 166 passed. `scripts/merge_gate.py integrity main` passes.
- Final whole-branch review dispatched (opus) on `941810e..efbf440`.
- ponytail-review (code-only diff): net -26 possible.
  Ruling: accept the one-line DATASET_EXT, and a twin comment on the TEST_DEF and MARKER regexes
  copied between `guard.py` and `merge_gate.py`. The guard runs `--no-project` and cannot import
  `scripts`.
  Ruling: reject deleting `test_a_made_up_commit_is_caught` and
  `test_render_without_a_register_leaves_it_out`. Why: they cover the short-SHA path and the
  no-register branch, and a test deletion now needs a decision line. Cost if wrong: 6 extra lines.
  Ruling: reject dropping the Google Fonts and the status chips. Why: the artifact page guidance
  asks for deliberate typography and summary before detail. Cost if wrong: about 12 lines.
- Final review (opus): ready to merge with fixes. 0 Critical, 10 Important. Must-fix: renames,
  marker spellings, audited lifts. Rulings, with every finding going into one fix wave
  (`fix-wave.md`):
  - Ruling: Important 1 (self-service lift). Lifts need today's date, the file path, the token
    R37, and the lead or Hari. The gate prints lifts; integrity item 1 audits them. Cost if wrong:
    a deliberate test removal needs a stricter line.
  - Ruling: Important 2 (weakened asserts). The gate gives a non-failing ASSERTS note, which
    integrity item 2 must answer. R37's enforcer text names item 2. Cost if wrong: noise notes.
  - Ruling: Important 3. Markers count anywhere in a test file, including strings, plus
    `unittest.skip*` and `expectedFailure`. This replaces the "code position" rule in spec 5.1.
    Cost if wrong: test files must concatenate marker strings, which they already do.
  - Ruling: Important 4. `--no-renames` in the gate.
  - Ruling: Important 5. Exact `YYYY-MM-DD`, no future dates, `date` comparison. No holdout task
    in the ledger before the freeze; the Phase 4 second-model pass runs on the 19 non-holdout
    tasks until the freeze. The by-task check comes in Phase 1. Cost if wrong: the second-model
    holdout numbers wait until 12-28.
  - Ruling: Important 6. Evidence and grader output go under `runs/<run>/grader/`, and the
    firewall closes `runs/**/grader` to builders.
  - Ruling: Important 7. Exact `google-cloud/claude-opus-5-5` on main, with quotes stripped. A
    model change needs an ADR plus a gate change.
  - Ruling: Important 8. Tags count only in .py comments and docstrings, Makefile and yml
    comments, and SKILL.md files; `tests/fixtures` is skipped.
  - Ruling: Important 9. R34 also accepts kit commits.
  - Ruling: Important 10. R40 moves into the Makefile (`override UV`, one `&&` chain, kit validate
    in a subshell). The guard's make-argument rule and its deny test are removed, under an R37
    lift decision line. Why: it closes `MAKEFLAGS=-i` and `-e`, and ends false blocks on commit
    messages. Cost if wrong: an env-only Makefile trick nobody has found yet.
  - Minor triage, as the final review advised: fix now B1 (dates), B2 (`..`), C10 (markers), C12
    (quoted model), A17 (ADR-0001 note), m3 (twin assert), m5 (writeup-author deterrent) and m6
    (writeup ponytail note), plus `merge=union` on the ledger. The rest can wait: B3, D4-D7, C8,
    C9, C11, C13 (covered by the notes), C14 and C15 (the make rule is removed), m1, m2, m7, m8,
    m11.
- Fix wave dispatched (fix-wave, sonnet, worktree at `efbf440`).
- Fix wave: DONE_WITH_CONCERNS, commits `27fd968..2631ca2` (6). Report copied. The lead's
  `make check` gives 184 passed. The gate passes against integrity, and `ws/eval` still fails R06
  (`verify-fix-wave.txt`). Scoped re-review dispatched (rereview-fix) on
  `review-efbf440..2631ca2.diff`.
- rereview-fix: all of F1 to F16 and step 0 ADDRESSED, no new Critical or Important. F10 was
  probed on a throwaway Makefile: -i, -e, UV=, SHELL=, KIT= and MAKEFLAGS=-i all failed to write
  the marker.
  Parked: `KIT=/dir` can point kit validate at another directory. Ruling: the `kit` target
  insists HEAD equals KIT_SHA, so only a real kit clone at the pin, with uncommitted tampering,
  could fake that one step, and ruff, mypy and pytest still run. Cost if wrong: one forged
  validate step.
  Parked: `runs/grader/x.json` passes the evidence path check without a run folder. Ruling: it is
  cosmetic, and the firewall and checksum still apply. Cost if wrong: an untidy path.
  Parked: a builder can write its own dated R37 lift line. Ruling: accepted by design; the gate
  prints every LIFT, and integrity item 1 rejects a builder's own line. Cost if wrong: a review
  must catch it.
- Fix wave merged (fast-forward to `2631ca2`). `make check` gives 184 passed;
  `merge_gate integrity main` passes.
- Fair-play and integrity sign-off dispatched (fair-play-reviewer) on `main...integrity`.
- fair-play: BLOCK on 2 doc errors, both the lead's.
  (1) Spec 10a.1 described the removed guard make rule and lacked the fix-wave rulings.
  (2) LATEST.md said 24 decision lines when there were 28.
  All 10 fair-play items pass; integrity items 1-3, 5 and 6 pass, and item 4 failed on the two
  docs.
  Fixed in `dbd069c`: spec 10a rewritten (items 1-9), section 11 extended (KIT= route, lift author,
  R03 scope, grader prose), LATEST.md rewritten. The lead caught its own second count error
  ("lines 21 to 35" became "23 to 35") before committing. `make check` gives 184 passed; the gate
  passes. Re-check sent to fair-play.
