
import { test } from "node:test";
import assert from "node:assert/strict";
import { buildTraceGraph } from "./buildtracegraph.js";
import type { Span } from "../models/types.js";

const spans: Span[] = [
    {
        id: "agent",
        name: "AI Agent",
        start: 0,
        end: 5,
        tokens: 500,
        state: "ok",
    },
    {
        id: "search",
        parentId: "agent",
        name: "Web Search",
        start: 1,
        end: 2,
        tokens: 100,
        state: "ok",
    },
    {
        id: "llm",
        parentId: "agent",
        name: "LLM Call",
        start: 2,
        end: 4,
        tokens: 300,
        state: "ok",
    },
];

test("builds a graph with the correct root", () => {
    const graph = buildTraceGraph(spans);

    assert.equal(graph.roots.length, 1);
    assert.equal(graph.roots[0]?.span.id, "agent");
});

test("connects children to their parent", () => {
    const graph = buildTraceGraph(spans);

    assert.equal(graph.roots[0]?.children.length, 2);
});

test("throws an error for duplicate span IDs", () => {
    const duplicate = [...spans, { ...spans[0]! }];

    assert.throws(
        () => buildTraceGraph(duplicate),
        /Duplicate span ID/
    );
});

test("throws an error for missing parent", () => {
    const invalid = [
        ...spans,
        {
            ...spans[1]!,
            id: "orphan",
            parentId: "unknown",
        },
    ];

    assert.throws(
        () => buildTraceGraph(invalid),
        /Missing parent/
    );
});

test("throws an error when a span is its own parent", () => {
    const invalid: Span[] = [
        {
            id: "A",
            parentId: "A",
            name: "Agent",
            start: 0,
            end: 5,
            tokens: 100,
            state: "ok",
        },
    ];

    assert.throws(
        () => buildTraceGraph(invalid),
        /Circular parent relationship/
    );
});

test("throws an error for a two-span circular relationship", () => {
    const invalid: Span[] = [
        {
            id: "A",
            parentId: "B",
            name: "Agent A",
            start: 0,
            end: 2,
            tokens: 100,
            state: "ok",
        },
        {
            id: "B",
            parentId: "A",
            name: "Agent B",
            start: 1,
            end: 3,
            tokens: 100,
            state: "ok",
        },
    ];

    assert.throws(
        () => buildTraceGraph(invalid),
        /Circular parent relationship/
    );
});

test("detects circular relationships without root spans", () => {
    const invalid: Span[] = [
        {
            id: "A",
            parentId: "B",
            name: "Agent A",
            start: 0,
            end: 2,
            tokens: 100,
            state: "ok",
        },
        {
            id: "B",
            parentId: "C",
            name: "Agent B",
            start: 1,
            end: 3,
            tokens: 100,
            state: "ok",
        },
        {
            id: "C",
            parentId: "A",
            name: "Agent C",
            start: 2,
            end: 4,
            tokens: 100,
            state: "ok",
        },
    ];

    assert.throws(
        () => buildTraceGraph(invalid),
        /Circular parent relationship/
    );
});

