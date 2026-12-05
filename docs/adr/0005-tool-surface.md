# ADR-0005: One tool table for both runtimes, and task MCP through it

- Status: accepted (Hari approved the Phase 2 spec on 2026-12-05)
- Date: 2026-12-04

## Context

The model acts on the task container only through the serve protocol. In Phase 0b the harness
had no MCP client: `make kit-check`'s `mcp` stage saw 0 `http` requests and no deliverable.
`taskbridge.py` already holds an `MCPClient`, and the kit's custom-openai sample, which passed
the same stage, offers task tools directly when their schemas are small and through a
names-only catalog with `mcp_find` and `mcp_call` when they are large. A task catalog can hold
hundreds of tools (about 500 KB). The decision trace (ADR-0007) needs every tool call.

## Decision

1. One tool table in `harness/tools.py`: each row is a name, a JSON schema and an async
   function. The loop offers the rows as function tools; an Agent SDK runtime would offer the
   same rows as in-process MCP tools.
2. Every call goes through one path that assigns a call ID, clamps time to the phase deadline,
   clips the output, records numbers for provenance and emits a trace event.
3. Task MCP servers are reached only through the table (`harness/mcp.py`): direct tools when all
   schemas fit in 40,000 characters, otherwise a names-only catalog in the system prompt plus
   `mcp_find` and `mcp_call`. The code adapts custom-openai's, credited in `NOTICE`.

## Alternatives considered

- A stdio MCP server process for both runtimes, like the agy-gemini sample's `task_mcp.py`:
  kept as the fallback if Option A must be the bare CLI, but rejected as the default because
  trace events would cross a process boundary.
- Passing the relay's MCP URLs to the runtime's native MCP support (Claude Code's tool search):
  rejected because those calls would bypass the trace and the provenance store.
- Always `mcp_find` and `mcp_call`: rejected for small catalogs, where direct tools cost one
  call less per use.

## Consequences

- A runtime that cannot turn off its built-in file, shell and web tools cannot be used: those
  act on the serve container, and web tools break R05.
- The 40,000-character threshold is a cost policy to tune later.

## Evidence

None: a design decision before any Phase 2 run. The custom-openai sample passed the kit's `mcp`
stage in Phase 0b (`docs/handover/eval.md`).
