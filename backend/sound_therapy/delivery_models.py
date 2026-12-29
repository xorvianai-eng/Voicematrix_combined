"""Validated Phase 5 activation, playback, listening, and administration inputs."""

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, field_validator


def safe_id(value: str) -> str:
    value = value.strip()
    if not all(c.isalnum() or c in "-_" for c in value):
        raise ValueError("Invalid identifier.")
    return value


class ActivationInput(BaseModel):
    start_date: date
    timezone: str = Field(min_length=1, max_length=80)

    @field_validator("timezone")
    @classmethod
    def valid_timezone_characters(cls, value: str) -> str:
        value = value.strip()
        if not all(c.isalnum() or c in "_/+-:" for c in value):
            raise ValueError("Invalid IANA timezone.")
        return value


class PlaybackGrantInput(BaseModel):
    session_id: str = Field(min_length=8, max_length=100)
    _session = field_validator("session_id")(safe_id)


class ListeningEventInput(BaseModel):
    session_id: str = Field(min_length=8, max_length=100)
    event_id: str = Field(min_length=8, max_length=100)
    event_type: Literal["start", "progress", "pause", "interrupted", "complete"]
    position_seconds: float = Field(ge=0, le=86400)
    listened_delta_seconds: float = Field(default=0, ge=0, le=60)

    @field_validator("session_id", "event_id")
    @classmethod
    def identifiers_are_safe(cls, value: str) -> str:
        return safe_id(value)


class NotificationPreferencesInput(BaseModel):
    in_app_enabled: bool = True
    daily_reminders: bool = True
    missed_sessions: bool = True
    milestones: bool = True
    completion: bool = True


class NotificationReadInput(BaseModel):
    notification_id: str = Field(min_length=8, max_length=100)
    _notification = field_validator("notification_id")(safe_id)


class DeliveryStatusInput(BaseModel):
    action: Literal["pause", "resume", "cancel"]
    reason: str = Field(min_length=3, max_length=1000)


class SessionCorrectionInput(BaseModel):
    completion_status: Literal["pending", "missed", "completed"]
    actual_listening_seconds: float = Field(ge=0, le=86400)
    playback_position_seconds: float = Field(ge=0, le=86400)
    reason: str = Field(min_length=5, max_length=1000)
