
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

    //  Create a node for every span.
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

    //  Connect children to their parents.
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

    // Detect circular relationships.
    const visited = new Set<string>();
    const active = new Set<string>();

    function detectCycles(node: TraceNode): void {
        const id = node.span.id;

        if (active.has(id)) {
            throw new Error(
                `Circular parent relationship detected at span "${id}"`
            );
        }

        if (visited.has(id)) {
            return;
        }

        active.add(id);

        for (const child of node.children) {
            detectCycles(child);
        }

        active.delete(id);
        visited.add(id);
    }

    // Check every node, including disconnected cycles.
    for (const node of nodeMap.values()) {
        detectCycles(node);
    }


    return { roots };



}
