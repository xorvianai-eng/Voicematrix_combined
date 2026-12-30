"""Validated administrator inputs for unified audio ingestion."""

from pydantic import BaseModel, Field, field_validator


class AudioIngestionInput(BaseModel):
    source_links: list[str] = Field(default_factory=list, max_length=100)
    mode: str = Field(default="incremental", pattern="^(full|incremental|reverify|retry_failed)$")
    force: bool = False

    @field_validator("source_links")
    @classmethod
    def validate_links(cls, values: list[str]) -> list[str]:
        output = []
        for value in values:
            value = value.strip()
            if not value or len(value) > 2048 or any(c in value for c in "\r\n\x00"):
                raise ValueError("Invalid Drive source link.")
            if value not in output:
                output.append(value)
        return output
