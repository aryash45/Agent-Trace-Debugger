"""Hierarchical trace graph builder."""

from __future__ import annotations

from agent_trace_debugger.graph.models import TraceGraph, TraceNode
from agent_trace_debugger.models.span import Span


def build_trace_graph(spans: list[Span]) -> TraceGraph:
    """Build a hierarchical TraceGraph from a flat list of spans.

    Validates that:
    - All span IDs are unique.
    - All referenced parent IDs exist.
    - No self-parent or multi-node circular relationships exist.
    """
    node_map: dict[str, TraceNode] = {}

    for span in spans:
        if span.id in node_map:
            raise ValueError(f"Duplicate span ID: {span.id}")
        node_map[span.id] = TraceNode(span=span, children=[])

    roots: list[TraceNode] = []

    for span in spans:
        node = node_map[span.id]

        if span.parent_id is None:
            roots.append(node)
            continue

        parent = node_map.get(span.parent_id)
        if parent is None:
            raise ValueError(
                f'Missing parent "{span.parent_id}" for span "{span.id}"'
            )

        parent.children.append(node)

    visited: set[str] = set()
    active: set[str] = set()

    def detect_cycles(node: TraceNode) -> None:
        node_id = node.span.id

        if node_id in active:
            raise ValueError(
                f'Circular parent relationship detected at span "{node_id}"'
            )

        if node_id in visited:
            return

        active.add(node_id)
        for child in node.children:
            detect_cycles(child)
        active.remove(node_id)
        visited.add(node_id)

    for node in node_map.values():
        detect_cycles(node)

    return TraceGraph(roots=roots)
