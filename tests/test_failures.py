"""Tests for failure detection."""

from agent_trace_debugger import Span, build_trace_graph, detect_failures


def make_spans_with_failed_child() -> list[Span]:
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
            state="error",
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


def test_detects_failed_child_operation() -> None:
    graph = build_trace_graph(make_spans_with_failed_child())
    failures = detect_failures(graph)

    assert len(failures) == 1
    assert failures[0].span.id == "search"


def test_returns_no_failures_when_all_operations_succeed() -> None:
    successful = [
        span.model_copy(update={"state": "ok"})
        for span in make_spans_with_failed_child()
    ]
    graph = build_trace_graph(successful)
    failures = detect_failures(graph)

    assert len(failures) == 0


def test_detects_failed_root_operation() -> None:
    spans = [make_spans_with_failed_child()[0].model_copy(update={"state": "error"})]
    graph = build_trace_graph(spans)
    failures = detect_failures(graph)

    assert len(failures) == 1
    assert failures[0].span.id == "agent"


def test_detects_multiple_failed_operations_in_traversal_order() -> None:
    multiple_failures = [
        span.model_copy(update={"state": "error"})
        for span in make_spans_with_failed_child()
    ]
    graph = build_trace_graph(multiple_failures)
    failures = detect_failures(graph)

    assert len(failures) == 3
    assert [node.span.id for node in failures] == ["agent", "search", "llm"]
