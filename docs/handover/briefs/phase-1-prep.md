# Brief: Phase 1 preparation (`ws/eval`)

Start this session in `.worktrees/eval` (branch `ws/eval`). First follow the session protocol
in `CLAUDE.md`: read `docs/handover/LATEST.md`, `docs/handover/eval.md` and `docs/decisions.md`,
then run `git log --oneline -20` and `make check`.

Context: the dataset still returns 403 for files until Hari accepts its terms, so this session
does the Phase 1 work that needs neither the dataset nor any spend. Sources: `HANDOVER.md`
sections 3.2, 5.2, 7 and 10, and decision lines 40, 52 and 53.

1. **Task sets** (`HANDOVER.md` 5.2): holdout 10, tuning 19, and an Opus subset of 8 tuning
   tasks, with the stated domain mixes; prefer check-graded tasks for the Opus subset.
   - Build them from the kit's public `eval/dev_set.yaml` (the kit is at the `Makefile`'s `KIT`
     path, pinned at `KIT_SHA`).
   - Use only its public fields: id, title, domain, grading and time limit. Never open
     grader, reference or task files.
   - Write the sets to `docs/eval/` as a machine-readable file with a short note giving the
     selection rule, and log the rule in `docs/decisions.md`.
   - Work through the `experiment-runner` agent.
2. **Holdout check** (R12 in `docs/rules.md`): `scripts/ledger.py` refuses a ledger row that
   names a holdout task before the 2026-12-28 freeze, reading the holdout list from the new
   `docs/eval/` file. Write the failing test first, and update R12's "Enforced by" text if it
   changes.
3. **Runtime desk check** (`HANDOVER.md` 3.2, open question 2). For Option A, wrapping the
   Claude Code CLI or the Agent SDK, cover:
   - its licence terms for use inside a competition entry;
   - whether it fits the serve container limits in the kit docs;
   - how the kit's `agy-gemini`, `hermes-opus` and `pi-opus` samples bridge file and shell
     tools to the task container over MCP.

   Cite every claim's source: a kit file and line, or a URL. Write it as a draft ADR with
   status Proposed in `docs/adr/`. Do not decide: the decision waits on the measured spike.

Rules:
- No paid runs and no VM start. If the dataset opens, stop and report to the lead, with a cost
  estimate, before anything paid.
- Keep `docs/eval/`, `scripts/`, `tests/` and `docs/adr/` changes in commits separate from the
  dev-only `model_api` commit: the lead brings them to `main` by cherry-pick.
- Do not push.

Done when: the three items are committed on `ws/eval`, `make check` passes after the last edit,
and `docs/handover/eval.md` is updated with skill `ple-handover`.
