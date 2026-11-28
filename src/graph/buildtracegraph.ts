
import type { Span } from "../models/types.js";

export type TraceNode = {
    span: Span;
    children: TraceNode[];
};

export type TraceGraph = {
    roots: TraceNode[];
};

export function buildTraceGraph(spans: Span[]): TraceGraph {
    const nodeMap = new Map<string, TraceNode>();

    // Step 1: Create a node for every span.
    for (const span of spans) {
        if (nodeMap.has(span.id)) {
            throw new Error(`Duplicate span ID: ${span.id}`);
        }

        nodeMap.set(span.id, {
            span,
            children: [],
        });
    }

    const roots: TraceNode[] = [];

    // Step 2: Connect children to their parents.
    for (const span of spans) {
        const node = nodeMap.get(span.id)!;

        if (span.parentId === undefined) {
            roots.push(node);
            continue;
        }

        const parent = nodeMap.get(span.parentId);

        if (!parent) {
            throw new Error(
                `Missing parent "${span.parentId}" for span "${span.id}"`
            );
        }

        parent.children.push(node);
    }

    return { roots };
}
