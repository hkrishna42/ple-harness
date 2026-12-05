# ADR-0008: Run-time Option A (Claude Code CLI or Agent SDK), desk check

- Status: proposed
- Date: 2026-12-03

## Context

`HANDOVER.md` 3.2 offers two run-times. Option A wraps the Claude Code CLI or the Claude Agent
SDK, with file and shell tools redirected to the task container. Option B is a custom Python loop
from the kit's `plan-verify` sample and `taskbridge.py`. Section 10 (question 2) asks for Option
A's licence terms and container fit, and Phase 1 (section 7) asks for a three-task spike. 3.2 says
the choice is recorded as ADR-0001, but that number is taken by Phase 0a; the choice will be a
later ADR, or this one once accepted.

This ADR is a desk check only. Kit paths and lines are at kit commit `8320f04`; sample paths
are under `sample_submissions/`. Web pages were read on 2026-12-03. Package versions on that
date: `@anthropic-ai/claude-code` 2.1.336, `@anthropic-ai/claude-agent-sdk` 0.3.336,
`claude-agent-sdk` (PyPI) 0.2.189.

### 1. Licence terms

| Component | Licence | Source |
|---|---|---|
| Claude Code CLI (GitHub repo, npm package and its `linux-x64` binary package) | Proprietary: "All rights reserved. Use is subject to Anthropic's Commercial Terms of Service". npm says "SEE LICENSE IN README.md" | [LICENSE.md](https://github.com/anthropics/claude-code/blob/main/LICENSE.md); [npm registry](https://registry.npmjs.org/@anthropic-ai/claude-code/latest) |
| TypeScript Agent SDK | Same proprietary notice. Its `linux-x64` package is the same size as the CLI's, so it ships the same binary | [LICENSE.md](https://github.com/anthropics/claude-agent-sdk-typescript/blob/main/LICENSE.md); [npm registry](https://registry.npmjs.org/@anthropic-ai/claude-agent-sdk-linux-x64/latest) |
| Python Agent SDK | MIT for the SDK's own code, but "The Claude Code CLI is automatically bundled with the package" (README line 15). The Linux x86-64 wheel is about 178 MB | [LICENSE](https://github.com/anthropics/claude-agent-sdk-python/blob/main/LICENSE); [README](https://github.com/anthropics/claude-agent-sdk-python/blob/main/README.md); [PyPI](https://pypi.org/project/claude-agent-sdk/) |
| Both SDKs | The SDK is "a library that runs the Claude Code binary". Its use is governed by the Commercial Terms, except for components that carry their own LICENSE file | [Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview) |
| Commercial Terms | D.4 bars attempts to "reverse engineer or duplicate the Services". No clause grants a right to redistribute software | [Commercial Terms](https://www.anthropic.com/legal/commercial-terms) (effective 2025-06-17) |
| Running Claude Code in a product or service | "Unless we've mutually agreed otherwise": needs the Commercial Terms, an unmodified binary with no built-in sign-in method removed, and no paying for, reselling or intermediating Claude usage for end users. Each end user signs in with their own key or third-party provider credential | [Legal and compliance](https://code.claude.com/docs/en/legal-and-compliance) |

What the competition requires. The repository root holds an Apache-2.0 or MIT `LICENSE` (our R18,
Kaggle Overview). Code is Apache-2.0 with compatible dependencies (R14, Kaggle Rules B5 and C6),
and documentation is CC BY 4.0 (R15, B5a). Winners must be reproducible (R28, B5c and B7a). The
entry calls only its model's host (kit `docs/rules.md:67-70`). The kit expects that an entry may
hold "a vendored agent" (`kit/README.md:16`), and its own `agy-gemini` sample downloads a
closed-source CLI at build time (`sample_submissions/README.md:14`,
`sample_submissions/agy-gemini/install.sh:19-27`). This shows the kit accepts the mechanism. It
does not show that Anthropic's terms allow it. The lead read the Kaggle Rules tab in a browser on
2026-12-04. B5a asks for Apache 2.0 or MIT for the harness code. B5b, C6c and B7a(ii) exempt
generally commercially available software the entrant does not own, if the Sponsor can procure it
for no more than a prize: no licence grant is needed for it, but a winner names it, how to procure
it, and the parameters needed to replicate the run. B6b puts external tools and models under the
Host's Reasonableness Standard on cost and access.

- **(a) Shipping the CLI in the repository: not allowed.** Its licence grants no right to
  redistribute it. A copy would also sit under our Apache-2.0 `LICENSE`. The MIT Python SDK code
  could be vendored with a credit in `NOTICE`, but its wheel carries the CLI, so that is still (a).
- **(b) Installing it at build time from npm into `/opt/harness`: technically supported, licence
  unclear.** The build has internet and Node 22 (`kit/README.md:57-59`). The CLI is run unmodified
  and is configured only through documented flags and environment variables. Whether a
  competition entry counts as "your products or services" under the legal page is **unclear**
  (question L2 below).
- **(c) The organizers running it in Stage 2: unclear.** Their build always starts from scratch
  (`kit/README.md:167`), so it downloads the pinned version from npm. They would run Anthropic
  software under their own gateway key (`docs/models.md:62`), and Google pays for those runs
  (`HANDOVER.md` 2.4). Whether that needs their own acceptance of the Commercial Terms, and
  whether it meets R28, is **unclear** (L2; the competition pages answer L1 and most of L3).

The headless plan sign-in in `HANDOVER.md` 6. `claude setup-token` makes a one-year token for
`CLAUDE_CODE_OAUTH_TOKEN`. That token ranks fifth among credentials, and in `-p` mode
`ANTHROPIC_API_KEY` "is always used when present"
([Authentication](https://code.claude.com/docs/en/authentication)). Bare mode ignores the token.
The legal page says OAuth supports "ordinary use" for plan purchasers. Plan limits "assume
ordinary, individual usage of Claude Code and the Agent SDK". Developers may not route requests
through Free, Pro, Max or Ultra credentials on behalf of their users. The SDK overview says third
parties may not offer claude.ai login or rate limits in their products. Pro, Max and Ultra fall
under the Consumer Terms.

The route also breaks inside the kit:

- `eval/run.py:3452` and `kit check` build the serve environment with `kit/check.py:816-867`,
  where "No other variable of `values` reaches the serve container" (line 826).
- `submission.yaml` `env` may not hold a key (`kit/README.md:40`).
- For an `anthropic/` model the kit injects `ANTHROPIC_API_KEY` (`docs/models.md:122-123`), and
  that key outranks the token.

So the plan route works only outside `eval/run.py`. Committed artifacts cannot come from it (kit
`docs/rules.md:62-66`).

Unclear points and what would settle each:

- **L1.** Do Kaggle Rules B5 and C6 let a winning entry depend on a proprietary, no-cost CLI that
  is installed at build time? Answered by the Rules tab (read 2026-12-04): yes under B5b, C6c and
  B7a(ii), since the Sponsor can get the CLI at no cost, provided the writeup names it and how to
  install it. Only the Host's B6b reasonableness check remains; a forum question would confirm it.
- **L2.** Does the legal page's clause on products and services cover an entry that the hosts
  build and run with their own gateway key? Does that key count as the end user's own
  credential? A written answer from Anthropic (the legal page points to sales) or from the hosts
  would settle it. The competition pages do not answer it (read in full on 2026-12-05), but the
  Rules put the risk on the entrant. Under C9b the Sponsor may disqualify a winner, or give one
  week to resolve licence conflicts and remove software that breaks the software restrictions.
  Under C14a the entrant warrants that the entry infringes no third party's rights, and C14b
  makes the entrant indemnify the Sponsor. The hosts' contact on ple-bench.com is
  ple-bench@google.com.
- **L3.** Do the hosts accept running Anthropic software under the Commercial Terms in Stage 2?
  Mostly answered on 2026-12-05. B6b makes external models and tools acceptable unless the Host
  prohibits them, subject to the Reasonableness Standard, which counts the cost of a software
  licence. The CLI costs nothing to obtain, and in Stage 2 Google supplies the model key at no
  cost to the entrant (Overview). No prohibition appears in the Rules, the Overview, or
  ple-bench.com's competition, guide and agents pages. The Overview's "How to Submit" says to
  start from the kit samples, one of which (`agy-gemini`) installs a closed-source CLI at build
  time, and the guide says to wrap an existing CLI agent with `taskbridge.py`. Still open:
  whether Google, as the party running the CLI, accepts Anthropic's terms. That is L2.
- **L4.** Are batch benchmark runs on Hari's plan "ordinary, individual usage"? The Kaggle side
  is answered: the Overview allows local experiments and artifacts on a personal LLM
  subscription or API key. The Anthropic side is not: Anthropic's terms decide it, and Anthropic
  support would settle it. The kit's `ANTHROPIC_API_KEY` outranks the plan token in
  `eval/run.py` (above), so the plan could serve only spikes outside the kit. Until then, use API
  credits.

### 2. Fit with the serve container

Kit limits: `kit/README.md:57-64, 70-84, 105-106`, `kit/stack.py:77, 944-950` and
`kit/build.py:64-66`. Claude Code facts: [env vars](https://code.claude.com/docs/en/env-vars),
[CLI reference](https://code.claude.com/docs/en/cli-reference),
[headless](https://code.claude.com/docs/en/headless),
[network config](https://code.claude.com/docs/en/network-config),
[MCP](https://code.claude.com/docs/en/mcp) and [setup](https://code.claude.com/docs/en/setup).

| Limit | What the CLI needs | Verdict |
|---|---|---|
| Build: Node 22, 30 min, `/opt/harness`, 2 GiB packed, 8 GiB unpacked | The npm package needs Node 22 or later and runs a `postinstall`. The `linux-x64` binary package is 425,919,538 bytes unpacked (npm registry). Pin it with a lockfile and `npm ci --prefix {src}`, as `pi-opus/submission.yaml:17-18` does. The native binary does not use Node at run time (setup) | Size fits. Build time is unknown until measured |
| Serve: uid 1000, read-only root; `$HOME` and `/tmp` are 1 GB tmpfs each | Config and transcripts go under `~/.claude`; `CLAUDE_CONFIG_DIR` moves them. `--no-session-persistence` stops transcripts, which also serves kit `docs/rules.md:71`. `serve` runs in `/opt/harness/src` (`kit/README.md:71-72`), which holds this repo's `CLAUDE.md` and build-time `.claude/`. A `-p` session loads those from its working directory unless `--bare` is passed (headless) | Needs config: a per-task scratch config dir and an empty working directory, as agy does (`agy-gemini/serve.py:473-490, 516`), plus `--bare` |
| 2 CPUs, 4 GB RAM | The setup page lists "4 GB+ RAM" for a whole machine. The agy sample reports 300 to 400 MB per session (`agy-gemini/README.md:71`) | Unknown until measured (peak memory) |
| 512 processes | The CLI process, one stdio MCP bridge and its threads. With built-in Bash off, there are no local shells | Unknown until measured; likely small |
| WebSocket accepted within 120 s | `serve.py` listens before any task arrives, and the CLI starts per task. MCP server start-up waits up to `MCP_TIMEOUT` (30 s by default) | Fits |
| Outbound to the model API only; provider tools rejected with 400 | By default the CLI sends telemetry, feature-flag fetches, error reports and update checks. Set `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1`, `DISABLE_TELEMETRY=1`, `DISABLE_ERROR_REPORTING=1` and `DISABLE_UPDATES=1`. In local `anthropic/` runs, `api.anthropic.com` is the allowed host (`docs/models.md:116`), so telemetry would get through unless it is off. Turn the built-in tools off with `--tools ""`, which removes web search and web fetch (rejected by `kit/model_proxy/effort_default.py:81-93`). Background work runs on the model named by `ANTHROPIC_DEFAULT_HAIKU_MODEL`. The evaluation key returns 403 for any model but the declared one (`docs/models.md:65-66`), so point that variable at `$MODEL_NAME`; `CLAUDE_CODE_DISABLE_TERMINAL_TITLE=1` skips the title request | Needs config, then a check of `egress.log` |
| Model endpoint through the gateway | The evaluator sets `ANTHROPIC_BASE_URL` and `ANTHROPIC_API_KEY` (`docs/models.md:62`), and `env` cannot override them (`kit/README.md:42`). The CLI reads both. The local proxy passes Claude parameters through to Vertex AI unchanged (`kit/model_proxy/config.yaml:19-21`). Behind a gateway the CLI turns MCP tool search on, and sends `defer_loading` fields and `tool_reference` blocks with an `anthropic-beta` header (MCP doc). `pi-opus/harness.py:67-74` lists features the Google Cloud route refuses. A 400 counts as a harness failure (kit `docs/rules.md:39-41`) | Unknown until measured. `ENABLE_TOOL_SEARCH=false` is the fallback |
| Idle connections close after 30 min (`docs/protocol.md:152-156`) | `API_FORCE_IDLE_TIMEOUT=0` (`docs/models.md:141-144`) turns off the 5-minute body idle timeout. The byte-level and event-level watchdogs still fire after 300 s on a custom base URL. `CLAUDE_STREAM_IDLE_TIMEOUT_MS` raises them, up to 30 min (network config) | Needs config. Silent max-effort thinking is unknown until measured |
| At most 8 requests at once; `exec` up to 600 s (`docs/protocol.md:45-50, 66-72`) | The CLI may call tools in parallel; the bridge caps concurrency (agy uses 4 workers, `agy-gemini/task_mcp.py:491`). `MCP_TOOL_TIMEOUT` defaults to about 28 hours, and stdio servers have no per-request timer | Fits with config |
| `cancel`, then 10 s to send `done` (`docs/protocol.md:143-150`) | Handled by `taskbridge.py`, not by the CLI (point 3) | Fits |
| Tool catalogs up to about 500 KB (`docs/protocol.md:96`) | Tool search defers MCP schemas if the gateway accepts it. Otherwise every schema loads up front. MCP results are capped at 25,000 tokens by default (`MAX_MCP_OUTPUT_TOKENS`) | Unknown until measured |

### 3. How the kit samples reach the task container

Only `agy-gemini` reaches the task container through an MCP bridge. `hermes-opus` and `pi-opus`
replace their tools in process and use MCP only for the task's own servers. All three run the
agent as a subprocess of a `taskbridge` server, and that subprocess talks to the local
`taskbridge.Relay` over HTTP (`sample_submissions/taskbridge.py:679-741`). The Relay maps
`POST /exec`, `/read_file` and `/write_file` to `Session.exec`, `read_result` and `write_file`
(lines 808-852). It maps `/mcp/<name>/...` to the `http` request (lines 809-810 and 922).

| | `agy-gemini` | `hermes-opus` | `pi-opus` |
|---|---|---|---|
| Run-time (`README.md`, the samples index) | Antigravity CLI 1.4.10, closed source (`README.md:14`) | Hermes Agent v0.22.2 (`README.md:12`) | Pi 1.1.0 (`README.md:13`) |
| Install | Downloads a pinned tarball, checks its SHA-512, then builds a venv (`agy-gemini/install.sh:19-29`) | `git clone` of the tag with a commit check, then `uv sync` and a patch (`hermes-opus/submission.yaml:17-25`) | `npm ci` from a lockfile, then a venv (`pi-opus/submission.yaml:17-20`, `pi-opus/package.json:4-6`) |
| Built-in tools | Off: the agent file sets `tools: []` (`agy-gemini/serve.py:110-114`) | Web, browser and similar toolsets are off (`hermes-opus/serve.py:79-99, 210`). The shell runs in the task container through a terminal-backend plugin (`hermes-opus/task_env/__init__.py:179-265`, `hermes-opus/serve.py:215, 311`), and Hermes's file tools go through that shell (`hermes-opus/README.md:16-19`) | An extension re-registers `read`, `write`, `edit` and `bash` on the Relay (`pi-opus/task-tools.ts:143-197`). `grep`, `find` and `ls` are off (`pi-opus/README.md:56`) |
| Bridge to the task container | Stdio MCP server `task_mcp.py`, launched by agy with `sys.executable` (`agy-gemini/serve.py:393-405`). Its tools are `shell`, `read_file`, `write_file` and `edit_file` (`agy-gemini/serve.py:61`). Each posts to the Relay: `shell` to `/exec`, the file tools to `/read_file` and `/write_file` (`agy-gemini/task_mcp.py:141-158, 193-238, 252-278`). It reads JSON-RPC lines from stdin (`agy-gemini/task_mcp.py:489-501`) | Plugin calls to Relay `/exec` and `/read_file` (`hermes-opus/task_env/__init__.py:56-75, 105-171`) | Extension calls to Relay `/exec`, `/read_file` and `/write_file` (`pi-opus/task-tools.ts:147-155, 176-189`) |
| Task MCP servers | Lists each server's tools with `MCPClient`, then registers it as `serverUrl: relay.mcp_url(name)` with eager tools (`agy-gemini/serve.py:192-204, 406-428`) | Added to `config.yaml` `mcp_servers` with relay URLs (`hermes-opus/serve.py:227-230`) | Written to `mcp.json` with relay URLs and a 300 s timeout (`pi-opus/harness.py:190-194`) |
| Model endpoint | Gemini API through `GEMINI_API_KEY` and `GOOGLE_GEMINI_BASE_URL` (`agy-gemini/README.md:23-24`, `agy-gemini/serve.py:99-108`). Telemetry and updates are off (`agy-gemini/serve.py:104, 489`) | Native Anthropic provider on `ANTHROPIC_BASE_URL`, with longer stream timeouts and a thinking patch (`hermes-opus/serve.py:54-69, 133-162`, `hermes-opus/README.md:30-34`) | Native `anthropic` provider on `ANTHROPIC_BASE_URL`, with a list of features the gateway refuses, a one-hour idle timeout, and `PI_OFFLINE` and `PI_TELEMETRY=0` (`pi-opus/harness.py:60-74, 110-122, 284-291`) |
| `cancel`, `done`, final message | `run_process` stops agy 90 s before the deadline. A watchdog resumes a stalled run. The final message comes from stream-json, and the sample raises if agy produced nothing (`agy-gemini/serve.py:49, 335-368, 456-567`) | The `--run-budget` wrap-up notice comes 600 s before the end, and `run_process` stops Hermes 60 s before it. The final message is the text after the last tool call (`hermes-opus/serve.py:115-130, 234-264, 334-362`) | `run_process` stops Pi 90 s before the deadline. The final message is the last assistant text, and the sample raises if the model never answered (`pi-opus/harness.py:198-233, 317-332`) |

The shared `taskbridge` handles the protocol end the same way for all three. On `cancel` it gives
`solve` 2 s, cancels it, waits up to 6 s more, and sends `done` with `session.final_message`. A
`solve` that raises sends `error` unless a summary exists (`taskbridge.py:585-641`).
`run_process` kills the agent's whole process group before the deadline (lines 1426-1528). The
server runs with `ping_interval=None` (lines 661-663).

What an Option A entry would reuse:

- `taskbridge.run`, `Relay`, `MCPClient` and `run_process` unchanged, so `cancel` and `done`
  work as they do in the kit samples.
- agy's design almost one for one:
  - the stdio bridge `task_mcp.py`;
  - a unique bridge server name;
  - a per-task home and an empty working directory;
  - listing the task's MCP tools first;
  - stream-json parsing for the final message and usage;
  - resuming a stalled run.
- For Claude Code, `--tools ""` replaces `tools: []`; `--strict-mcp-config --mcp-config <file>`
  replaces `mcp_config.json`, with the task's servers entered as `http` servers at
  `relay.mcp_url`; then `--output-format stream-json`, `--dangerously-skip-permissions`,
  `--no-session-persistence` and `--bare`.
- From `pi-opus`: the list of features the gateway refuses, as a checklist, and its token
  arithmetic, where cached reads count inside input (`pi-opus/harness.py:224-233`). From `hermes-opus`:
  the wrap-up budget.
- With the Python Agent SDK, tools "defined as Python functions" (SDK README) could call
  `Session.exec` directly and skip the Relay hop for file and shell tools. Task MCP servers still
  need `Relay.mcp_url`.

## Decision

None yet. Following `HANDOVER.md` 3.2 ("Decide on measured score and cost on the Opus subset, not
on preference"), the choice waits on the three-task spike of Option A on the Opus subset (section
7, Phase 1). Option B (`plan-verify`) runs on the same three tasks with the same `model_api` and
judge. Each paid run states its cost estimate first.

The spike must measure:

1. Score per task, and the hard-constraint pass per deliverable, for A against B.
2. Cost per task: input, output and cache-read tokens from `usage` messages, including any
   background calls.
3. The number of 400 and 403 replies from the gateway or proxy. The target is zero.
4. Stream aborts and retries from the CLI's idle timers, and wall time per task.
5. Every host in `egress.log` other than the model host.
6. Peak memory, process count, and `$HOME` and `/tmp` use in the serve container.
7. Build time and bundle size; `kit check` with its MCP stage and `--cancel-test`.
8. Tokens in the first model call (system prompt plus tool schemas), with tool search on and off.

Adopting A also needs a written answer to L2 (the competition pages answer L1 and most of L3).

## Alternatives considered

- **Option B**: a custom loop from `plan-verify` and `taskbridge.py`. It has the smallest fixed
  context and gives full control of cache breakpoints and effort per phase (`HANDOVER.md` 2.5,
  3.2), but there is more to build.
- **Option A through the CLI as a subprocess**: the agy pattern above. It has the most kit
  precedent.
- **Option A through the Python Agent SDK**: in-process tools, same bundled binary, same licence.
- **Option A through the TypeScript SDK**: a Node wrapper. The protocol side would follow
  `node-protocol` rather than `taskbridge.py`.
- **Plan sign-in for the spike**: it does not run under `eval/run.py` (point 1). Keep it only for
  spikes outside the kit, if L4 allows.

## Consequences

- If A is adopted: the runtime lives in its own `runtime/` folder with its own configuration
  (`HANDOVER.md` 3.2). The entry pins a proprietary binary that it cannot ship, and a gateway
  change in Claude Code can break runs until we pin or reconfigure. Caching and effort move into
  the CLI's hands.
- If B is adopted: L1 to L4 stop mattering, and `cost/` keeps full control.
- Either way, the `taskbridge` protocol end and the Relay are reused.

## Evidence

None: desk check, no runs. Sources:

- Kit at `8320f04`: `kit/README.md`, `docs/protocol.md`, `docs/models.md`, `docs/rules.md`,
  `kit/check.py`, `kit/stack.py`, `kit/build.py`, `kit/model_proxy/`, `eval/run.py`,
  `sample_submissions/README.md`, `taskbridge.py`, `agy-gemini/`, `hermes-opus/`, `pi-opus/`.
- This repo: `HANDOVER.md` 2.2 to 2.5, 3.2, 6, 7 and 10; `docs/rules.md`.
- Anthropic: the licence files and registry entries linked in point 1; code.claude.com pages
  legal-and-compliance, agent-sdk/overview, authentication, env-vars, cli-reference, headless,
  network-config, mcp and setup; anthropic.com/legal/commercial-terms.
- Kaggle Rules tab, read in a browser on 2026-12-04 (sections B5, B6, B7 and C6), then in full
  on 2026-12-05 (sections A, B and C1 to C18):
  https://www.kaggle.com/competitions/physical-engineerings-last-exam/rules
- Kaggle Overview tab, which the Rules incorporate by reference (section A), and
  ple-bench.com's `/competition`, `/competition/guide` and `/competition/agents`, read in a
  browser on 2026-12-05.
