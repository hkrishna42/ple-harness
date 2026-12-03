# Brief: Phase 2 design (`ws/harness`)

Start this session in `.worktrees/harness` (branch `ws/harness`). First follow the session
protocol in `CLAUDE.md`: read `docs/handover/LATEST.md` and `docs/decisions.md`, then run
`git log --oneline -20` and `make check`.

Context: the runtime choice in `HANDOVER.md` 3.2 (Option A or B) waits on a measured Phase 1
spike. So design only what both options need. Sources: `HANDOVER.md` sections 2.3, 3.1, 3.4
(lossless policies) and 7 (Phase 2), and decision lines 52 and 53.

In scope:
- **Serve protocol handling**: `done` with a clear final message; `cancel`; deadlines from
  `limits.agent_timeout_sec` with a wrap-up reserve; an early draft at the required path.
- **MCP client**: the harness has none. In Phase 0b, `make kit-check`'s `mcp` stage saw 0
  `http` requests and no deliverable.
- **Container side**: intake and project index; the constraint ledger's file format; the
  self-check gate.
- **Run-time decision trace**: section 8 of `docs/superpowers/specs/2026-12-03-integrity-design.md`.
  Close the Phase 2 gaps R08, R09, R22, R33 and R41 in `docs/rules.md` where the design can.

Process:
1. `superpowers:brainstorming` on the architectural path with Hari: one question at a time,
   recommendation first.
2. A spec in `docs/superpowers/specs/`.
3. `superpowers:writing-plans`.

No code under `harness/` until Hari approves the spec. No paid runs.

Rules:
- Fair play: no task IDs, titles, folder names or file hashes under `harness/`, `cost/`,
  `skills/` or `tools/`.
- The harness never reads graders, references, `artifacts/` or `runs/`.
- Log every decision in `docs/decisions.md`; every architectural choice gets an ADR.
- Do not push.

Done when: Hari has approved the spec, the plan is committed on `ws/harness`, `make check`
passes after the last edit, and `docs/handover/harness.md` is written with skill `ple-handover`.
