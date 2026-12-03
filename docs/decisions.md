# Decision log

One line per decision, newest last: date, who decided, the decision, why, and where it lives.
Every session adds its decisions the same day. Architectural ones also get an ADR in
`docs/adr/`. Lines only; no numbering, so branches merge cleanly (`merge=union` in
`.gitattributes`).

- 2026-11-16 · Hari · Seed the entry's root files from the kit's `plan-verify` sample. Why: the smallest entry the kit already validates. Ref: ADR-0001.
- 2026-11-16 · Hari · No root `harness.py`. Why: beside `harness/` it makes `import harness` ambiguous; `kit validate` does not need it. Ref: ADR-0001.
- 2026-11-16 · Hari · Git identity is the Gmail address, set in the repo's local config. Ref: bootstrap commit `9e5f3ea`.
- 2026-11-16 · Hari · Approve the Phase 0a design and run it subagent-driven. Ref: `docs/superpowers/specs/2026-11-16-phase-0a-design.md`.
- 2026-11-16 · Claude (ruling) · The grader firewall targets `tests/`, `task_cards` and the kit's `runs/`, including searches from above them. Why: the dataset has no `solution/` folders. Ref: ADR-0001.
- 2026-11-16 · Claude (ruling) · The lead has no agent file; the lead is the main session. Ref: ADR-0001.
- 2026-11-16 · Claude (ruling) · The secrets rule follows the kit's `KEY_RE` shape. Ref: ADR-0001.
- 2026-11-16 · Claude (ruling) · The Stop gate fingerprints the working tree, and a repeat stop needs only a fresh handover. Why: catch edits to already-dirty files; never trap a finished session. Ref: ADR-0001, spec 4.4.
- 2026-11-16 · Claude (ruling) · Park the remaining guard gaps (cache-root glob, Grep/Glob without a path, Monitor and terminal tools, no pruning of session records) for a Phase 2 guard pass. Ref: `docs/handover/LATEST.md`.
- 2026-11-16 · Hari · Accept Phase 0a and fast-forward `main`. Ref: `b2d6ef5`.
- 2026-11-16 · Hari · The GitHub repository is public from the start, so the `ple-submission` app is not needed. Ref: <https://github.com/hkrishna42/ple-harness>.
- 2026-11-16 · Hari · No Claude attribution on commits or pull requests. Ref: `67096f2`.
- 2026-11-16 · Hari · Dev runs use an existing Anthropic key, kept in `~/.config/ple-harness/dev.env` (owner-only, outside the repo). Ref: brief section 2.5.
- 2026-11-16 · Hari · Run VM on vast.ai through the existing `vastai` login (VM template, as the brief's budget table says). Ref: `HANDOVER.md` section 6.
- 2026-11-16 · Hari · The Stop gate needs `make check` after the last edit, not just after the session start. Ref: ADR-0002.
- 2026-11-16 · Hari · Each workstream session opens in its own worktree folder. Ref: ADR-0002, `CLAUDE.md`.
- 2026-11-16 · Hari · One handover file per workstream; the lead keeps `LATEST.md`. Ref: ADR-0002.
- 2026-11-16 · Hari · Skills such as ponytail must be actively used: builder agents preload ponytail and test-driven development, enforced by a config test; ponytail-review on every merge. Ref: ADR-0002.
- 2026-11-16 · Hari · Keep this decision log. Ref: ADR-0002.
- 2026-11-16 · Claude, unopposed · Accept `pathspec` (MPL-2.0) as a dev-only dependency. Ref: ADR-0001.
- 2026-11-16 · Claude, unopposed · Ignore every `.env*` file; move CI to `actions/checkout@v7` and `astral-sh/setup-uv@v10.3.3` (Node 24; setup-uv has no `v10` tag). Why: CI's Node 20 deprecation warning; the fair-play review.
- 2026-11-16 · Claude (ruling) · The Stop gate's last-edit check skips `docs/decisions.md` as well as handovers. Why: logging decisions after `make check` must not force a rerun (fair-play review).
- 2026-12-03 · Hari · Anthropic spend for dev runs is capped at $200 to start, set on the Anthropic side. It binds before the brief's $250 Opus line, and a tuning model or judge on the same key draws on it too. Ref: `HANDOVER.md` section 6.
- 2026-12-03 · Hari · vast.ai topped up to $112.60 of credit; the account bills from credit only, so the VM cannot spend past it. Ref: `HANDOVER.md` section 6 (VM line $100).
- 2026-12-03 · Hari · Record both kinds of decision: ours in this log, shown as an HTML page, and a per-task decision trace kept by the run-time harness. Add solid checks against fabricated results and a register of the competition rules. Ref: integrity design (in progress).
- 2026-12-03 · Hari · Approve the integrity design: a rules register checked by a test, evidence checks in `make check` and CI, a test-protection hook and a merge gate, `superpowers:verification-before-completion` preloaded in every agent, `ple-integrity-review` on every merge, the decision log as an HTML page, and a per-task decision trace in Phase 2. Ref: `docs/superpowers/specs/2026-12-03-integrity-design.md`.
- 2026-12-03 · Hari · Add a root `harness.py`, run only as a script, because Kaggle's submission requirements list it; `import harness` still finds the `harness/` package. Supersedes ADR-0001's "no root `harness.py`". Ref: integrity spec, section 9.
- 2026-12-03 · Hari · Documentation and the writeup are licensed CC BY 4.0 as well, as Kaggle's winners' licence asks. Ref: `NOTICE` (to be updated).
- 2026-12-03 · Claude (ruling) · Subagents in isolated worktrees write their reports inside their own worktree, and the lead checks that every file a report names exists before relying on it. Why: all three integrity-track implementers cited a report path outside their worktree, which the sandbox had refused; the lead's re-run of `make check` confirmed the code claims. Ref: integrity plan ledger.
- 2026-12-03 · Claude (ruling) · R37 lift for `tests/unit/test_guard.py`: drop `test_make_check_with_overrides_is_denied`, because R40's make protection moves into the Makefile (`override UV`, one `&&`-chained check line), which also closes `MAKEFLAGS=-i`; the guard's make-argument rule goes with it. Ref: integrity final review.
- 2026-12-03 · Claude (ruling) · A decision line lifts test protection (R37) only when it is dated today, names the test file and the token R37, and comes from the lead or Hari; the merge gate prints every lift it applies for the integrity review. Ref: integrity final review.
- 2026-12-03 · Claude (ruling) · Grader output, including the kit result file that a ledger row's evidence points at, lives under `runs/<run>/grader/`; the grader firewall closes `runs/**/grader` to builders, like verifier output. Why: the evidence check needs the file, and builders replaying runs must not see expected values. Ref: integrity final review.
- 2026-12-03 · Claude (ruling) · Until the 2026-12-28 freeze, no ledger row may name a holdout task, whatever its task set; the Phase 4 second-model pass runs on the 19 non-holdout tasks and adds the holdout tasks at the freeze. The by-task check lands in Phase 1 with the holdout list in `docs/eval/`. Ref: brief section 1.8; integrity final review.
- 2026-12-03 · Claude (ruling) · Ledger rows reach `main` by cherry-picking the `docs/eval/` commits from `ws/eval`; the dev-only `model_api` commit never merges, and the merge gate refuses it (R06). Ref: integrity final review.
- 2026-12-03 · Claude (ruling) · The merge gate accepts only `google-cloud/claude-opus-5-5` on `main`; changing the submitted model needs an ADR and a matching change to the gate. Ref: R06; integrity final review.
- 2026-12-03 · Claude (ruling) · Skip and xfail markers count anywhere in a test file, strings included, and the merge gate flags a drop in a file's assert count as a note the integrity review must answer. Why: the common skip spellings slipped past both layers, and weakened assertions had no automated signal. Ref: R37; spec section 10a.3.
- 2026-12-03 · Claude (ruling) · Ledger dates must be exact YYYY-MM-DD and not in the future. Why: the basic ISO form and a future date slipped past the holdout check. Ref: R12; spec section 10a.4.
- 2026-12-03 · Claude (ruling) · Rule tags count only in Python comments and docstrings, Makefile and YAML comments, and skill checklists; `tests/fixtures/` is skipped. Why: test data such as insulation R-values must never count as an enforcer. Ref: spec section 10a.7.
- 2026-12-03 · Claude (ruling) · A handover or decision line may cite a kit commit as well as one of this repository. Ref: R34; spec section 10a.8.
- 2026-12-03 · Claude (ruling) · The decisions page follows the claude.ai artifact page contract and uses IBM Plex fonts. Ref: spec section 10a.9.
- 2026-12-03 · Claude (ruling) · From ponytail-review of the integrity branch, take two shrinks and decline four (two test deletions, the page fonts, the status chips), with reasons in `docs/superpowers/plans/2026-12-03-integrity-ledger.md`. That file is the "integrity plan ledger" cited earlier in this log. Ref: integrity plan ledger.
- 2026-12-03 · Hari (brief) · Dev runs on `ws/eval` use `model_api: anthropic/claude-opus-5-5`; never on `main` or a submission candidate. Ref: the dev-only `model_api` commit on `ws/eval`, brief section 2.5.
- 2026-12-03 · Claude (ruling) · Start the run VM from vast.ai's own image `docker.io/vastai/kvm:ubuntu_cli_22.04-2025-05-16`, with no template and no onstart script. Why: template 770588, also named "Ubuntu 22.04 VM", pipes a remote script into bash on start. Ref: `docs/handover/eval.md`.
- 2026-12-03 · Claude, unopposed · Run VM is vast.ai instance 63887340 (offer 58660621, Quebec, x86, 19 vCPU, 49 GiB, 150 GB, $0.146/h; about $14/month of disk while stopped). Why: cheapest VM-capable x86 offer meeting the brief's size. Ref: `docs/handover/eval.md`.
- 2026-12-03 · Claude (experiment-runner), pending Hari · A passphrase-less key, `~/.ssh/ple-vast-vm_ed25519`, attached to instance 63887340 only, for non-interactive SSH. Why: the laptop key has a passphrase and no agent holds it. Ref: `docs/handover/eval.md`.
- 2026-12-03 · Claude (ruling) · The Phase 0b MCP sample is `custom-openai` on `anthropic/claude-opus-5-5`. Why: the brief's named example, and it passed on the Anthropic key, so no fallback sample was needed. Ref: `docs/handover/eval.md`.
- 2026-12-03 · Hari · Go ahead with the after-merge steps: `main` is fast-forwarded to the integrity branch (`c755d31`) locally; the push waits for Hari. Ref: ADR-0003.
- 2026-12-03 · Hari · Accept Phase 0b. Its acceptance test passed on the VM; dataset access stays open as a Phase 1 blocker. Ref: `docs/handover/eval.md`.
- 2026-12-03 · Claude (ruling) · `ws/eval`'s records reach `main` with its dev-only `model_api` commit described, not cited by hash; `ws/eval` is rebuilt as `main` plus that commit, and the other workstream branches fast-forward to `main`. Why: that commit never reaches `main` and its hash changes on every rebuild, so a hash cited on `main` would fail the R34 check in CI. Ref: R34.
- 2026-12-03 · Claude (ruling, asked by Hari) · Keep `~/.ssh/ple-vast-vm_ed25519` as the run VM's key, attached to instance 63887340 only and never to the account. Why: the laptop key, which kvdlra uses for its pods, has a passphrase and agent runs are unattended; scoping the passphrase-less key to one instance limits its reach. Ref: `docs/handover/eval.md`.
- 2026-12-03 · Hari · Restart agent sessions so the new preloads load: the finished Phase 0a and 0b sessions are archived and new sessions start per task. Remove the five finished agent worktrees under `.claude/worktrees/`. Ref: ADR-0003.
