"""JSONL trace parser."""

from __future__ import annotations

import json
import re

from pydantic import ValidationError

from agent_trace_debugger.models.span import Span


def parse_trace(input_text: str) -> list[Span]:
    """Parse a JSONL trace string into a list of validated Span objects.

    Blank and whitespace-only lines are ignored while preserving physical
    1-based line numbers for error reporting.
    """
    lines = re.split(r"\r?\n", input_text)
    spans: list[Span] = []

    for index, line in enumerate(lines):
        if line.strip() == "":
            continue

        line_number = index + 1

        try:
            parsed = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Malformed JSON on line {line_number}") from exc

        if not isinstance(parsed, dict):
            raise ValueError(f"Invalid span on line {line_number}")

        try:
            span = Span.model_validate(parsed)
        except ValidationError as exc:
            raise ValueError(f"Invalid span on line {line_number}") from exc

        spans.append(span)

    return spans
