# Handover: 2026-12-04

- Phase: 1 preparation done (no runs yet); Phase 2 design drafted, its build waits on Hari.
- Branch and HEAD: `main` at the commit that adds this file, pushed after the merge below.
- Session goal: merge both workstreams' first results into `main` while Hari is away.

## What changed

- vast.ai account keys 1038840, 1039077, 1040053 (kvdlra's) and 418828 deleted; 1005738 kept
  (`53ef779`). The VM may still hold the three kvdlra keys: see `docs/eval/vm.md`.
- Started two sessions from the briefs: Phase 1 preparation on `ws/eval`, Phase 2 design on
  `ws/harness`. Both finished; their handovers are `docs/handover/eval.md` and `harness.md`.
- Merged on `merge/phase1-2`, then fast-forwarded `main`:
  - `33a7f22` merges `ws/harness`: draft spec, plan blocked on approval, ADR-0004 to 0007.
  - `6a408f2` to `87a62f2` cherry-pick `ws/eval` without its dev-only `model_api` commit: task
    sets in `docs/eval/task_sets.yaml`, R12 by task in `scripts/ledger.py`, the desk check ADR.
  - `f2ab088` renumbers the desk check ADR-0008 (both branches had taken ADR-0004).
  - `606372f` fixes the integrity review's findings and adds `docs/eval/vm.md`.

## make check

Result: pass on `merge/phase1-2` at `606372f` (192 passed, `kit validate` ok).

## Ledger rows added

none.

## Decisions and ADRs

`docs/decisions.md` holds 98 decision lines. New on `main`: 54 (key deletion), 55 to 87 (Phase
2's 33 rulings), 88 to 95 (Phase 1's 8), 96 to 98 (the lead: ADR-0008's number, R12's text
adopted with the unledgered cost dropped, the VM page). ADRs, all proposed: 0004 task driver,
0005 tool surface, 0006 container helper and ledger, 0007 decision trace, 0008 desk check.

## Reviews

- Merge gate: `make merge-gate BRANCH=merge/phase1-2` passed at `f2ab088` and `606372f`.
- `ponytail:ponytail-review` of `scripts/` and `tests/`: two nits, about 6 lines (`holdout_ids`'s
  test-only `path` parameter; `render` rebuilds the task dict). Not fixed; no blocker.
- fair-play-reviewer at `f2ab088`: SIGN-OFF; integrity BLOCK (ADR refs, an unledgered cost).
  Fixed in `606372f`; re-check: SIGN-OFF, INTEGRITY OK. The R12 tests fail without the change.

## Blockers (who must act)

- Hari: approve or change the Phase 2 spec (`docs/superpowers/specs/2026-12-04-phase-2-core-design.md`,
  "Rulings to check first"). No code under `harness/` until then.
- Hari: ADR-0008's L2 and L3 (ask the hosts about the Claude Code CLI under their key) and L4
  (plan usage for batch runs). L1 is answered: the lead read the Rules tab on 2026-12-04.
- Hari: dataset files still return 403 for `hkrishna42`; accept the terms on Hugging Face.

## Next step

After Hari approves the spec, a session in `.worktrees/harness` runs the plan's Tasks 1 to 11
subagent-driven. When the dataset opens, `experiment-runner` runs the Phase 1 baseline.

## Deviations from the brief

- The Phase 2 brainstorm ran without Hari: 33 rulings Hari may change.
- Phase 1's desk check is ADR-0008, not ADR-0001 as `HANDOVER.md` 3.2 says.
