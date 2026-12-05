# ADR-0004: A shared task driver with a small runtime seam

- Status: accepted (Hari approved the Phase 2 spec on 2026-12-05)
- Date: 2026-12-04

## Context

`HANDOVER.md` 3.2 leaves the runtime open until a measured Phase 1 spike: Option A wraps the
Claude Code CLI or the Agent SDK, Option B is our own loop. Phase 2 starts before that answer.
Both options need the same task control: deadlines from `limits.agent_timeout_sec`, an early
draft, the self-check gate, verify rounds, a final message, `done` and `cancel`. The current
`serve.py` is the kit's plan-verify sample, which mixes that control with its model loop.

## Decision

1. A task driver (`harness/driver.py`) owns the phases (intake, plan, draft, work, gate, verify,
   fix, finalize), their deadlines, the early-draft check, the gate, verify rounds, the final
   message, process cleanup and `cancel`.
2. The runtime supplies only a conversation: `start(ctx, system, tools)` returns an object
   whose `ask(prompt, until)` returns the model's answer and stops by the `until` deadline.
   No abstract base class until a second implementation exists.
3. One worker conversation is steered through the phases by driver prompts. Each verify round is
   a fresh read-only conversation.
4. Until the runtime ADR lands, the runtime is the plan-verify loop moved into
   `harness/loop.py`. An Option A adapter would replace only that file.
5. Deadlines: shares of the task time at start (plan ends at 10%, draft at 20%, work when 25% is
   left) and a wrap-up reserve of 5% clamped to 240-900 seconds that holds only finalize steps.
   Every exec timeout is clamped to the time left in the current phase.
6. `solve` never raises and never sends `error`. Any failure ends in `done` with the best final
   message so far.
7. In the loop, one pure function decides retries; a `400` is retried only after the context is
   shortened, never unchanged (R33).

## Alternatives considered

- The runtime owns the whole task and the harness supplies only tools: rejected because each
  option would rebuild deadlines, drafts and the gate, and the spike would compare two different
  task controls instead of two runtimes.
- Separate planner, worker and verifier conversations, as in plan-verify: rejected for the
  worker side because a fresh worker re-reads the project and loses its cache; kept for the
  verifier, whose independence matters.
- Building both runtimes now: rejected; the spike decides, and the seam keeps the swap small.

## Consequences

- The Phase 1 spike for Option A must implement `start` and `ask` on the Agent SDK or the CLI,
  with built-in tools off and our tool table as its only tools (ADR-0005).
- Phase shares are constants in `harness/clock.py` until a second policy needs them in
  `cost/policies/`.
- Option A must show that its client does not retry a `400` unchanged.

## Evidence

None: a design decision taken before any Phase 2 run. The shares start from the plan-verify
sample's values and are tuned on the ledger later.
