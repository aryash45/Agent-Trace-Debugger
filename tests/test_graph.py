"""Tests for hierarchical trace graph construction."""

import pytest

from agent_trace_debugger import Span, build_trace_graph


def make_sample_spans() -> list[Span]:
    return [
        Span(
            id="agent",
            name="AI Agent",
            start=0,
            end=5,
            tokens=500,
            state="ok",
        ),
        Span(
            id="search",
            parent_id="agent",
            name="Web Search",
            start=1,
            end=2,
            tokens=100,
            state="ok",
        ),
        Span(
            id="llm",
            parent_id="agent",
            name="LLM Call",
            start=2,
            end=4,
            tokens=300,
            state="ok",
        ),
    ]


def test_builds_graph_with_correct_root() -> None:
    graph = build_trace_graph(make_sample_spans())
    assert len(graph.roots) == 1
    assert graph.roots[0].span.id == "agent"


def test_supports_multiple_roots() -> None:
    spans = [
        Span(id="root-1", name="Root 1", start=0, end=2, tokens=10, state="ok"),
        Span(id="root-2", name="Root 2", start=3, end=5, tokens=20, state="ok"),
        Span(id="child-1", parent_id="root-1", name="Child 1", start=1, end=2, tokens=5, state="ok"),
    ]
    graph = build_trace_graph(spans)
    assert len(graph.roots) == 2
    assert [root.span.id for root in graph.roots] == ["root-1", "root-2"]
    assert len(graph.roots[0].children) == 1
    assert graph.roots[0].children[0].span.id == "child-1"


def test_connects_children_to_their_parent() -> None:
    graph = build_trace_graph(make_sample_spans())
    assert len(graph.roots[0].children) == 2
    assert [child.span.id for child in graph.roots[0].children] == ["search", "llm"]


def test_throws_error_for_duplicate_span_ids() -> None:
    spans = make_sample_spans()
    duplicate = [*spans, spans[0].model_copy()]
    with pytest.raises(ValueError, match="Duplicate span ID"):
        build_trace_graph(duplicate)


def test_throws_error_for_missing_parent() -> None:
    spans = make_sample_spans()
    invalid = [
        *spans,
        Span(
            id="orphan",
            parent_id="unknown",
            name="Orphan",
            start=1,
            end=2,
            tokens=50,
            state="ok",
        ),
    ]
    with pytest.raises(ValueError, match="Missing parent"):
        build_trace_graph(invalid)


def test_throws_error_for_self_parent() -> None:
    invalid = [
        Span(
            id="A",
            parent_id="A",
            name="Agent",
            start=0,
            end=5,
            tokens=100,
            state="ok",
        )
    ]
    with pytest.raises(ValueError, match="Circular parent relationship"):
        build_trace_graph(invalid)


def test_throws_error_for_two_span_cycle() -> None:
    invalid = [
        Span(id="A", parent_id="B", name="Agent A", start=0, end=2, tokens=100, state="ok"),
        Span(id="B", parent_id="A", name="Agent B", start=1, end=3, tokens=100, state="ok"),
    ]
    with pytest.raises(ValueError, match="Circular parent relationship"):
        build_trace_graph(invalid)


def test_detects_circular_relationships_without_roots() -> None:
    invalid = [
        Span(id="A", parent_id="B", name="Agent A", start=0, end=2, tokens=100, state="ok"),
        Span(id="B", parent_id="C", name="Agent B", start=1, end=3, tokens=100, state="ok"),
        Span(id="C", parent_id="A", name="Agent C", start=2, end=4, tokens=100, state="ok"),
    ]
    with pytest.raises(ValueError, match="Circular parent relationship"):
        build_trace_graph(invalid)
