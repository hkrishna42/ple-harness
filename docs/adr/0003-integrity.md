# ADR-0003: Integrity checks and the rules register

- Status: accepted
- Date: 2026-12-03

## Context

Hari asked for solid checks against fabrication and for every competition rule to be followed.
The rules review found that Kaggle's submission requirements list a root `harness.py`.

## Decision

1. Add a root `harness.py` that only runs `serve.py`; `import harness` stays on the package.
   This supersedes ADR-0001's "no root `harness.py`".
2. Add `docs/rules.md`, with tags checked in both directions by a test.
3. Build-time scripts live in `scripts/`. They are never installed in the entry or read at run
   time.
4. `make merge-gate` runs before every merge into `main`.
5. The guard protects tests and the tests marker.
6. Every agent preloads verification-before-completion. The fair-play reviewer also runs
   `ple-integrity-review`.

## Alternatives considered

- Written guidance alone: rejected because it relies on the agents being honest.
- Outside plugins as is: rejected because none covers the ledger and commit references, and some
  licences are unclear.
- Renaming the `harness/` package: rejected because a root script that is never imported needs no
  rename.

## Consequences

- Deleting a test needs a decision line first.
- The decision log and ledger are append-only at merge.
- Text-matching ceilings are listed in spec section 11.

## Evidence

None. These are build-time decisions with no evaluation run.
