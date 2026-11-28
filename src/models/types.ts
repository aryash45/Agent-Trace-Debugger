export type ExecutionState = "ok" | "error";

export type Span = {
    id: string;
    parentId?: string;
    name: string;
    start: number;
    end: number;
    tokens: number;
    state: ExecutionState;
};
