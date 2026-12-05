# Phase 2 core harness: design

- Status: Approved by Hari on 2026-12-05, as written (decision line 100)
- Date: 2026-12-04
- Workstream: `ws/harness`
- Scope: the parts of the Phase 2 harness that both runtime options need (brief
  `docs/handover/briefs/phase-2-design.md`)
- ADRs: ADR-0004 to ADR-0007, accepted 2026-12-05
- Decision lines: 33 rulings dated 2026-12-04 (26 from the brainstorm, 7 from planning), each
  marked "Claude (ruling), Hari may change it".
  Hari was away; the brainstorm ran with Claude as the questioner (appendix A).

## Rulings to check first

These rulings move the design most if Hari changes them, so they are listed in that order.

1. **The runtime seam** (ADR-0004). A shared task driver owns phases, deadlines, drafts, the gate,
   verify rounds, the final message and `cancel`. The runtime supplies only `start` and `ask`.
   The Phase 1 spike then compares runtimes under the same task control.
2. **One worker conversation** (ADR-0004). The driver steers one worker conversation through the
   phases instead of plan-verify's separate planner and worker. Only the verifier is fresh.
3. **The interim runtime** (ADR-0004). Until the runtime ADR lands, the plan-verify loop moves
   from `serve.py` into `harness/loop.py`. If Option A wins, an adapter replaces that file only.
4. **Time shares** (ADR-0004). The plan ends at 10% of the time, the draft at 20%, work when 25%
   is left. The wrap-up reserve is 5%, clamped to 240-900 seconds.
5. **State outside the working directory** (ADR-0006). Harness files in the task container live
   in `/tmp/ple-harness/`, so the exporter never copies them as deliverables.
6. **The ledger and the gate** (ADR-0006). `ledger.json` is JSON. Each hard constraint carries a
   shell check whose exit code decides it. A waiver counts only after the work phase.
7. **No binary stubs** (ADR-0006). The driver re-prompts for a missing deliverable instead of
   writing empty docx, xlsx or pdf files. At finalize it writes the worker's last summary into
   a missing `.md` or `.txt` deliverable.
8. **Log frames carry only the trace** (ADR-0007). No model text, tool arguments or tool output
   go to `log`. The plan-verify sample's `plan:`, verdict and tool-argument logs are removed.
9. **Provenance by matching** (ADR-0007). Numbers are checked only in deliverables the model
   typed through `write_file` or `edit_file`. Numbers a script wrote count as the script's.

## 1. Goal

Turn the kit's plan-verify sample into the core harness that HANDOVER section 3.1 describes:
intake, plan, early draft, work, self-check gate, independent verifier and finalize, with an MCP
client and a per-task decision trace. Build only what both runtime options need, so the
Phase 1 spike can swap the runtime without touching the rest.

Success, for the parts this design covers:

- `make kit-check` passes its `smoke` and `mcp` stages: in the `mcp` stage the harness sends
  `http` requests and writes `mcp.txt` (Phase 0b saw 0 requests and no file).
- No run on the tuning tasks ends without a gradable deliverable or without `done`.
- R08, R09, R22, R33 and R41 each gain an automatic enforcer (section 9).

Not in this design: per-phase reasoning effort, prompt caching beyond what the loop already
does, compaction, run-time skills, domain tools, and the verifier's prompt text. The cost
workstream, Phase 3 and verifier-engineer own those. The tool table leaves room for a
`load_skill` row.

## 2. Sources

- `HANDOVER.md` sections 1, 2.3, 2.5, 3.1, 3.2, 3.4 and 7.
- The kit at `8320f0402fdca9f42476607f72bcfd5271cd50c9`: `docs/protocol.md`, `docs/rules.md`
  (line 71: test-task prompts and files are never logged or stored), `docs/artifacts.md` (the
  exporter copies every changed file under a task's deliverable paths), `kit/relay.py` (each
  `log` frame becomes a `harness:` line in the protocol transcript), and the samples
  `plan-verify`, `custom-openai` (MCP catalog) and `agy-gemini` (a CLI behind a stdio MCP
  bridge).
- `taskbridge.py` in this repository: `Session`, `MCPClient`, `Relay`, `run_process`.
- The integrity spec, section 8 (the run-time decision trace).
- `docs/rules.md`: R08, R09, R22, R33 and R41 are `gap (Phase 2)`.
- Phase 0b's finding in `docs/handover/eval.md`: no MCP client, 0 `http` requests.

## 3. Architecture

```text
evaluator ──WebSocket── taskbridge.run(driver.solve)
                               │
                        harness/driver.py ── harness/clock.py        deadlines
                         │        │
                         │        └── helper.py in the task container  intake, gate, procs
                         │
                  runtime: start/ask        harness/loop.py now; an Agent SDK adapter if A wins
                         │
                  harness/tools.py          one call path for every tool call
                    ├── container tools  → Session.exec / read_file / write_file
                    ├── harness/mcp.py   → taskbridge.MCPClient → Session.http
                    ├── run_checks       → helper.py gate
                    └── harness/trace.py + harness/provenance.py   events, numbers
```

| File | Job | Owner |
|---|---|---|
| `serve.py` | `taskbridge.run(driver.solve)`; nothing else | harness-engineer |
| `harness/driver.py` | Phases, phase prompts, gate and verify rounds, final message, cancel | harness-engineer |
| `harness/clock.py` | Task time, phase deadlines, wrap-up reserve (pure) | harness-engineer |
| `harness/loop.py` | Interim runtime: the plan-verify loop behind `start` and `ask`; retry policy | harness-engineer |
| `harness/tools.py` | Tool table and the single call path | harness-engineer |
| `harness/mcp.py` | Task MCP: connect, direct or catalog mode, `mcp_find`, `mcp_call` | harness-engineer |
| `harness/trace.py` | Event emitter, templates, validation; the only caller of `session.log` | harness-engineer |
| `harness/provenance.py` | Number extraction and matching (pure) | verifier-engineer |
| `harness/container/helper.py` | Container script: `intake`, `gate`, `procs` | verifier-engineer |

`harness.py` at the root keeps running `serve.py` only (ADR-0003). The plan-verify code in
`serve.py` moves; it is not rewritten.

## 4. Task driver

### 4.1 Clock

`T` is `limits.agent_timeout_sec` when the task message arrives; an untimed task uses
`T = 21600` (six hours). The reserve is `R = min(max(240, 0.05 T), 900, 0.25 T)`. Each phase
ends when the time left reaches its threshold:

| Phase | Ends when time left is | Model calls |
|---|---|---|
| intake | no threshold; each command has its own timeout | none |
| plan | `0.90 T` | worker |
| draft | `0.80 T` | worker |
| work | `0.25 T` | worker |
| gate, verify, fix | `R` | verifier and worker |
| finalize | `0` (inside the reserve) | none |

A phase whose window is shorter than 120 seconds is skipped, except finalize. Every `exec`
timeout is clamped to the time left before the current phase's threshold (and to 600 seconds),
so one command cannot eat the reserve. The worker sees the minutes left for the current phase
after each tool result, as in plan-verify.

### 4.2 Phases

1. **Intake** (no model). Probe the state directory (`/tmp/ple-harness`, else
   `$HOME/.ple-harness`). Write `helper.py` there and run `helper.py intake`. Connect the task's
   MCP servers (section 6.3). Take candidate deliverable paths from the instruction: absolute
   paths, and relative paths that end in a known deliverable extension. If `python3` is missing,
   the bash fallback lists files with `find`, and the gate and provenance stay off (section 11).
2. **Plan**. The worker gets the instruction, `index.md`, the candidate paths and the MCP
   section. It is asked to read what it needs and write `ledger.json` (section 7.4). The driver
   validates it with `helper.py gate --validate`. An invalid or missing ledger gets one
   re-prompt with the validation errors; after that the candidate paths stand in for the
   deliverables list.
3. **Draft**. The worker writes a first version of every deliverable. The prompt says that a
   small task may be finished outright here. The driver then checks which declared deliverables
   exist. A missing one gets one re-prompt that names it, with a window of at most 5% of `T`.
4. **Work**. The worker completes the deliverables, computing every load-bearing number with a
   script or tool. It can call `run_checks` at any time; waivers do not count yet.
5. **Gate, verify, fix**. At most two fix rounds, while a round can start 120 seconds before
   the reserve. Each round runs the gate with waivers allowed, and provenance (section 8.5).
   - If the gate fails, the fix prompt carries the failing check IDs with the end of their
     output, the missing or malformed deliverables, and any untraced numbers.
   - If it passes, a fresh verifier conversation checks the work, with the untraced numbers in
     its input. It answers `PASS` or a numbered list of gaps; the gaps become the fix prompt.
   - The loop stops at `PASS`, or when no round can start. Untraced numbers alone never block
     the verifier, so a label or a citation that stays untraced cannot use up every round.
6. **Finalize** (no model, inside the reserve). Write the worker's last summary into any
   declared `.md` or `.txt` deliverable that is still missing. List the declared deliverables
   with their sizes (`wc -c`). Run `helper.py procs <mark>` (section 4.5). Compose the final
   message, emit the `stop` event, return.

Each phase runs inside its own `try`. An exception emits a `policy` event naming the exception
type and moves on to the next phase; finalize always runs.

### 4.3 Final message

The final message is the worker's last non-empty answer, followed by a short list the driver
writes from the finalize listing: each delivered path with its size, and a sentence naming any
declared deliverable that was not produced. If the worker never answered, one fixed sentence
introduces the list. `session.final_message` holds the best version at all times: a
provisional message after the plan (the planned paths), the latest worker answer with the path
list after every worker step, and the full message at finalize.

### 4.4 `cancel`, errors and `done`

- The driver runs the phases as one asyncio task and also waits on `session.cancelled`. On
  cancel it cancels the phases task, emits the `stop` event, and returns
  `session.final_message` at once. taskbridge allows the handler 2 seconds and sends `done`.
- `solve` never raises, so taskbridge never sends an `error` frame. A crash in a phase is
  contained (section 4.2), and a crash outside the phases falls back to the final message.
- After cancel no request goes out, because the evaluator refuses them. The evaluator stops
  task processes itself.

### 4.5 Processes

Every `bash` tool command starts with `export PLE_HARNESS_MARK=<token>`, a random token per
task. `helper.py procs <token>` sends SIGTERM, then SIGKILL after 2 seconds, to every process
whose environment carries that marker, except itself and its ancestors. Processes the harness
did not start, such as task MCP servers, never carry it. The kit's exporter uses the same kind of
marker; like it, a process started with `env -i` escapes (section 11).

## 5. Runtime seam

```python
async def start(ctx: Ctx, system: str, tools: list[Tool]) -> Conversation: ...


class Conversation:
    async def ask(self, prompt: str, until: float) -> str: ...
```

- `ctx` carries the session, the clock and the trace; the tool list sets what a role may do.
- `until` is the time left, in seconds, at which `ask` must have returned. It returns the
  model's answer, or the text it has so far when time runs out; `''` when there is none.
- `ask` reports one `usage` frame per model call. It sends every tool call through
  `tools.call` (section 6.2) and never raises on a model error.
- **Interim runtime.** `harness/loop.py` holds plan-verify's `agent()` loop and its
  helpers (`marked`, `recover`, `shorten`, the wrap-up nudge), moved and typed. A
  `Conversation` keeps its message list, so a fix round continues the worker's conversation.
- **Retries (R33).** One pure function, `retry(status, message, attempt)`, returns `shorten`,
  `wait` or `stop`. A 400 whose message says the context is full returns `shorten`; any other
  400 returns `stop`. 408, 409, 429, 5xx and no answer return `wait` until the waits run out.
  After `stop`, `ask` returns what it has.

What an Option A adapter must supply. This is the checklist for the `ws/eval` desk check and the
spike:

1. `start` and `ask` on the Agent SDK or the CLI, with the session resumed for each `ask`.
2. All built-in tools off. Its only tools are our tool table, offered as in-process MCP tools.
   If only the bare CLI fits the serve container, use a stdio bridge like agy-gemini's
   `task_mcp.py` that writes its trace events to a file the driver forwards.
3. Its configuration lives in its own `runtime/` folder, so the build-time `.claude/` never
   loads into a task.
4. Evidence that it never retries a 400 unchanged.
5. `usage` frames: one per model call, or one per `ask` if the client reports only totals.
6. It stops by `until`.

## 6. Tool table

### 6.1 Rows

| Tool | Arguments | Roles |
|---|---|---|
| `bash` | `command`, `timeout_sec` (optional) | worker, verifier |
| `read_file` | `path` | worker, verifier |
| `write_file` | `path`, `content`, `append` (optional) | worker |
| `edit_file` | `path`, `old_text`, `new_text`, `replace_all` (optional) | worker |
| `run_checks` | none | worker, verifier |
| `mcp_find` | `query` | worker, verifier (catalog mode) |
| `mcp_call` | `tool`, `arguments` | worker (catalog mode) |
| `<server>__<tool>` | the task tool's own schema | worker (direct mode) |

Each row is a name, a description, a JSON schema and an async function taking the session and
the arguments. `edit_file` is a read, a replace and a write, so the harness always knows the
content it wrote. The verifier is told not to change files, as in plan-verify.

### 6.2 The call path

`tools.call(session, name, arguments)` is the only way a runtime runs a tool:

1. Assign the next call ID (`c1`, `c2`, ...).
2. Parse the arguments. Bad JSON becomes an error result for the model, as in plan-verify.
3. Clamp `bash` timeouts (section 4.1).
4. Run the function. A `TaskError` or `MCPError` becomes an error result.
5. Record the numbers in the full result for provenance (section 8.5). For `write_file` and
   `edit_file`, record the path, the content and its SHA-256.
6. Emit a `tool` event (section 8.1).
7. Clip the result to 20,000 characters, keeping head and tail, and append the minutes left.

### 6.3 Task MCP

At intake the driver opens a `taskbridge.MCPClient` for each server in `session.mcp_servers`
and lists its tools. A server that fails is skipped with a `policy` event. Tool names become
`<server>__<tool>`, cleaned to `[A-Za-z0-9_-]`. If all schemas fit in 40,000 characters, each
tool is its own row (direct mode). Otherwise the worker's system prompt lists the names by
server, and `mcp_find` returns up to 8 matching tools' descriptions and schemas, scored as in
custom-openai, while `mcp_call` runs one. Results are formatted as custom-openai's
`MCPServer.call` does: text parts joined, other parts summarised, `error: ` prefixed when
`isError` is set. The code is adapted from custom-openai (Apache-2.0, Google) and credited in
`NOTICE`. The chosen mode is a `policy` event with the tool count and schema size.

## 7. Container side

### 7.1 State directory

```text
/tmp/ple-harness/          or $HOME/.ple-harness/ when /tmp is not writable
  helper.py                written at intake
  index.json  index.md     the inventory, and the part the model reads
  ledger.json              written by the worker in the plan phase
  checks/                  suggested place for the worker's check scripts
  gate.json                the last gate result
```

Nothing here is a deliverable, and the driver never writes under the working directory except
at finalize (section 4.2, step 6).

### 7.2 `helper.py`

One file, standard library only, Python 3.8 syntax, typed for `mypy --strict`. Each subcommand
prints one line of JSON and exits 0, or 1 for a failed gate, or 2 for bad input.

| Command | Writes | Prints |
|---|---|---|
| `intake <workdir> <state>` | `index.json`, `index.md` | file count, bytes, families, Python version |
| `gate <state> [--waivers] [--validate]` | `gate.json` (not with `--validate`) | pass, failed IDs, missing paths, ledger errors, failing output tails (8,000 characters in all) |
| `procs <mark>` | nothing | PIDs stopped |

### 7.3 Index

`index.json` holds every regular file under the working directory, skipping `.git`,
`node_modules`, `__pycache__` and virtual environments, up to 20,000 files. For each file it
records the path, bytes, extension, a kind from the extension and the first bytes (text,
document, spreadsheet, drawing, model, image, archive, other), and the modification time.

Revision families group files whose names differ only in a revision mark: `rev A`, `R2`, `v3`,
a date such as `2026-05-01`, or the words draft, final, old or superseded. The newest member
is marked by revision letter or number, then date, then modification time; the others are
marked "possibly superseded". This is a hint for the model, never a decision.

`index.md` is what the model reads, capped at 8,000 characters: a one-line total, the
revision families, the candidate deliverable paths the driver passes in (each marked as
existing or missing), then the files (relative path, bytes, kind) until the cap, and a count
of the rest.

### 7.4 Constraint ledger

```json
{
  "deliverables": [
    {"path": "/app/output/calculations.md", "format": "md", "what": "calculation package"}
  ],
  "constraints": [
    {"id": "H1", "kind": "hard", "text": "Feeder voltage drop at most 3 percent",
     "source": {"file": "specs/electrical.pdf", "page": 12},
     "check": "python3 /tmp/ple-harness/checks/h1.py"},
    {"id": "O1", "kind": "objective", "text": "Lowest material cost",
     "source": {"file": "brief.md", "page": null}}
  ]
}
```

The example is synthetic. Validation rules:

- IDs match `[A-Za-z0-9_.-]{1,40}` and are unique.
- `kind` is `hard`, `soft` or `objective`. A hard constraint needs a `check`; soft constraints
  may have one.
- A `check` is a shell command run in the working directory. It should compute from the
  deliverables, not restate a number; the verifier reviews that.
- A deliverable `path` is absolute or relative to the working directory, and its `format` comes
  from the extension when it is missing.
- `waiver` is optional text of at most 300 characters. It stays in the container and never
  reaches the trace.

### 7.5 Gate

The gate passes when every declared deliverable exists, is non-empty and parses as its format,
and every hard constraint's check exits 0. Without `--waivers`, a waived check still runs and
counts. A check runs with a timeout of 120 seconds. Format checks:

| Format | Check |
|---|---|
| md, txt, html, py, yaml, yml | Non-empty UTF-8; `.py` must also compile |
| json | Parses |
| csv | Parses with at least one row |
| xml | Parses (ElementTree) |
| docx, xlsx, pptx | A zip with `[Content_Types].xml` and its main part |
| pdf | Starts with `%PDF-` and contains `%%EOF` |
| ifc | Starts with `ISO-10303-21;` |
| anything else | Exists and is non-empty |

`gate.json` records, for each deliverable, its path, bytes, SHA-256, whether it parsed and why
not; and for each check, its ID, exit code, whether it was waived, seconds taken and the last
2,000 characters of its output.

## 8. Decision trace

### 8.1 Events

Integrity spec section 8, with two amendments (ADR-0007): a `paths` field, and `exit` on tool
events.

| Field | Content |
|---|---|
| `t` | Seconds since the task message, one decimal |
| `phase` | `intake`, `plan`, `draft`, `work`, `gate`, `verify`, `fix`, `finalize` |
| `kind` | `tool`, `check`, `policy`, `skill`, `stop` |
| `choice` | A name without spaces, at most 80 characters (`bash`, `mcp_call:apps__secret_word`, `H3:fail`) |
| `reason` | A filled template, at most 200 characters, one line; `""` for tool events |
| `refs` | Call IDs (`c41`) |
| `paths` | Paths the harness has seen (index, tool arguments, ledger), at most 255 characters each |
| `exit` | The real exit code, on `check` events and on `bash` tool events |
| `numbers` | On provenance `check` events: `{value, unit, source_call}`, `source_call` null when untraced |

Where each kind comes from:

- `tool`: every tool call, from the call path.
- `check`: each gate check (choice `<ID>:pass`, `<ID>:fail` or `<ID>:waived`), each deliverable
  format check, and each provenance result.
- `policy`: the clock at start, the MCP mode, a skipped phase, a re-prompt, a phase exception.
- `skill`: reserved for Phase 3.
- `stop`: exactly once, at the end (`done` or `cancel`).

```text
TRACE {"t":0.4,"phase":"intake","kind":"policy","choice":"mcp:catalog","reason":"tools 412 schema_chars 380112 over 40000","refs":[]}
TRACE {"t":812.4,"phase":"work","kind":"tool","choice":"bash","reason":"","refs":["c41"],"exit":0}
TRACE {"t":3020.1,"phase":"gate","kind":"check","choice":"H3:fail","reason":"check exited non-zero","refs":[],"exit":1}
TRACE {"t":3021.0,"phase":"gate","kind":"check","choice":"provenance","reason":"traced 41 untraced 2","refs":[],"paths":["/app/output/calculations.md"],"numbers":[{"value":"412.7","unit":"kN","source_call":"c33"},{"value":"18","unit":"mm","source_call":null}]}
```

### 8.2 Content rule (R22)

- `reason` is built only from templates in `harness/trace.py`. Template text is a constant;
  slots take integers, floats, or strings matching `[A-Za-z0-9_.:/@+-]{1,80}`.
- The emitter rejects an event whose `reason` is over 200 characters or holds a newline, whose
  slot has a space, whose `choice` breaks its pattern, or whose `paths` hold a path the harness
  has not seen. A rejected event is replaced by a `policy` event, `trace:rejected`.
- Only `harness/trace.py` calls `session.log`; a unit test scans `harness/` to keep it so.
  Status lines, such as a model call being retried, are `policy` events built from templates.
- A number's `unit` may hold unit symbols (`%`, `°`, `·`, `µ`, `Ω`), at most 12 characters.
- A provenance event is split so that each carries at most 200 numbers, which keeps a frame
  well under taskbridge's 20,000-character `log` limit.

### 8.3 Transport

Each event is one `log` frame: `TRACE ` followed by compact JSON. The kit writes it into the
protocol transcript as `harness: TRACE {...}`. A build-time script used by
experiment-runner (`scripts/extract_trace.py`) extracts the lines into
`runs/<run_id>/trace.jsonl`. The harness never writes `runs/` and never writes the trace into
the task container.

### 8.4 What stays out of `log`

The model's text, plans and verdicts, tool arguments, tool output, file contents, the ledger's
text and waivers, and exception messages. Exception types are allowed. Failure analysis uses
the trace and the kit's own transcript of requests.

### 8.5 Provenance (R08, R41)

- **Source store.** The call path parses every number in the full output of each tool result,
  and in the instruction (source `task`). It keeps a value and the first call ID that showed it,
  up to 500,000 numbers.
- **Model-typed deliverables.** A deliverable counts when the model wrote it through
  `write_file` or `edit_file` and its current SHA-256 in `gate.json` equals the hash of that
  write. Its numbers are read from the content the harness sent, not from the container. A
  file written or changed by a script counts as the script's, and is not checked.
- **Load-bearing numbers.** A number with a decimal point, or a unit after it, or an integer of
  10 or more. A number inside a date, a time, a dotted section number (`3.2.1`), or attached to
  letters, underscores or slashes (identifiers, paths, `R2`) does not count. The unit is the
  token after it, starting with a letter, `%`, `°` or `µ`, at most 10 characters.
- **Matching.** A number written with `k` decimals matches a source value within half a unit of
  its last digit (`412` matches 412.3). Signs are ignored. A percentage also matches the source
  value times 100. The store is sorted once per gate run and searched with `bisect`.
- **Output.** One provenance `check` event per checked deliverable. The untraced numbers, at
  most 30 per file with their line numbers, go into the fix prompt and to the verifier: "Each
  of these numbers matches no tool output. Recompute it with a tool, or remove it if no tool or
  file supports it. A label, a citation or a count may stay." The harness never edits a
  deliverable.

## 9. Rules register gaps

The lead changes `docs/rules.md` when the build merges. The build tags each enforcer with its
rule ID.

| Rule | Design element | Enforcer | Proposed status |
|---|---|---|---|
| R08 | Provenance (8.5) and untraced numbers in the fix prompt | `tests/unit/test_provenance.py`, `tests/replay/test_planted_number.py` | auto (script-typed constants stay with the verifier and fair-play review item 6) |
| R09 | Driver (4.2 to 4.4): `done` always, cancel handled, re-prompt and final-message fallback | `tests/protocol/test_serve.py` | auto |
| R22 | Template-only reasons, `trace:rejected`, only `trace.py` logs (8.2, 8.4) | `tests/unit/test_trace.py` | auto |
| R33 | `retry()` in the loop (5) | `tests/unit/test_loop.py` | auto for the loop; an Option A adapter needs its own evidence |
| R41 | Every tool call and the stop traced (8.1); untraced numbers flagged (8.5) | `tests/protocol/test_serve.py`, `tests/unit/test_provenance.py` | auto |

## 10. Testing

- **Unit** (`tests/unit/`): `test_clock.py` (thresholds, the reserve clamp, untimed tasks,
  exec clamp); `test_trace.py` (schema, templates, a planted file excerpt in a slot is
  rejected, an over-long reason is rejected, only `trace.py` calls `.log(`); `test_provenance.py`
  (extraction, filters, rounding, percent, untraced lists); `test_tools.py` (call IDs, clipping,
  error results, write hashes); `test_mcp.py` (direct and catalog modes against a fake server,
  `mcp_find` scoring); `test_loop.py` (`retry`: a 400 is never retried unchanged); and
  `test_helper.py` (runs `helper.py` on temporary folders, parses it as Python 3.8, runs each
  format check, stops only marked processes); `test_driver.py` (candidate paths, the final
  message, the verdict); and `test_extract_trace.py` (the build-time extractor).
- **Protocol** (`tests/protocol/`): a fake evaluator speaks the WebSocket protocol, runs `exec`
  with `bash -c` in a temporary folder, serves `read_file`, `write_file` and `http` (a fake MCP
  server), and can send `cancel`. A scripted runtime replaces the model. Scenarios:
  - a normal run ends in `done`, with one `tool` event per call and one `stop` event;
  - a cancel mid-step gets `done` within 3 seconds, with a non-empty final message;
  - an exception in every phase still ends in `done` and never `error`;
  - a deliverable missing after the draft gets one re-prompt;
  - a missing `.md` deliverable at finalize receives the worker's last summary;
  - catalog-mode MCP calls reach the fake server through `http`;
  - no request goes out after cancel. (taskbridge validates every frame before it sends it.)
- **Replay** (`tests/replay/`): a synthetic, labelled fixture under `tests/fixtures/synthetic/`
  with tool outputs and a deliverable holding one planted number; the planted number, and only
  it, is flagged.
- **Kit** (on the VM, by experiment-runner): `make kit-check` passes `smoke` and `mcp`.
  Its cost estimate is stated before the run, as every paid run requires (ple-experiment-ledger).
- **Ledger.** The core replaces plan-verify, so before it merges into `main` a tuning-task run
  must show no score loss against the Phase 1 baseline (R11).

## 11. Ceilings

Each is marked with a `ponytail:` comment where it lives in code.

- A constant the model types into a script is attributed to the script; only the verifier,
  reading the script, can catch it.
- A deliverable typed through a shell heredoc counts as script-written.
- Unit conversions are not matched: a value converted by a tool and printed matches; one
  converted in the model's head is flagged.
- The source store keeps 500,000 numbers; later ones are dropped.
- The index lists 20,000 files at most; the rest are counted, not listed.
- YAML deliverables are checked as UTF-8 text only (no YAML parser in the standard library).
- Revision families come from name patterns only; documents that state their revision only
  inside are not grouped.
- The bash fallback for a container with no `python3` has no families, no gate and no
  provenance; deliverables are checked only for existence and size.
- `edit_file` keeps a file model-typed only if the model wrote it with `write_file` first; an
  edit to a script's file leaves its numbers to the verifier.
- A process started with `env -i` loses the cleanup marker and is not stopped.
- `taskbridge.py` (kit code) prints exception messages to standard error, which the kit keeps
  as `serve.log`.

## 12. Open questions

- **Python in task containers.** Unknown until the dataset opens. The fallback covers its
  absence; the first dev runs will show how often it is needed.
- **The Option A spike** (section 5 checklist). The `ws/eval` desk check runs now.
- **Whether `log` frames count as "logging" under the kit's rule.** This design assumes they do
  and keeps task text out of them.

## Appendix A. Brainstorm record

Claude asked each question and took its recommended option as the ruling. Every ruling is a
decision line dated 2026-12-04.

| Question | Options | Ruling |
|---|---|---|
| One spec or several? | One for the core; one per part | One; the parts share the call path and trace |
| Where does task control live? | Shared driver with a `start`/`ask` seam; runtime owns the task; build both | Shared driver (ADR-0004) |
| Conversation shape? | One worker plus a fresh verifier; separate planner, worker and verifier | One worker plus a fresh verifier |
| Which runtime until the spike? | Plan-verify loop moved; none; a new loop | The plan-verify loop, moved |
| Time shares? | Brief 3.1 shares with a clamped reserve; fixed minutes | Shares: 10%, 20%, 25% left; reserve 5% in 240-900 s |
| How are tools offered? | One table, wrapped per runtime; a stdio MCP server for both; per runtime | One table (ADR-0005) |
| Task MCP? | custom-openai's direct or catalog mode; always catalog; runtime-native MCP | custom-openai's modes, in the table |
| Where do harness files live in the container? | `/tmp/ple-harness`; under the working directory | `/tmp/ple-harness` (ADR-0006) |
| How does intake run? | A tested container script; model-written scripts; serve-side reads | One stdlib script, Python 3.8 syntax |
| Ledger format? | JSON; Markdown table; JSON lines | JSON with `deliverables` and `constraints` |
| When does a waiver count? | After the work phase; always | After the work phase |
| Early draft? | Model draft plus re-prompt; driver stubs for every format; model only | Model draft, re-prompt, text fallback at finalize |
| What may `log` carry? | Trace and templated status only; anything; a verbose dev mode | Trace and templated status only (ADR-0007) |
| How is a number's source found? | Matching tool outputs; model annotations; both | Matching, on model-typed deliverables |
| Where does `trace.jsonl` come from? | Extracted at build time from the kit transcript; written by the harness | Extracted by experiment-runner |
| Who changes `docs/rules.md`? | The lead at merge; this session | The lead at merge |
