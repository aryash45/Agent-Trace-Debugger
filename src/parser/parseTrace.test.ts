// Stage 1 tests — src/parser/parseTrace.test.ts
// Uses Node.js built-in test runner (no extra dependencies).
// Run with: npm test

import { test } from "node:test";
import assert from "node:assert/strict";
import { parseTrace } from "./parseTrace.js";

// ─── helpers ──────────────────────────────────────────────────────────────────

/** Minimal valid span object (all fields correct). */
const VALID: Record<string, unknown> = {
    id: "span-1",
    name: "root",
    start: 0,
    end: 100,
    tokens: 10,
    state: "ok",
};

/** Serialize one object as a JSONL line. */
function line(obj: Record<string, unknown>): string {
    return JSON.stringify(obj);
}

/** Build a JSONL string from multiple objects, separated by \n. */
function jsonl(...objs: Record<string, unknown>[]): string {
    return objs.map(line).join("\n");
}

/** Override one field in VALID. */
function with_(field: string, value: unknown): Record<string, unknown> {
    return { ...VALID, [field]: value };
}

/** Returns a copy of VALID with one field removed. */
function without(field: string): Record<string, unknown> {
    const copy = { ...VALID };
    delete copy[field];
    return copy;
}

// ─── Task 1: valid span with state "ok" ───────────────────────────────────────

test("valid span with state ok", () => {
    const result = parseTrace(line({ ...VALID, state: "ok" }));
    assert.equal(result.length, 1);
    assert.equal(result[0]?.state, "ok");
});

// ─── Task 2: valid span with state "error" ────────────────────────────────────

test("valid span with state error", () => {
    const result = parseTrace(line({ ...VALID, state: "error" }));
    assert.equal(result.length, 1);
    assert.equal(result[0]?.state, "error");
});

// ─── Task 3: invalid state values ─────────────────────────────────────────────

test("state: 'failed' is invalid", () => {
    assert.throws(
        () => parseTrace(line(with_("state", "failed"))),
        /Invalid span on line 1/
    );
});

test("state: true is invalid", () => {
    assert.throws(
        () => parseTrace(line(with_("state", true))),
        /Invalid span on line 1/
    );
});

test("state: 123 is invalid", () => {
    assert.throws(
        () => parseTrace(line(with_("state", 123))),
        /Invalid span on line 1/
    );
});

test("state: null is invalid", () => {
    assert.throws(
        () => parseTrace(line(with_("state", null))),
        /Invalid span on line 1/
    );
});

test("state: missing is invalid", () => {
    assert.throws(
        () => parseTrace(line(without("state"))),
        /Invalid span on line 1/
    );
});

// ─── Task 4: invalid / missing id ────────────────────────────────────────────

test("id: missing is invalid", () => {
    assert.throws(
        () => parseTrace(line(without("id"))),
        /Invalid span on line 1/
    );
});

test("id: empty string is invalid", () => {
    assert.throws(
        () => parseTrace(line(with_("id", ""))),
        /Invalid span on line 1/
    );
});

test("id: number is invalid", () => {
    assert.throws(
        () => parseTrace(line(with_("id", 42))),
        /Invalid span on line 1/
    );
});

// ─── Task 5: invalid / missing name ──────────────────────────────────────────

test("name: missing is invalid", () => {
    assert.throws(
        () => parseTrace(line(without("name"))),
        /Invalid span on line 1/
    );
});

test("name: empty string is invalid", () => {
    assert.throws(
        () => parseTrace(line(with_("name", ""))),
        /Invalid span on line 1/
    );
});

// ─── Task 6: non-finite start ─────────────────────────────────────────────────

test("start: Infinity is invalid", () => {
    // JSON.stringify turns Infinity to null, so construct the line manually.
    assert.throws(
        () => parseTrace('{"id":"a","name":"n","start":null,"end":1,"tokens":1,"state":"ok"}'),
        /Invalid span on line 1/
    );
});

test("start: NaN (as null in JSON) is invalid", () => {
    assert.throws(
        () => parseTrace('{"id":"a","name":"n","start":null,"end":1,"tokens":1,"state":"ok"}'),
        /Invalid span on line 1/
    );
});

test("start: string is invalid", () => {
    assert.throws(
        () => parseTrace(line(with_("start", "0"))),
        /Invalid span on line 1/
    );
});

// ─── Task 7: non-finite end ───────────────────────────────────────────────────

test("end: null is invalid", () => {
    assert.throws(
        () => parseTrace('{"id":"a","name":"n","start":0,"end":null,"tokens":1,"state":"ok"}'),
        /Invalid span on line 1/
    );
});

test("end: string is invalid", () => {
    assert.throws(
        () => parseTrace(line(with_("end", "100"))),
        /Invalid span on line 1/
    );
});

// ─── Task 8: negative tokens ──────────────────────────────────────────────────

test("tokens: -1 is invalid", () => {
    assert.throws(
        () => parseTrace(line(with_("tokens", -1))),
        /Invalid span on line 1/
    );
});

test("tokens: 0 is valid (zero is non-negative)", () => {
    const result = parseTrace(line(with_("tokens", 0)));
    assert.equal(result.length, 1);
    assert.equal(result[0]?.tokens, 0);
});

// ─── Task 9: malformed JSON ───────────────────────────────────────────────────

test("malformed JSON throws with correct message", () => {
    assert.throws(
        () => parseTrace("NOT JSON"),
        /Malformed JSON on line 1/
    );
});

test("malformed JSON error is distinct from invalid span error", () => {
    // malformed JSON → "Malformed JSON on line …"
    // valid JSON but bad shape → "Invalid span on line …"
    // They must NOT be confused.
    assert.throws(() => parseTrace("{bad json}"), /Malformed JSON/);
    assert.throws(() => parseTrace('{"id":""}'), /Invalid span/);
});

// ─── Task 10: blank lines are skipped ────────────────────────────────────────

test("blank lines do not produce spans", () => {
    const input = [line(VALID), "   ", "", line({ ...VALID, id: "span-2" })].join("\n");
    const result = parseTrace(input);
    assert.equal(result.length, 2);
});

test("input of only blank lines returns empty array", () => {
    assert.deepEqual(parseTrace("   \n\n  \n"), []);
});

// ─── Task 11: physical line numbering with blank lines ───────────────────────

test("error message reports physical line number, not logical span index", () => {
    // Physical layout:
    //   line 1: valid span
    //   line 2: blank
    //   line 3: blank
    //   line 4: bad JSON  ← error must say "line 4"
    const input = [line(VALID), "", "", "NOT JSON"].join("\n");
    assert.throws(
        () => parseTrace(input),
        /Malformed JSON on line 4/
    );
});

test("invalid span error also uses physical line number", () => {
    // Physical layout:
    //   line 1: blank
    //   line 2: blank
    //   line 3: valid
    //   line 4: blank
    //   line 5: invalid span  ← error must say "line 5"
    const input = ["", "", line(VALID), "", line(with_("state", "bad"))].join("\n");
    assert.throws(
        () => parseTrace(input),
        /Invalid span on line 5/
    );
});

// ─── Task 12: zero-duration span (start === end) ─────────────────────────────

test("zero-duration span (start === end) is valid", () => {
    const result = parseTrace(line({ ...VALID, start: 50, end: 50 }));
    assert.equal(result.length, 1);
    assert.equal(result[0]?.start, 50);
    assert.equal(result[0]?.end, 50);
});

// ─── Bonus: multiple valid spans are all returned ────────────────────────────

test("multiple valid spans are all parsed and returned", () => {
    const input = jsonl(VALID, { ...VALID, id: "span-2" }, { ...VALID, id: "span-3" });
    const result = parseTrace(input);
    assert.equal(result.length, 3);
});

test("CRLF line endings are handled correctly", () => {
    const input = [line(VALID), "", line({ ...VALID, id: "span-2" })].join("\r\n");
    const result = parseTrace(input);
    assert.equal(result.length, 2);
});

// ─── Task 13: parentId validation ────────────────────────────────────────────

test("parentId: missing is valid", () => {
    const result = parseTrace(line(VALID));
    assert.equal(result.length, 1);
});

test("parentId: valid string is accepted", () => {
    const result = parseTrace(
        line({ ...VALID, id: "child", parentId: "root" })
    );

    assert.equal(result[0]?.parentId, "root");
});

test("parentId: number is invalid", () => {
    assert.throws(
        () => parseTrace(line(with_("parentId", 123))),
        /Invalid span on line 1/
    );
});

test("parentId: null is invalid", () => {
    assert.throws(
        () => parseTrace(line(with_("parentId", null))),
        /Invalid span on line 1/
    );
});

test("parentId: empty string is invalid", () => {
    assert.throws(
        () => parseTrace(line(with_("parentId", ""))),
        /Invalid span on line 1/
    );
});
