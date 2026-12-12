import pytest

from datetime import datetime, timezone
from uuid import uuid4

from fastapi.testclient import TestClient

from insightpilot.main import create_app
from insightpilot.schemas.workspace import WorkspaceCreate

from pydantic import ValidationError

from insightpilot.schemas.workspace import (
    WorkspaceCreate,
    WorkspaceUpdate,
    WorkspacePublic,
)


def test_workspace_create_valid():

    workspace = WorkspaceCreate(
        name="  Retail Sales Analysis  ",
        description="Sales data analysis",
    )

    assert workspace.name == "Retail Sales Analysis"


def test_workspace_name_cannot_be_empty():

    with pytest.raises(ValidationError):

        WorkspaceCreate(name="   ")


def test_workspace_name_length_limit():

    with pytest.raises(ValidationError):

        WorkspaceCreate(name="A" * 81)


def test_workspace_rejects_unexpected_fields():

    with pytest.raises(ValidationError):

        WorkspaceCreate(
            name="Retail Sales",
            owner_user_id="random-user",
        )


def test_workspace_update_requires_a_field():

    with pytest.raises(ValidationError):

        WorkspaceUpdate()


def test_workspace_name_cannot_be_null():

    with pytest.raises(ValidationError):

        WorkspaceUpdate(name=None)


def test_workspace_description_can_be_cleared():

    workspace = WorkspaceUpdate(description=None)

    assert workspace.description is None
    assert "description" in workspace.model_fields_set


def test_workspace_public_from_attributes():

    now = datetime.now(timezone.utc)

    sample_record = type(
        "WorkspaceRecord",
        (),
        {
            "id": uuid4(),
            "name": "Retail Sales",
            "description": None,
            "created_at": now,
            "updated_at": now,
        },
    )()

    response = WorkspacePublic.model_validate(
        sample_record
    )

    assert response.name == "Retail Sales"
    assert response.id == sample_record.id

def test_request_id_is_returned():

    client = TestClient(create_app())

    response = client.get(
        "/v1/health/live"
    )

    assert response.status_code == 200

    request_id = response.headers.get(
        "X-Request-ID"
    )

    assert request_id is not None

    assert response.json()["status"] == "Ok"


def test_not_found_uses_standard_error():

    client = TestClient(create_app())

    response = client.get(
        "/v1/does-not-exist"
    )

    assert response.status_code == 404

    data = response.json()

    assert data["error"]["code"] == "not_found"

    assert data["request_id"] == response.headers["X-Request-ID"]


def test_validation_error_uses_standard_format():

    app = create_app()

    # A temporary test route, not a production endpoint.

    @app.post(
        "/_test/validate-workspace",
        include_in_schema=False,
    )
    def validate_workspace(
        payload: WorkspaceCreate,
    ):
        return payload

    client = TestClient(app)

    response = client.post(
        "/_test/validate-workspace",
        json={
            "name": "   "
        },
    )

    assert response.status_code == 422

    data = response.json()

    assert data["error"]["code"] == "validation_error"

    assert len(data["error"]["details"]) > 0

    assert data["request_id"] == response.headers["X-Request-ID"]

    assert response.headers["X-Request-ID"] is not None