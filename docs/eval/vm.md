# Run VM

The run VM's lasting facts. Handovers are rewritten every session, so they point here instead of
carrying these lines. Only `experiment-runner` starts or stops the VM, and every start states its
cost first.

- vast.ai instance 63887340 (`ple-eval-vm`), stopped between runs. Ubuntu 22.04.5 x86_64,
  19 vCPU, 49 GiB, 150 GB; Docker 28.1.1, uv 0.13.12, Harbor 0.20.0; the kit at `~/ple`, pinned
  at the `Makefile`'s `KIT_SHA`; dev keys in `~/.config/ple/dev.env` (mode 600).
- Start: `vastai start instance 63887340`, wait 11 to 14 minutes, then `vastai ssh-url 63887340`
  and `ssh -i ~/.ssh/ple-vast-vm_ed25519 -o IdentitiesOnly=yes -p <port> root@<ip>`. That key is
  attached to this instance only, never to the account (decision line 50).
- Stop after every run: `vastai stop instance 63887340`.
- At the next start: remove from the VM's `~/.ssh/authorized_keys` the three kvdlra keys deleted
  from the account on 2026-12-03 (decision line 54).
