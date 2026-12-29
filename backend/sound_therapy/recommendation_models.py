"""Phase 3 request models and eligibility-rule validation."""

from typing import Literal

from pydantic import BaseModel, Field, model_validator

from .constants import PROGRAMMES
from .recommendation_constants import PROGRAMME_BY_CODE


class RecommendationProcessInput(BaseModel):
    report_id: str | None = Field(default=None, max_length=80)
    scan_id: str | None = Field(default=None, max_length=80)

    @model_validator(mode="after")
    def identifiers_are_safe(self):
        for value in (self.report_id, self.scan_id):
            if value is not None and not all(c.isalnum() or c in "-_" for c in value):
                raise ValueError("Invalid report or scan identifier.")
        return self


class ReviewInput(BaseModel):
    action: Literal["approve", "reject", "request_correction", "override"]
    reason: str = Field(default="", max_length=1000)
    programme_code: str | None = None
    explanation: str | None = Field(default=None, max_length=3000)

    @model_validator(mode="after")
    def review_is_explicit(self):
        if self.action != "approve" and len(self.reason.strip()) < 3:
            raise ValueError("A reason is required for rejection, correction, and override.")
        if self.action == "override":
            if self.programme_code not in PROGRAMME_BY_CODE:
                raise ValueError("A valid override programme is required.")
        return self


class EligibilityRuleInput(BaseModel):
    rule_key: str = Field(min_length=2, max_length=80)
    min_count: int = Field(ge=0, le=9)
    max_count: int = Field(ge=0, le=9)
    outcome: Literal["programme", "manual_review", "no_recommendation"]
    programme_code: str | None = None
    review_reason: str | None = Field(default=None, max_length=500)

    @model_validator(mode="after")
    def valid_rule(self):
        if self.min_count > self.max_count:
            raise ValueError("Minimum count cannot exceed maximum count.")
        if self.outcome == "programme" and self.programme_code not in PROGRAMMES:
            raise ValueError("A programme outcome requires a valid programme.")
        if self.outcome != "programme" and self.programme_code is not None:
            raise ValueError("Non-programme outcomes must not name a programme.")
        return self


class EligibilityRuleSetInput(BaseModel):
    rules: list[EligibilityRuleInput] = Field(min_length=1, max_length=20)
    reason: str = Field(min_length=3, max_length=1000)

    @model_validator(mode="after")
    def exactly_one_rule_per_planet_count(self):
        coverage = {}
        keys = set()
        for rule in self.rules:
            if rule.rule_key in keys:
                raise ValueError("Rule keys must be unique.")
            keys.add(rule.rule_key)
            for count in range(rule.min_count, rule.max_count + 1):
                if count in coverage:
                    raise ValueError(f"Eligibility rules overlap at {count} qualifying planets.")
                coverage[count] = rule.rule_key
        missing = [count for count in range(10) if count not in coverage]
        if missing:
            raise ValueError(f"Eligibility rules must explicitly cover 0–9 planets; missing: {missing}.")
        return self
