
from dataclasses import dataclass

from agent_trace_debugger.graph.models import TraceNode
from agent_trace_debugger.analysis.failures import detect_failures
from agent_trace_debugger.graph.models import TraceGraph


@dataclass
class RootCauseResult:
    likely_root_causes: list[TraceNode]
    related_failures: list[TraceNode]


def analyze_root_causes(graph: TraceGraph) -> RootCauseResult:
    """
    Identify likely originating failures using graph structure.

    A failed node is considered a likely originating failure
    when none of its descendants are also failed.

    This is a heuristic, not proof of causation.
    """
    failures = detect_failures(graph)
    failure_ids = {node.span.id for node in failures}

    likely_root_causes = []
    related_failures = []

    def has_failed_descendant(node: TraceNode) -> bool:
        for child in node.children:
            if child.span.id in failure_ids:
                return True

            if has_failed_descendant(child):
                return True

        return False

    for failure in failures:
        if has_failed_descendant(failure):
            related_failures.append(failure)
        else:
            likely_root_causes.append(failure)

    return RootCauseResult(
        likely_root_causes=likely_root_causes,
        related_failures=related_failures,
    )

