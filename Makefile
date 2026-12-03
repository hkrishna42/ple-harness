# Build-time commands for ple-harness. See CLAUDE.md.
KIT_SHA := 8320f0402fdca9f42476607f72bcfd5271cd50c9
# The kit sits next to the main checkout; worktrees find it through the git common dir.
KIT ?= $(abspath $(shell git rev-parse --path-format=absolute --git-common-dir)/../../ple)
override UV := uv run --frozen

.PHONY: check kit kit-check handover

# R40: one && chain and override UV, so -i, -e or UV=... cannot fake the marker
check: kit
	$(UV) ruff check . && \
	$(UV) ruff format --check . && \
	$(UV) mypy --strict harness cost .claude/hooks/guard.py scripts && \
	PLE_KIT_DIR=$(KIT) $(UV) pytest -q && \
	(cd $(KIT) && uv run --quiet python -m kit validate $(CURDIR)) && \
	mkdir -p .claude/state && touch .claude/state/tests-ran && echo "make check: all green"

kit:
	@test -d $(KIT) || git clone --quiet https://github.com/google-research/ple $(KIT)
	@test "$$(git -C $(KIT) rev-parse HEAD)" = "$(KIT_SHA)" || \
		(git -C $(KIT) fetch --quiet origin && git -C $(KIT) checkout --quiet $(KIT_SHA))

kit-check: kit
	cd $(KIT) && uv run python -m kit check $(CURDIR) $(ARGS)

# ADR-0002: ws/<name> writes docs/handover/<name>.md; main writes LATEST.md
HANDOVER = docs/handover/$(or $(patsubst ws/%,%,$(filter ws/%,$(shell git branch --show-current))),LATEST).md

handover:
	cp docs/handover/TEMPLATE.md $(HANDOVER)
	@echo "Now fill in $(HANDOVER) (skill ple-handover)."

.PHONY: verify-ledger
# R36: experiment-runner and failure-analyst only; it reads runs/ (grader firewall)
verify-ledger:
	$(UV) python -m scripts.ledger

.PHONY: decisions-html
# R35: the decision log as a page; the lead republishes it after every merge into main
decisions-html:
	$(UV) python -m scripts.decisions_html

.PHONY: merge-gate
# R06 R37: the lead runs this before every merge into main
merge-gate:
	@test -n "$(BRANCH)" || (echo "usage: make merge-gate BRANCH=<branch>" && exit 2)
	$(UV) python -m scripts.merge_gate $(BRANCH)
