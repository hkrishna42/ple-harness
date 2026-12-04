# Handover: 2026-12-04

- Phase: 2 design (brief `docs/handover/briefs/phase-2-design.md`); the build waits on Hari.
- Branch and HEAD: `ws/harness`; the plan is `df614f0`, and this handover is the commit after it.
- Session goal: design what both runtime options need, write the spec and plan, no code.

## What changed

- `1993fbe`: draft spec `docs/superpowers/specs/2026-12-04-phase-2-core-design.md` (status
  "Draft, awaiting Hari's approval"; rulings to check first at the top), ADR-0004 to ADR-0007
  (all proposed), 26 rulings in `docs/decisions.md`.
- `a429ec3`: planning amendments to the spec, ADR-0004 and ADR-0006; 7 more rulings.
- `df614f0`: plan `docs/superpowers/plans/2026-12-04-phase-2-core.md`, 12 tasks, "blocked on
  spec approval". Its code came from a scratch prototype in that session's temporary scratchpad
  (`.../scratchpad/full`, not kept), where `make check` ended `238 passed`; the lead's reviewer
  re-ran a copy on 2026-12-04 with the same result. No code under `harness/`, `cost/`, `serve.py`.
- Shared notes folder: `harness-phase2-design-notes.md` gives `ws/eval` the Option A checklist
  (spec section 5) and the ADR numbers taken.

## make check

Result: pass on this branch after the last edit (184 passed, `kit validate` ok).

## Ledger rows added

none (no paid runs, no VM start).

## Decisions and ADRs

33 lines dated 2026-12-04 in `docs/decisions.md`, all "Claude (ruling), Hari may change it":
26 from the brainstorm (one spec; driver with a `start`/`ask` seam; one worker conversation
plus a fresh verifier; plan-verify loop as the interim runtime; time shares and reserve; exec
clamp; never `error`; final message; tool table; task MCP modes; `/tmp/ple-harness`; helper
script; index; ledger JSON; gate and waivers; draft re-prompt; trace amendments; log content;
provenance by matching; trace extraction; register edits by the lead; out of scope; ADR
numbers) and 7 from planning (process marker, untraced numbers to the verifier, finalize
listing, no gate without python3, seam signature, dev pins, prototype origin).
ADRs: `docs/adr/0004-task-driver.md`, `0005-tool-surface.md`,
`0006-container-helper-and-ledger.md`, `0007-decision-trace.md`.

## Reviews

none (no merge). The plan's Task 12 holds ponytail-review, both fair-play checklists and the
merge gate.

## Blockers (who must act)

- Hari: review the spec, starting with "Rulings to check first", and approve or change them.
- Hari: dataset access (403) still blocks the R11 tuning-task run that gates the merge.

## Next step

After Hari approves the spec, run the plan's Tasks 1 to 11 subagent-driven in this worktree.

## Deviations from the brief

- The brainstorm ran without Hari: Claude asked and ruled, as the starting session instructed.
- "Done when Hari has approved the spec" is not met: the spec is a committed draft.
- The plan's code ran green only as a whole, in the prototype; its single steps were not each run.
