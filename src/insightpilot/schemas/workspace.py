from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


class WorkspaceCreate(BaseModel):
    """
    Data required to create a workspace.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    name: str = Field(
        min_length=1,
        max_length=80,
        examples=["Retail Sales Analysis"],
    )

    description: str | None = Field(
        default=None,
        max_length=500,
    )


class WorkspaceUpdate(BaseModel):
    """
    Fields that can be modified in a workspace.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=80,
    )

    description: str | None = Field(
        default=None,
        max_length=500,
    )

    @model_validator(mode="after")
    def validate_update(self):

        if not self.model_fields_set:
            raise ValueError(
                "At least one field must be provided."
            )

        if "name" in self.model_fields_set and self.name is None:
            raise ValueError(
                "Workspace name cannot be null."
            )

        return self


class WorkspacePublic(BaseModel):
    """
    Workspace information exposed through the API.
    """

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: UUID
    name: str
    description: str | None

    created_at: datetime
    updated_at: datetime