# Handover: 2026-12-03

- Phase: 0b (kit and VM). Its acceptance test passes: the kit's MCP sample `custom-openai` passes
  `smoke` and `mcp` on the VM. Dataset access is still blocked (Hari).
- Branch and HEAD: `ws/eval` at the commit that adds this file, on top of its dev-only `model_api` commit. Not pushed.
- Session goal: Phase 0b acceptance (HANDOVER.md section 7), worked through `experiment-runner`.

## What changed

- The dev-only commit: `model_api: anthropic/claude-opus-5-5` for dev runs on `ws/eval` only. Never merge it to
  `main`. Before any submission candidate, set `google-cloud/claude-opus-5-5`.
- VM: vast.ai `63887340` (`ple-eval-vm`), stopped: Ubuntu 22.04.5 x86_64, 19 vCPU, 49 GiB, 150 GB;
  Docker 28.1.1, uv 0.13.12, Harbor 0.20.0, kit `~/ple` (`8320f040`), keys `~/.config/ple/dev.env`
  (600). Restart: `vastai start instance 63887340`, wait 11-14 min, `vastai ssh-url 63887340`,
  `ssh -i ~/.ssh/ple-vast-vm_ed25519 -o IdentitiesOnly=yes -p <port> root@<ip>`. Stop after runs.
- `kit check` of `custom-openai` on `anthropic/claude-opus-5-5`: every stage through `mcp` passes
  (4 MCP `http` calls). `artifacts` warns: samples ship none.
- `make kit-check` of this repo exits 0. Every stage through smoke passes. `mcp` WARNs: 0 `http`
  requests and no deliverable. Failure class for builders: the harness has no MCP client.
- Preload probe (LATEST.md "Not verified"): `harness-engineer`, with no tools, holds the full text
  of both declared preloads (ponytail, TDD); `ple-*` only as names. Preloads work.

## make check

Result: pass after the last edit (75 passed; `kit validate` ok, with the local-model note).

## Ledger rows added

none. Kit checks (Opus 5.5 rates): `custom-openai` 6,619/193 tokens $0.030; ple-harness
27,729/3,926 $0.189. VM 0.674 h, about $0.10; the stopped disk costs about $14/month.

## Decisions and ADRs

Five 2026-12-03 lines in `docs/decisions.md`: the dev `model_api`, the image without a template,
instance 63887340, the VM-only SSH key (pending Hari) and `custom-openai` as the MCP sample. No ADR.

## Reviews

none (no merge).

## Blockers (who must act)

- Hari: dataset `auth-check` returns 403. Request access on the dataset page while signed in.
  The token is valid but write-scoped; the kit needs only a read token.
- Hari: keep or delete `~/.ssh/ple-vast-vm_ed25519`, a passphrase-less key the agent made for
  instance 63887340 only, or else run `ssh-add ~/.ssh/id_ed25519` before VM sessions.
- Hari: vast.ai template 770588 ("Ubuntu 22.04 VM") runs `curl http://OOB/poison | bash` on
  start; never use it. Account SSH keys 1038840, 1039077 and 1040053 match no laptop key and
  reach every new instance; 418828 is a malformed copy of the laptop key.
- Hari: the Phase 0b gate decision.

## Next step

Phase 1 on the VM once the dataset opens: fix the task sets in `docs/eval/` and run `plan-verify` on
the Opus subset, stating the cost first. First check that `reasoning_effort` works on `anthropic/`.

## Deviations from the brief

- Phase 0b ran on 2026-12-03, not by 2026-11-18.
- The VM key is a separate passphrase-less key, not the laptop key (see Blockers).
