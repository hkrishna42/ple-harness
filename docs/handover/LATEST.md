# Handover: 2026-12-03

- Phase: 0b is done on `ws/eval`, apart from dataset access; see its own handover,
  `docs/handover/eval.md`. That branch is not merged, because it carries the dev-only `model_api`.
  The integrity work, approved by Hari today, is built on branch `integrity`.
- Branch and HEAD: `integrity` at this commit, which awaits Hari's go-ahead to fast-forward `main`
  and push.
- Session goal:
  - record the budgets;
  - start Phase 0b;
  - build Hari's integrity request: decisions recorded and shown as HTML, solid checks against
    fabricated results, every Kaggle rule followed, and skills found or written.

## What changed

- `3f572ad`: budgets logged (Anthropic $200 cap; vast.ai $112.60, credit only).
- `38a8fe3`: spec `docs/superpowers/specs/2026-12-03-integrity-design.md`. Section 10a records
  the rulings made during the build.
- `71e110f`: plan `docs/superpowers/plans/2026-12-03-integrity.md`.
- Four tracks built in parallel worktrees and merged into `integrity`:
  - B (`38aa4be`): evidence checks, `scripts/ledger.py`, `make verify-ledger`.
  - D (`b8cb970`): verification-before-completion preloaded in every agent, an anti-gaming line,
    the `ple-integrity-review` skill, `scripts/decisions_html.py`.
  - C (`138fc4d`): guard rules for test protection and the tests marker, `make merge-gate`.
  - A (`efbf440`): `docs/rules.md` (41 rules) with a two-way tag test, root `harness.py`, CC BY
    4.0 in `NOTICE`, ADR-0003.
- `4674bb9`: `CLAUDE.md` gains a no-fabrication rule, the merge gate in the workflow, and an
  updated layout.
- `2631ca2`: the final-review fix wave. Renames and all skip-marker spellings are caught, lifts
  are audited, grader output moves to a `grader` folder inside each run, R40 moves into the
  Makefile, and the model check is exact.
- This commit: spec 10a and section 11 brought up to date; this handover.

## make check

Result: pass at this commit, 184 passed; ruff, format and mypy clean; `kit validate` ok. The
merge gate passes `integrity` against `main`.

## Ledger rows added

none.

## Decisions and ADRs

- `docs/decisions.md` holds 35 decision lines; today's are lines 23 to 35 (13 lines). They cover the budgets, Hari's
  integrity request and design approval, the root `harness.py`, CC BY 4.0, report paths for
  worktree agents, and six fix-wave rulings:
  - R37 lifts;
  - grader output location;
  - holdout tasks until the freeze;
  - ledger rows by cherry-pick;
  - the exact model;
  - the guard make rule moved to the Makefile.
- ADR-0003 (integrity). ADR-0001 is marked superseded in part.

## Reviews

- Task reviews per track: B, D and A approved. C needed one fix round, then was approved.
- Final whole-branch review: 0 Critical, 10 Important. All were fixed in one wave, and the scoped
  re-review found every item addressed.
- ponytail-review: net -26 lines possible. Two shrinks were taken (the one-line extension set, and
  a comment on the twin patterns). Four were declined with reasons in the plan ledger.
- Fair-play and integrity review: BLOCK on two doc errors, both fixed in this commit.
  - Spec 10a described a removed guard rule.
  - This handover's earlier draft said the log held 24 lines; it held 28 at that commit.
  
  The sign-off is re-checked on this commit before the merge.

## Blockers (who must act)

- Hari: approve fast-forwarding `main` to `integrity` and pushing it.
- Hari: request access to the gated dataset (still 403 for the saved token).
- Hari: Vast.ai account keys 1038840, 1039077 and 1040053 match no laptop key; check them. Also
  decide whether to keep the VM-only key `~/.ssh/ple-vast-vm_ed25519`.
- Hari: accept or reject the Phase 0b gate.

## Next step

After the merge, restart agent sessions so the new preloads load. Then sync each `ws/*` branch
with `main` and bring `ws/eval`'s handover and decision lines to `main` by cherry-pick, leaving
its `model_api` commit behind. Then Phase 1 on the VM once the dataset opens.

## Deviations from the brief

- Root `harness.py` added; ADR-0003 supersedes ADR-0001 on this point.
- Holdout ruling: the Phase 4 second-model pass runs on the 19 non-holdout tasks until the
  2026-12-28 freeze.
- The schedule has slipped. Phase 0b finished on 2026-12-03, not 2026-11-18, and the later
  phases still need new dates.
