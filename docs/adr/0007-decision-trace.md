# ADR-0007: Run-time decision trace and number provenance

- Status: accepted (Hari approved the Phase 2 spec on 2026-12-05)
- Date: 2026-12-04

## Context

Integrity spec section 8 (approved by Hari) requires a per-task decision trace sent as protocol
`log` messages, with a content rule (R22: no task text, file contents or prompts) and a
provenance check (R08, R41: the verifier flags any deliverable number with no traced tool
output). The kit records every `log` frame in its protocol transcript as a `harness:` line. The
plan-verify sample logs its plan, its verifier's verdict and the first 200 characters of every
tool call's arguments.

## Decision

1. Events follow spec section 8 with two amendments: paths go in a new `paths` field, never in
   `reason`; tool events carry `exit`.
2. `reason` comes only from code templates. Slots take numbers or names without spaces. The
   emitter rejects a reason over 200 characters, a newline, or a slot with a space; `paths` must
   be paths the harness has seen.
3. Every `log` frame the harness sends is a trace event (`TRACE ` plus compact JSON) or a
   templated status line. No model text, tool arguments or tool output reach `log`. Only
   `harness/trace.py` calls `session.log`.
4. Provenance is matched, not annotated. The tool path records every number in the instruction
   and in each tool result with its call ID. At the gate, numbers in deliverables the model
   typed through `write_file` or `edit_file` are matched at display precision; unmatched ones go
   to the model (recompute with a tool, or remove) and to the verifier. The harness never edits
   a deliverable.
5. Experiment-runner extracts the `TRACE` lines from the kit's transcript into
   `runs/<run_id>/trace.jsonl` with a build-time script. The harness never writes `runs/`.

## Alternatives considered

- Asking the model to tag each number with its source call: rejected; it costs tokens on every
  write and fails silently when the model forgets.
- A shingle check of each reason against every file the task read: rejected; it holds file text
  in memory, while template-only reasons rule the leak out by construction.
- A verbose log mode for dev runs: rejected; a flag that leaks task text could stay on in the
  entry, and the kit's transcript already holds every request for debugging.

## Consequences

- Numbers a script writes are attributed to that script; a constant typed into a script is
  caught only by the verifier reading the script (ceiling, spec section 11).
- Unit conversions done by the model in its head show up as untraced numbers, as intended.

## Evidence

None: a design decision before any Phase 2 run.
