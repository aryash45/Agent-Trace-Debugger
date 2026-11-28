"""Tests for JSONL trace parsing and span validation."""

import json
import pytest

from agent_trace_debugger import parse_trace

VALID: dict[str, object] = {
    "id": "span-1",
    "name": "root",
    "start": 0,
    "end": 100,
    "tokens": 10,
    "state": "ok",
}


def line(obj: dict[str, object]) -> str:
    return json.dumps(obj)


def jsonl(*objs: dict[str, object]) -> str:
    return "\n".join(line(obj) for obj in objs)


def with_field(field: str, value: object) -> dict[str, object]:
    return {**VALID, field: value}


def without_field(field: str) -> dict[str, object]:
    copy = dict(VALID)
    del copy[field]
    return copy


# ─── Valid spans & state ─────────────────────────────────────────────────────


def test_valid_span_with_state_ok() -> None:
    result = parse_trace(line({**VALID, "state": "ok"}))
    assert len(result) == 1
    assert result[0].state == "ok"


def test_valid_span_with_state_error() -> None:
    result = parse_trace(line({**VALID, "state": "error"}))
    assert len(result) == 1
    assert result[0].state == "error"


# ─── Invalid state values ────────────────────────────────────────────────────


@pytest.mark.parametrize("bad_state", ["failed", True, 123, None])
def test_invalid_state_values(bad_state: object) -> None:
    with pytest.raises(ValueError, match="Invalid span on line 1"):
        parse_trace(line(with_field("state", bad_state)))


def test_missing_state_is_invalid() -> None:
    with pytest.raises(ValueError, match="Invalid span on line 1"):
        parse_trace(line(without_field("state")))


# ─── Invalid / missing id ────────────────────────────────────────────────────


@pytest.mark.parametrize("bad_id", ["", 42])
def test_invalid_id_values(bad_id: object) -> None:
    with pytest.raises(ValueError, match="Invalid span on line 1"):
        parse_trace(line(with_field("id", bad_id)))


def test_missing_id_is_invalid() -> None:
    with pytest.raises(ValueError, match="Invalid span on line 1"):
        parse_trace(line(without_field("id")))


# ─── Invalid / missing name ──────────────────────────────────────────────────


def test_missing_name_is_invalid() -> None:
    with pytest.raises(ValueError, match="Invalid span on line 1"):
        parse_trace(line(without_field("name")))


def test_empty_name_is_invalid() -> None:
    with pytest.raises(ValueError, match="Invalid span on line 1"):
        parse_trace(line(with_field("name", "")))


# ─── Numeric validation: start, end, tokens ──────────────────────────────────


def test_start_null_is_invalid() -> None:
    with pytest.raises(ValueError, match="Invalid span on line 1"):
        parse_trace('{"id":"a","name":"n","start":null,"end":1,"tokens":1,"state":"ok"}')


def test_start_string_is_invalid() -> None:
    with pytest.raises(ValueError, match="Invalid span on line 1"):
        parse_trace(line(with_field("start", "0")))


def test_start_boolean_is_invalid() -> None:
    with pytest.raises(ValueError, match="Invalid span on line 1"):
        parse_trace(line(with_field("start", True)))


def test_end_null_is_invalid() -> None:
    with pytest.raises(ValueError, match="Invalid span on line 1"):
        parse_trace('{"id":"a","name":"n","start":0,"end":null,"tokens":1,"state":"ok"}')


def test_end_string_is_invalid() -> None:
    with pytest.raises(ValueError, match="Invalid span on line 1"):
        parse_trace(line(with_field("end", "100")))


def test_end_boolean_is_invalid() -> None:
    with pytest.raises(ValueError, match="Invalid span on line 1"):
        parse_trace(line(with_field("end", False)))


def test_negative_tokens_is_invalid() -> None:
    with pytest.raises(ValueError, match="Invalid span on line 1"):
        parse_trace(line(with_field("tokens", -1)))


def test_tokens_boolean_is_invalid() -> None:
    with pytest.raises(ValueError, match="Invalid span on line 1"):
        parse_trace(line(with_field("tokens", True)))


def test_zero_tokens_is_valid() -> None:
    result = parse_trace(line(with_field("tokens", 0)))
    assert len(result) == 1
    assert result[0].tokens == 0


# ─── Malformed JSON ──────────────────────────────────────────────────────────


def test_malformed_json_throws_with_line_number() -> None:
    with pytest.raises(ValueError, match="Malformed JSON on line 1"):
        parse_trace("NOT JSON")


def test_malformed_json_error_is_distinct_from_invalid_span() -> None:
    with pytest.raises(ValueError, match="Malformed JSON"):
        parse_trace("{bad json}")
    with pytest.raises(ValueError, match="Invalid span"):
        parse_trace('{"id":""}')


# ─── Blank lines & physical line numbering ───────────────────────────────────


def test_empty_input_returns_empty_list() -> None:
    assert parse_trace("") == []


def test_blank_lines_do_not_produce_spans() -> None:
    text = "\n".join([line(VALID), "   ", "", line({**VALID, "id": "span-2"})])
    result = parse_trace(text)
    assert len(result) == 2


def test_input_of_only_blank_lines_returns_empty_list() -> None:
    assert parse_trace("   \n\n  \n") == []


def test_error_reports_physical_line_number_for_malformed_json() -> None:
    text = "\n".join([line(VALID), "", "", "NOT JSON"])
    with pytest.raises(ValueError, match="Malformed JSON on line 4"):
        parse_trace(text)


def test_error_reports_physical_line_number_for_invalid_span() -> None:
    text = "\n".join(["", "", line(VALID), "", line(with_field("state", "bad"))])
    with pytest.raises(ValueError, match="Invalid span on line 5"):
        parse_trace(text)


# ─── Duration, multi-span, CRLF ──────────────────────────────────────────────


def test_zero_duration_span_is_valid() -> None:
    result = parse_trace(line({**VALID, "start": 50, "end": 50}))
    assert len(result) == 1
    assert result[0].start == 50
    assert result[0].end == 50


def test_multiple_valid_spans_are_returned() -> None:
    text = jsonl(VALID, {**VALID, "id": "span-2"}, {**VALID, "id": "span-3"})
    result = parse_trace(text)
    assert len(result) == 3


def test_crlf_line_endings_are_handled_correctly() -> None:
    text = "\r\n".join([line(VALID), "", line({**VALID, "id": "span-2"})])
    result = parse_trace(text)
    assert len(result) == 2


# ─── parentId validation ─────────────────────────────────────────────────────


def test_parent_id_missing_is_valid() -> None:
    result = parse_trace(line(VALID))
    assert len(result) == 1
    assert result[0].parent_id is None


def test_parent_id_valid_string_is_accepted() -> None:
    result = parse_trace(line({**VALID, "id": "child", "parentId": "root"}))
    assert result[0].parent_id == "root"


@pytest.mark.parametrize("bad_parent_id", [123, None, ""])
def test_parent_id_invalid_values(bad_parent_id: object) -> None:
    with pytest.raises(ValueError, match="Invalid span on line 1"):
        parse_trace(line(with_field("parentId", bad_parent_id)))
