"""Validated Phase 6 completion, comparison, renewal, and consent inputs."""

from typing import Literal

from pydantic import BaseModel, Field, field_validator


class FollowUpReportInput(BaseModel):
    report_id: str = Field(min_length=24, max_length=24)

    @field_validator("report_id")
    @classmethod
    def valid_object_id(cls, value: str) -> str:
        value = value.strip()
        if len(value) != 24 or any(c not in "0123456789abcdefABCDEF" for c in value):
            raise ValueError("A valid authenticated Planetary report ID is required.")
        return value.lower()


class CompletionReviewInput(BaseModel):
    action: Literal["confirm_completed", "confirm_incomplete"]
    reason: str = Field(min_length=5, max_length=1000)


class RenewalReviewInput(BaseModel):
    action: Literal["approve", "reject"]
    programme_code: Literal["prarambh", "shakti", "siddhi"] | None = None
    reason: str = Field(min_length=5, max_length=1000)


class RenewalConsentInput(BaseModel):
    decision: Literal["accept", "decline"]
