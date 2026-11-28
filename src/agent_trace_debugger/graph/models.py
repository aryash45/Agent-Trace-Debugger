"""Data structures for hierarchical trace graphs."""

from __future__ import annotations

from dataclasses import dataclass, field

from agent_trace_debugger.models.span import Span


@dataclass
class TraceNode:
    """A node in the execution trace tree."""

    span: Span
    children: list[TraceNode] = field(default_factory=list)


@dataclass
class TraceGraph:
    """Hierarchical representation of an agent execution trace."""

    roots: list[TraceNode]
