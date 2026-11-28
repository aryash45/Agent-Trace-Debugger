 
from agent_trace_debugger.graph.builder import build_trace_graph
from agent_trace_debugger.analysis.root_cause import analyze_root_causes
from agent_trace_debugger.models.span import Span


def make_span(
    id: str,
    name: str,
    state: str,
    parent_id: str | None = None,
) -> Span:
    span_data = {
        "id": id,
        "name": name,
        "start": 0,
        "end": 5,
        "tokens": 100,
        "state": state,
    }

    if parent_id is not None:
        span_data["parent_id"] = parent_id

    return Span(**span_data)


def test_identifies_likely_originating_failure():
    spans = [
        make_span("agent", "AI Agent", "error"),
        make_span("search", "Web Search", "error", "agent"),
        make_span("api", "API Request", "error", "search"),
    ]

    graph = build_trace_graph(spans)
    result = analyze_root_causes(graph)

    assert [node.span.id for node in result.likely_root_causes] == ["api"]


def test_identifies_related_failures():
    spans = [
        make_span("agent", "AI Agent", "error"),
        make_span("search", "Web Search", "error", "agent"),
        make_span("api", "API Request", "error", "search"),
    ]

    graph = build_trace_graph(spans)
    result = analyze_root_causes(graph)

    assert {
        node.span.id for node in result.related_failures
    } == {"agent", "search"}


def test_returns_no_root_causes_when_no_failures():
    spans = [
        make_span("agent", "AI Agent", "ok"),
        make_span("search", "Web Search", "ok", "agent"),
    ]

    graph = build_trace_graph(spans)
    result = analyze_root_causes(graph)

    assert result.likely_root_causes == []
    assert result.related_failures == []


def test_supports_multiple_independent_failures():
    spans = [
        make_span("agent", "AI Agent", "ok"),
        make_span("search", "Web Search", "error", "agent"),
        make_span("database", "Database", "error", "agent"),
    ]

    graph = build_trace_graph(spans)
    result = analyze_root_causes(graph)

    assert {
        node.span.id for node in result.likely_root_causes
    } == {"search", "database"}
