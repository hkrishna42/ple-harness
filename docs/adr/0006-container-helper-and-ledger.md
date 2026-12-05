# ADR-0006: Container helper, constraint ledger and self-check gate

- Status: accepted (Hari approved the Phase 2 spec on 2026-12-05)
- Date: 2026-12-04

## Context

`HANDOVER.md` 3.1 asks for a deterministic intake with a project index, a constraint ledger
with each hard limit and its source, and an executable self-check gate. The serve container
has 2 CPUs and 4 GB; the task files sit in the task container and come out at most 10 MB per
read. The kit's exporter copies every changed file under a task's deliverable paths, which can
be the whole working directory. Which Python, if any, the task containers carry is unknown.

## Decision

1. Harness state in the task container lives in `/tmp/ple-harness/` (fallback
   `$HOME/.ple-harness/`), never under the working directory.
2. One standard-library script, `harness/container/helper.py`, written in Python 3.8 syntax, is
   written into the task container at intake and run with `exec`. Its subcommands: `intake`
   (inventory and index), `gate` (the self-check gate) and `procs` (stopping the processes
   whose environment carries the harness's per-task marker). Without `python3` a bash fallback
   lists the files, and the gate and provenance stay off.
3. The constraint ledger is one JSON file, `ledger.json`, with `deliverables` and
   `constraints`. Each constraint has an ID, a kind (`hard`, `soft` or `objective`), its text,
   its source file and page, a check command whose exit code 0 means pass, and an optional
   waiver.
4. The gate passes when every declared deliverable exists, is non-empty and parses as its
   format, and every hard constraint's check exits 0. A waiver counts only after the work phase
   ends.
5. Early draft: the worker writes a first version of every deliverable by 20% of the time. A
   deliverable still missing then gets one named re-prompt. The driver writes no binary stubs;
   at finalize a missing `.md` or `.txt` deliverable receives the worker's last summary, and the
   final message names anything still missing.

## Alternatives considered

- Scripts the model writes ad hoc: rejected; intake and the gate must be the same every task.
- Running intake in the serve container through `read_file`: rejected; it pulls every file over
  the protocol and competes for 4 GB.
- A Markdown ledger: rejected; a table is ambiguous to parse and to check.
- Format-valid stubs for every format (docx, xlsx, pdf): rejected for now; an empty stub and a
  missing file both score about 0, and the model's draft carries the content. Revisit if a run
  ends with a missing binary deliverable.

## Consequences

- `helper.py` must pass `mypy --strict` and parse as Python 3.8 (a unit test checks both).
- The ledger's check commands are model-written; the verifier reviews whether they compute from
  the deliverables rather than restate numbers.

## Evidence

None: a design decision before any Phase 2 run.
