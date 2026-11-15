# Agent Trace Debugger

A TypeScript implementation of an AIFS Agent Trace Debugger.

## Stage 1 — Read a JSONL Trace

Parses a JSONL (JSON Lines) agent trace file into typed `Span` objects.

### Features
- Accepts JSONL input as a string
- Handles both `\n` and `\r\n` line endings
- Ignores blank/whitespace-only lines
- Preserves physical line numbers for accurate error reporting
- Validates each span's shape at runtime (not just via TypeScript types)
- Throws descriptive errors identifying the exact physical line number

### Span shape

```ts
type ExecutionState = "ok" | "error";

type Span = {
  id: string;       // non-empty string
  name: string;     // non-empty string
  start: number;    // finite number
  end: number;      // finite number (start === end is valid)
  tokens: number;   // finite, non-negative number
  state: ExecutionState;
};
```

### Usage

```ts
import { parseTrace } from "./src/main.js";

const spans = parseTrace(myJsonlString);
```

### Running tests

```bash
npm test
```

### Type checking

```bash
npx tsc --noEmit
```

## Project structure

```
src/
  main.ts         # parseTrace() + isValidSpan()
  main.test.ts    # Stage 1 tests (node:test)
  types.ts        # Span and ExecutionState types
package.json
tsconfig.json
```
