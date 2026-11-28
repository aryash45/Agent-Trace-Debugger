# Agent Trace Debugger

A Python library for parsing, validating, graphing, and detecting failures in JSONL AI agent execution traces.

## Overview

AI agent workflows execute nested steps (tool calls, LLM invocations, retrievals) that are commonly logged as flat JSON Lines (JSONL) records. **Agent Trace Debugger** turns raw JSONL trace logs into a validated execution tree and surfaces failed operations.

## Features Currently Implemented

- **JSONL Trace Parser (`parse_trace`)**: Parses JSONL strings into validated `Span` objects, handles `\n` and `\r\n` line endings, skips blank lines, and reports physical 1-based line numbers for malformed JSON or invalid spans.
- **Span Validation (`Span`)**: Validates required fields (`id`, `name`, `start`, `end`, `tokens`, `state`), optional `parentId` (`parent_id` in Python), finite numeric values (rejecting booleans), non-negative token counts, and `"ok"` / `"error"` execution states.
- **Hierarchical Graph Builder (`build_trace_graph`)**: Constructs a `TraceGraph` from flat spans, supporting multiple roots while detecting duplicate IDs, missing parents, self-parent references, and circular parent relationships.
- **Failure Detection (`detect_failures`)**: Traverses the trace graph in depth-first pre-order and returns all `TraceNode` instances whose `state` is `"error"`.

## Installation

Requires Python 3.11 or newer.

```bash
python -m pip install -e .
```

For development (including `pytest`):

```bash
python -m pip install -e ".[dev]"
```

## Usage

```python
from agent_trace_debugger import (
    parse_trace,
    build_trace_graph,
    detect_failures,
)

trace_jsonl = """
{"id":"agent","name":"AI Agent","start":0,"end":5,"tokens":500,"state":"ok"}
{"id":"search","parentId":"agent","name":"Web Search","start":1,"end":2,"tokens":100,"state":"error"}
{"id":"llm","parentId":"agent","name":"LLM Call","start":2,"end":4,"tokens":300,"state":"ok"}
"""

spans = parse_trace(trace_jsonl)
graph = build_trace_graph(spans)
failures = detect_failures(graph)

for node in failures:
    print(f"Failed span: {node.span.id} ({node.span.name})")
```

## Running Tests

```bash
python -m pytest -v
```

## Project Structure

```text
agent-trace-debugger/
├── src/
│   └── agent_trace_debugger/
│       ├── __init__.py
│       ├── models/
│       │   ├── __init__.py
│       │   └── span.py
│       ├── parser/
│       │   ├── __init__.py
│       │   └── trace_parser.py
│       ├── graph/
│       │   ├── __init__.py
│       │   ├── models.py
│       │   └── builder.py
│       └── analysis/
│           ├── __init__.py
│           └── failures.py
├── tests/
│   ├── test_parser.py
│   ├── test_graph.py
│   └── test_failures.py
├── examples/
│   └── sample_trace.jsonl
├── pyproject.toml
├── README.md
└── LICENSE
```

## Current Limitations

- No root-cause analysis (only direct `"error"` span detection is implemented).
- No duration, latency, critical-path, or token analytics yet.
- No CLI or web UI dashboard.
- No framework-specific integrations (e.g., LangChain, CrewAI, LangGraph).
