export type ExecutionState = "ok" | "error";

export type Span = {
    id: string;
    name: string;
    start: number;
    end: number;
    tokens: number;
    state: ExecutionState;
};

export type span = Span;

