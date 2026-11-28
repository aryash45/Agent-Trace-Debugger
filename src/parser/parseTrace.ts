import type { Span } from "../models/types.js";

function isValidSpan(value: unknown): value is Span {
    if (typeof value !== "object" || value === null) {
        return false;
    }
    const span = value as Record<string, unknown>;


    if (typeof span.id !== "string" || span.id.length === 0) {
        return false;
    }


    // parentId is optional, but must be a non-empty string if provided
    if (
        "parentId" in span &&
        (typeof span.parentId !== "string" || span.parentId.length === 0)
    ) {
        return false;
    }

    // name must be a non-empty string
    if (typeof span.name !== "string" || span.name.length === 0) {
        return false;
    }

    // start must be a finite number
    if (typeof span.start !== "number" || !Number.isFinite(span.start)) {
        return false;
    }

    // end must be a finite number
    if (typeof span.end !== "number" || !Number.isFinite(span.end)) {
        return false;
    }

    // tokens must be a finite, non-negative number
    if (typeof span.tokens !== "number" || !Number.isFinite(span.tokens) || span.tokens < 0) {
        return false;
    }

    // state must be exactly "ok" or "error" (runtime check, not just TypeScript)
    if (span.state !== "ok" && span.state !== "error") {
        return false;
    }

    return true;
}

export function parseTrace(input: string): Span[] {
    const lines = input.split(/\r?\n/);
    const spans: Span[] = [];

    for (let i = 0; i < lines.length; i++) {
        const line = lines[i];

        // Skip blank / whitespace-only lines.
        // i still increments, so physical line numbers are preserved.
        if (!line || line.trim() === "") {
            continue;
        }

        // Parse first, then validate — two distinct error cases.
        let parsed: unknown;
        try {
            parsed = JSON.parse(line);
        } catch {
            throw new Error(`Malformed JSON on line ${i + 1}`);
        }

        if (!isValidSpan(parsed)) {
            throw new Error(`Invalid span on line ${i + 1}`);
        }

        spans.push(parsed);
    }

    return spans;
}
