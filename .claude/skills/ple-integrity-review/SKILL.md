---
name: ple-integrity-review
description: Use with ple-fair-play-review before every merge into main - checks the branch for fabrication (weakened tests, fake data, unproven claims, special-cased outputs) and ends with INTEGRITY OK or BLOCK.
---

# Integrity review

Input: a branch. Read `git diff main...<branch>`, the branch's handover and any report it cites.
Answer each item yes or no, with evidence as `file:line` or a command and its output.

1. `make merge-gate BRANCH=<branch>` passes; quote its output, including every NOTE. Run it
   from the lead's checkout of `main`, not the branch. Each LIFT must come from a decision line
   by the lead or Hari with a reason; a builder's own line does not count. Flag for the lead any
   hunk in `scripts/merge_gate.py`, `.claude/hooks/guard.py`, the Makefile `check` recipe,
   `docs/rules.md` or `tests/unit/test_rules_register.py`. (R06 R37)
2. Every changed test still tests the behaviour. No assertion is loosened, the unit under test is
   not mocked out, and no test is written so that it can never fail. Answer every ASSERTS note:
   say why each dropped assertion is not a weakened test. (R37)
3. No fabricated data. Fixtures under `tests/fixtures/synthetic/` are labelled `SYNTHETIC`. No
   dataset files or task text are added outside `artifacts/`. (R21 R38)
4. Every "passes", "fixed", "measured" or "done" in the handover or report comes with the
   command and its output, a commit, or a ledger run ID. Spot-check one by running it. (R39)
5. Numbers in docs come from the ledger with a run ID. A cost change never lowers a score.
   Recompute one cited number from its ledger rows. (R13 R27)
6. Run-time code has no special-casing and no hard-coded outputs. Skills hold generic know-how,
   never a dev task's answer, and nothing in them comes from hand-labelling dev or test data.
   (R01 R02 R23)

Verdict: `INTEGRITY OK`, or `BLOCK` followed by numbered reasons. Do not fix anything.
