# Rules register

Every rule this entry must follow, with what enforces it. Sources: Kaggle Rules and Overview
(read 2026-12-03), the kit at `8320f0402fdca9f42476607f72bcfd5271cd50c9`, `HANDOVER.md` and the
integrity spec. Only the lead edits this file; IDs never change. Each `auto` rule's enforcer
carries its ID as a tag, and `tests/unit/test_rules_register.py` checks both directions.

Status: `auto` (a test, hook, make target or CI step), `kit` (`kit check` or `kit artifacts`),
`review` (a review checklist), `hari` (only Hari), `gap (Phase N)` (not enforced yet).

- **R01** No task IDs, titles, folder names or file hashes in `harness/`, `cost/`, `skills/` or `tools/`. Source: kit `docs/rules.md:57-61`; brief 1.1. Enforced by: `tests/unit/test_fair_play.py`. Status: auto
- **R02** No branching on a specific task; skills and policies are chosen by generic signals only. Source: kit `docs/rules.md:57-61`; brief 1.1. Enforced by: fair-play review item 2. Status: review
- **R03** Run-time code never reads graders, reference files, `artifacts/` or `runs/`. Source: kit `docs/rules.md:57-61`, `docs/artifacts.md:98-99`. Enforced by: path-literal scan in `tests/unit/test_evidence.py`; fair-play review item 3. Status: auto
- **R04** Grader firewall: only experiment-runner and failure-analyst open grader files, reference files or grader output. Source: brief 1.2. Enforced by: guard pre hook (graders, task cards, the kit's runs/, and runs/**/verifier and runs/**/grader). Status: auto
- **R05** The entry calls only the declared model: no provider-hosted tools and no other host. Source: kit `docs/rules.md:67-69`, `docs/models.md:177-182`; Kaggle Overview (Stage 2 proxy). Enforced by: the kit's egress proxy; fair-play review item 4. Status: kit
- **R06** `model_api` is `google-cloud/claude-opus-5-5` on `main`; `anthropic/` only on `ws/eval` for dev runs. Source: Kaggle Overview (Minimum Requirements); brief 2.5. Enforced by: `make merge-gate`. Status: auto
- **R07** No secrets in the repository; keys live in env files outside it. Source: kit `kit/README.md:40`; brief 1.3. Enforced by: guard key rule; `kit check` key scan. Status: auto
- **R08** Deterministic code owns every load-bearing number, with units checked. Source: brief 1.4. Enforced by: fair-play review item 6 now; the trace provenance check (R41). Status: gap (Phase 2)
- **R09** Never end without a gradable deliverable; always send `done`; handle `cancel`. Source: brief 1.5; Kaggle Overview (ungraded tasks score 0). Enforced by: protocol tests. Status: gap (Phase 2)
- **R10** Deliverables and the final message are normal professional prose. Source: brief 1.6. Enforced by: fair-play review item 7. Status: review
- **R11** Only a measured gain gets merged, with ledger rows behind it. Source: brief 1.7. Enforced by: fair-play review item 9. Status: review
- **R12** Holdout results stay unseen until the 2026-12-28 code freeze. Source: brief 1.8. Enforced by: ledger check in scripts/ledger.py (no row names a task from the holdout list in docs/eval/task_sets.yaml, or the holdout task set, before the freeze). Status: auto
- **R13** Cost never buys a score loss. Source: brief 1.9. Enforced by: integrity review item 5. Status: review
- **R14** Code is Apache-2.0 with compatible dependencies; adapted MIT text is credited; no copyrighted code-table text. Source: Kaggle Rules B5 and C6; brief 1.10. Enforced by: fair-play review item 8. Status: review
- **R15** Documentation and the writeup are licensed CC BY 4.0. Source: Kaggle Rules B5a. Enforced by: `tests/unit/test_rules_register.py`. Status: auto
- **R16** Announce the estimated cost before every paid run; no spend above a budget line without Hari. Source: brief 1.11 and 6. Enforced by: ple-experiment-ledger skill. Status: review
- **R17** A commit is a submission candidate only when `kit check` ends with `ready to submit`. Source: Kaggle Overview (Minimum Requirements); brief 1.12. Enforced by: `make kit-check`; fair-play review item 10. Status: kit
- **R18** The repository root holds `submission.yaml`, `serve.py`, `harness.py` and an Apache-2.0 or MIT `LICENSE`. Source: Kaggle Overview (Submission Requirements). Enforced by: `tests/unit/test_rules_register.py`. Status: auto
- **R19** `artifacts/` comes only from `eval/run.py` at the submitted commit and is never edited by hand. Source: kit `docs/rules.md:62-66`, `docs/artifacts.md:35-40`; Kaggle Overview (reproducibility re-runs). Enforced by: guard artifacts rule; `kit artifacts`. Status: auto
- **R20** `artifacts/` stays within 512 MiB and 10,000 files, with no Git LFS and no symlinks. Source: kit `docs/artifacts.md:101-146`; Kaggle Overview. Enforced by: `kit artifacts`. Status: kit
- **R21** Competition Data is for competition use only: no dataset files or task text in this public repository outside `artifacts/`. Source: Kaggle Rules B4. Enforced by: dataset-file check in `tests/unit/test_evidence.py`. Status: auto
- **R22** Hidden test-task prompts and files are never logged, stored or published. Source: kit `docs/rules.md:71`. Enforced by: the trace content rule (spec section 8). Status: gap (Phase 2)
- **R23** No hand-labelling or human prediction of dev or test data; skills hold generic know-how only. Source: Kaggle Rules C4b. Enforced by: integrity review item 6. Status: review
- **R24** No private sharing of code or data outside the team. Source: Kaggle Rules C5d and C6a. Enforced by: Hari. Status: hari
- **R25** One Kaggle account and one submission. Source: Kaggle Rules A, B2 and C5a. Enforced by: Hari. Status: hari
- **R26** The writeup has at most 2,000 words, a cover image, three figures, the repository URL, the 40-character SHA at the top, and the judge and models used. Source: Kaggle Overview (Submission Requirements). Enforced by: a writeup check. Status: gap (Phase 5)
- **R27** Every number in the writeup cites a ledger run ID. Source: brief 1.7. Enforced by: writeup-number check in `tests/unit/test_evidence.py`. Status: auto
- **R28** Winners can reproduce the entry: environment, build and run instructions. Source: Kaggle Rules B5c and B7a. Enforced by: a README section. Status: gap (Phase 5)
- **R29** Use only model providers that do not train on inputs. Source: brief 6. Enforced by: Hari. Status: hari
- **R30** Runs use an x86 VM from vast.ai's own image, never a marketplace template, and stop between runs. Source: brief 6; Phase 0b finding. Enforced by: ple-experiment-ledger skill. Status: review
- **R31** The build puts everything under `/opt/harness`, at most 2 GiB packed, installed within 30 minutes. Source: kit `kit/README.md:106`, `kit/build.py:64-66`. Enforced by: `kit check` build stage. Status: kit
- **R32** The server binds `0.0.0.0:$PORT` within 120 seconds, without keepalive pings. Source: kit `kit/README.md`; Kaggle Overview. Enforced by: `kit check` smoke stage. Status: kit
- **R33** An HTTP 400 is never retried unchanged. Source: brief 2.5; Kaggle Overview. Enforced by: harness tests. Status: gap (Phase 2)
- **R34** Commit references in handovers, ADRs and the decision log exist. Source: integrity spec 4.1. Enforced by: `tests/unit/test_evidence.py`. Status: auto
- **R35** Decision-log lines follow the format, and the ADRs they cite exist. Source: integrity spec 4.2. Enforced by: `tests/unit/test_decisions.py`. Status: auto
- **R36** Ledger rows match the schema, cite a real commit and dev task, and carry an evidence checksum. Source: integrity spec 4.3 and 4.4. Enforced by: `tests/unit/test_evidence.py`; `make verify-ledger`. Status: auto
- **R37** Tests are never deleted, skipped or weakened to pass. Source: integrity spec 5.1 and 5.3. Enforced by: guard test-protection rule; make merge-gate; integrity review item 2 (weakened assertions). Status: auto
- **R38** Synthetic fixtures live in `tests/fixtures/synthetic/`, are labelled, and never feed the ledger. Source: integrity spec 4.7. Enforced by: `tests/unit/test_evidence.py`; `scripts/ledger.py`. Status: auto
- **R39** No claim of passes, fixed or measured without the command and its output, or a ledger run ID. Source: integrity spec 6. Enforced by: integrity review item 4; verification-before-completion preload. Status: review
- **R40** Only `make check` writes the tests marker. Source: integrity spec 5.2. Enforced by: guard state rule; the Makefile check recipe (override UV, one && chain). Status: auto
- **R41** The harness traces its decisions, and the verifier flags any deliverable number with no traced tool output. Source: integrity spec 8. Enforced by: Phase 2 trace and verifier. Status: gap (Phase 2)
