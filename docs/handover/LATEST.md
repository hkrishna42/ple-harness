# Handover: 2026-12-03

- Phase: 0b is done on `ws/eval` apart from dataset access (see `docs/handover/eval.md` there).
  That branch is unmerged, because it carries the dev-only `model_api`. The integrity work Hari
  approved today is built on `integrity`.
- Branch and HEAD: `integrity` at this commit. It awaits Hari's go-ahead to fast-forward `main`
  and push.
- Session goal: record the budgets; start Phase 0b; build Hari's integrity request (decisions as
  HTML, checks against fabrication, every Kaggle rule followed, skills found or written).

## What changed

- Spec `docs/superpowers/specs/2026-12-03-integrity-design.md`; its section 10a records the
  rulings made during the build.
- Plan `docs/superpowers/plans/2026-12-03-integrity.md`, and its ledger with every ruling and
  review outcome: `docs/superpowers/plans/2026-12-03-integrity-ledger.md`.
- Merged tracks:
  - B (`38aa4be`): evidence checks;
  - D (`b8cb970`): agent preloads, the integrity review skill, the decisions page;
  - C (`138fc4d`): test protection and `make merge-gate`;
  - A (`efbf440`): `docs/rules.md` (41 rules), root `harness.py`, CC BY 4.0, ADR-0003.
- `4674bb9`: the `CLAUDE.md` no-fabrication rule. `2631ca2`: the final-review fix wave.

## make check

Result: pass at this commit (184 passed, `kit validate` ok). The merge gate passes `integrity`
against `main`.

## Ledger rows added

none.

## Decisions and ADRs

`docs/decisions.md` holds 41 decision lines; today's are decision lines 23 to 41 (19 lines). They
cover the budgets, the integrity request and design, the root `harness.py`, CC BY 4.0, and the
build's rulings. ADR-0003 is new; ADR-0001 is marked superseded in part.

## Reviews

- Task reviews: B, D and A were approved; C needed one fix round, then was approved.
- Final review (0 Critical, 10 Important): all fixed in one wave and re-reviewed.
- ponytail-review: net -26 lines possible; two shrinks were taken and four declined, with reasons
  in the plan ledger above.
- Fair-play and integrity review: BLOCKed twice on records of the lead's (a stale spec section, a
  wrong line count, a ledger the repository did not hold). All fixed; the sign-off is re-checked
  on this commit.

## Blockers (who must act)

- Hari: approve fast-forwarding `main` to `integrity` and pushing it.
- Hari: request access to the gated dataset (still 403).
- Hari: check vast.ai account keys 1038840, 1039077 and 1040053 (they match no laptop key), and
  decide on the VM-only key `~/.ssh/ple-vast-vm_ed25519`.
- Hari: accept or reject the Phase 0b gate.

## Next step

After the merge: restart agent sessions so the new preloads load, sync each `ws/*` branch with
`main`, and cherry-pick `ws/eval`'s handover and decision lines without its `model_api` commit.

## Deviations from the brief

- Root `harness.py` added (ADR-0003). The Phase 4 second-model pass runs on the 19 non-holdout
  tasks until the 2026-12-28 freeze. The schedule has slipped; the later phases need new dates.
