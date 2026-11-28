"""Failure detection across a trace graph."""

from __future__ import annotations

from agent_trace_debugger.graph.models import TraceGraph, TraceNode


def detect_failures(graph: TraceGraph) -> list[TraceNode]:
    """Traverse the trace graph and return all nodes whose span state is "error".

    Preserves depth-first pre-order traversal across all root nodes.
    """
    failures: list[TraceNode] = []

    def traverse(node: TraceNode) -> None:
        if node.span.state == "error":
            failures.append(node)

        for child in node.children:
            traverse(child)

    for root in graph.roots:
        traverse(root)

    return failures
