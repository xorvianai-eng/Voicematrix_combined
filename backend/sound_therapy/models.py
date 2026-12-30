"""Validated API inputs for the Phase 2 administrator module."""

from pydantic import BaseModel, Field, field_validator

from .constants import SUPPORTED_EXTENSIONS, extension_for


class FolderSelectionInput(BaseModel):
    folder_ids: list[str] = Field(default_factory=list, max_length=25)

    @field_validator("folder_ids")
    @classmethod
    def validate_folder_ids(cls, value: list[str]) -> list[str]:
        out = []
        for item in value:
            folder_id = item.strip()
            if not folder_id or len(folder_id) > 160 or not all(
                c.isalnum() or c in "-_" for c in folder_id
            ):
                raise ValueError("Invalid Google Drive folder ID.")
            if folder_id not in out:
                out.append(folder_id)
        return out


class AssetCreateInput(BaseModel):
    google_drive_file_id: str = Field(min_length=8, max_length=160)
    filename: str = Field(min_length=1, max_length=240)
    folder_path: str = Field(default="", max_length=1000)
    folder_id: str = Field(default="", max_length=160)
    mime_type: str = Field(default="", max_length=100)
    duration_seconds: float | None = Field(default=None, ge=0, le=86400)
    file_size_bytes: int | None = Field(default=None, ge=0)
    version: int = Field(default=1, ge=1)

    @field_validator("google_drive_file_id")
    @classmethod
    def validate_drive_id(cls, value: str) -> str:
        value = value.strip()
        if not all(c.isalnum() or c in "-_" for c in value):
            raise ValueError("Invalid Google Drive file ID.")
        return value

    @field_validator("filename")
    @classmethod
    def validate_filename(cls, value: str) -> str:
        value = value.strip()
        if any(c in value for c in "\r\n\x00"):
            raise ValueError("Invalid filename.")
        if not extension_for(value):
            raise ValueError("Only MP3 and WAV assets are supported in Phase 2.")
        return value


class AssetUpdateInput(BaseModel):
    active: bool | None = None
    duration_seconds: float | None = Field(default=None, ge=0, le=86400)
    folder_path: str | None = Field(default=None, max_length=1000)
    activation_family: str | None = None

    @field_validator("activation_family")
    @classmethod
    def validate_activation_family(cls, value):
        if value is not None and value not in {"planetary", "nakshatra", "wealth", "career", "relationship"}:
            raise ValueError("Unknown activation family.")
        return value


class MappingInput(BaseModel):
    mapping_id: str | None = Field(default=None, max_length=80)
    category: str
    planet: str | None = None
    programme: str | None = None
    nakshatra: str | None = None
    session_number: int | None = Field(default=None, ge=1, le=100)
    activation_family: str | None = None
    approve: bool = False
    reason: str = Field(default="Administrator mapping update", min_length=3, max_length=500)


class SyncRequestInput(BaseModel):
    # Reserved for explicit future options; Phase 2 accepts no provider secrets here.
    pass
