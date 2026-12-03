# Handover: 2026-12-03

- Phase: 0b accepted. Phase 1 preparation and Phase 2 design started; runs wait on the dataset.
- Branch and HEAD: `main` at the commit that adds this file; `d228253` pushed, CI passed.
- Session goal: merge the integrity work, accept Phase 0b, check open items against kvdlra.

## What changed

- `main` fast-forwarded to the integrity work (`c755d31`; integrity spec and plan ledger).
- `7e146ce`: `ws/eval`'s handover and five decision lines on `main`, its dev-only `model_api`
  commit described rather than cited by hash.
- Workstream branches synced with `main`; `ws/eval` is `main` plus its dev-only `model_api`
  commit, which `make merge-gate BRANCH=ws/eval` refuses (R06), as intended.
- Archived the Phase 0a and 0b sessions. Removed the five merged, clean agent worktrees under
  `.claude/worktrees/` and their branches (reports kept in the workspace).

## make check

Result: pass on `main` (184 passed, `kit validate` ok).

## Ledger rows added

none.

## Decisions and ADRs

`docs/decisions.md` holds 53 decision lines; today's are decision lines 23 to 53. This session
added 42 to 53: `ws/eval`'s five, the go-ahead to merge, Phase 0b accepted, how `ws/eval`'s
records reach `main`, the VM key kept, the session restart and cleanup, the new phase dates
and the two new sessions. No ADR.

## Reviews

The merge gate passed the integrity branch again before the fast-forward. Its ponytail-review and
fair-play sign-off are in the previous handover and the integrity plan ledger.

## Blockers (who must act)

- Hari: dataset files still return 403 for HF user `hkrishna42` (token "orchapod", write role).
  kvdlra holds no Hugging Face token: it used ungated mirrors. Accept the terms on the dataset
  page while signed in as `hkrishna42`; a read token is then enough.
- Hari: vast.ai account keys 1038840, 1039077 and 1040053 are kvdlra's (`kvdlra-8b`,
  `kvdlra-8b2`, `kvdlra-reuse`, added 2026-07-01). No private half is on this laptop, and every
  new instance gets them, the PLE VM included. Delete them and the malformed 418828? Keep 1005738
  (the laptop key kvdlra uses).
- Lead: this session still has the old agent definitions. Start the next lead session fresh.

## Next step

Two fresh sessions run now (decision line 53): Phase 1 preparation on `ws/eval` (task sets from
the kit's public `eval/dev_set.yaml`, the holdout check, the runtime desk check; no paid runs)
and Phase 2 design on `ws/harness` (Hari approves the spec before any build). The lead merges
their work through `make merge-gate`; `ws/eval`'s commits come over by cherry-pick.

## Deviations from the brief

- Phase 0b finished on 2026-12-03, not by 2026-11-18. New phase dates are in decision line 52;
  the freeze (12-28) and submission (01-03) hold.
- The VM uses its own key scoped to instance 63887340, not the laptop key.
