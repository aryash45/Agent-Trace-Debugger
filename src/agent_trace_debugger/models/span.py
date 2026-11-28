"""Span data model and runtime validation."""

from __future__ import annotations

import math
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

ExecutionState = Literal["ok", "error"]


def _validate_finite_number(value: Any, field_name: str) -> int | float:
    """Validate that a value is a finite int or float, rejecting booleans and strings."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field_name} must be a finite number")
    if not math.isfinite(value):
        raise ValueError(f"{field_name} must be a finite number")
    return value


class Span(BaseModel):
    """Represents a single execution span in an agent trace.

    Note on field naming:
        The JSONL trace format uses camelCase ``parentId`` for the optional
        parent reference. In Python this is exposed as ``parent_id`` while
        preserving ``parentId`` as the JSON serialization/deserialization alias.
    """

    model_config = ConfigDict(populate_by_name=True)

    id: str
    name: str
    start: int | float
    end: int | float
    tokens: int | float
    state: ExecutionState
    parent_id: str | None = Field(default=None, alias="parentId")

    @model_validator(mode="before")
    @classmethod
    def _reject_explicit_null_parent_id(cls, data: Any) -> Any:
        """Reject explicit null values for parentId/parent_id to match TS validation."""
        if isinstance(data, dict):
            if "parentId" in data and data["parentId"] is None:
                raise ValueError("parentId must be a non-empty string if provided")
            if "parent_id" in data and data["parent_id"] is None:
                raise ValueError("parent_id must be a non-empty string if provided")
        return data

    @field_validator("id", "name", mode="before")
    @classmethod
    def _validate_non_empty_str(cls, value: Any, info: Any) -> str:
        if not isinstance(value, str) or len(value) == 0:
            raise ValueError(f"{info.field_name} must be a non-empty string")
        return value

    @field_validator("parent_id", mode="before")
    @classmethod
    def _validate_optional_parent_id(cls, value: Any) -> str | None:
        if value is None:
            return None
        if not isinstance(value, str) or len(value) == 0:
            raise ValueError("parent_id must be a non-empty string if provided")
        return value

    @field_validator("start", "end", mode="before")
    @classmethod
    def _validate_timestamp(cls, value: Any, info: Any) -> int | float:
        return _validate_finite_number(value, info.field_name)

    @field_validator("tokens", mode="before")
    @classmethod
    def _validate_tokens(cls, value: Any) -> int | float:
        num = _validate_finite_number(value, "tokens")
        if num < 0:
            raise ValueError("tokens must be a non-negative number")
        return num

    @field_validator("state", mode="before")
    @classmethod
    def _validate_state(cls, value: Any) -> ExecutionState:
        if value not in ("ok", "error"):
            raise ValueError('state must be "ok" or "error"')
        return value
