"""Validated Phase 4 playlist assembly and listening-rule requests."""

from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

from .constants import ASSET_CATEGORIES, PROGRAMMES
from .recommendation_constants import PROGRAMME_BY_CODE


class AssembleProgrammeInput(BaseModel):
    recommendation_id: str = Field(min_length=8, max_length=80)

    @field_validator("recommendation_id")
    @classmethod
    def safe_identifier(cls, value: str) -> str:
        value = value.strip()
        if not all(c.isalnum() or c in "-_" for c in value):
            raise ValueError("Invalid recommendation identifier.")
        return value


class ListeningRuleInput(BaseModel):
    category: str
    session_number: int | None = Field(default=None, ge=1, le=100)
    start_day: int = Field(ge=1, le=365)
    end_day: int = Field(ge=1, le=365)
    repeat_every_days: int = Field(ge=1, le=365)
    listening_period: str = Field(min_length=2, max_length=120)
    instructions: str = Field(min_length=3, max_length=2000)

    @model_validator(mode="after")
    def valid_rule(self):
        if self.category not in ASSET_CATEGORIES:
            raise ValueError("Unknown listening-rule asset category.")
        if self.category == "core_session" and self.session_number is None:
            raise ValueError("Each core session requires its own listening rule.")
        if self.category != "core_session" and self.session_number is not None:
            raise ValueError("Only core sessions may have a session number.")
        if self.end_day < self.start_day:
            raise ValueError("Listening-rule end day must not precede its start day.")
        self.listening_period = self.listening_period.strip()
        self.instructions = self.instructions.strip()
        return self


class ListeningRuleSetInput(BaseModel):
    programme_code: str
    rules: list[ListeningRuleInput] = Field(default_factory=list, max_length=200)
    reason: str = Field(min_length=3, max_length=1000)

    @model_validator(mode="after")
    def valid_ruleset(self):
        if self.programme_code not in PROGRAMMES:
            raise ValueError("Unknown programme.")
        duration = PROGRAMME_BY_CODE[self.programme_code]["duration_days"]
        keys = set()
        for rule in self.rules:
            if rule.end_day > duration:
                raise ValueError(f"Listening rules cannot exceed the {duration}-day programme.")
            key = (rule.category, rule.session_number)
            if key in keys:
                raise ValueError("Duplicate listening rule for a category or core session.")
            keys.add(key)
        return self


class ProgrammeReviewInput(BaseModel):
    action: Literal["approve", "reject"]
    reason: str = Field(default="", max_length=1000)

    @model_validator(mode="after")
    def rejection_is_explained(self):
        if self.action == "reject" and len(self.reason.strip()) < 3:
            raise ValueError("A reason is required for rejection.")
        return self
