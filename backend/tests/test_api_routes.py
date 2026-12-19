import uuid
from unittest.mock import AsyncMock, MagicMock

import httpx
import pytest

from app.core.security import get_current_user
from app.db.session import get_db
from app.main import app
from app.models.output import Story
from app.models.user import User


class _FakeResult:
    def __init__(self, scalar=None, rows=None):
        self._scalar = scalar
        self._rows = rows or []

    def scalar_one_or_none(self):
        return self._scalar

    def scalars(self):
        class _Scalars:
            def __init__(self, items):
                self._items = items

            def all(self):
                return self._items

        return _Scalars(self._rows)


@pytest.mark.asyncio
async def test_protected_endpoints_reject_unauthenticated_requests() -> None:
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        resp = await client.get(f"/api/v1/workspaces/{uuid.uuid4()}/findings")
        assert resp.status_code == 401


@pytest.mark.asyncio
async def test_bola_returns_404_for_non_owned_workspace() -> None:
    fake_user = User(
        id=uuid.uuid4(),
        email="owner@example.com",
        password_hash="hashed",
        full_name="Owner",
    )
    fake_db = MagicMock()
    fake_db.execute = AsyncMock(return_value=_FakeResult(scalar=None))

    app.dependency_overrides[get_current_user] = lambda: fake_user
    app.dependency_overrides[get_db] = lambda: fake_db
    try:
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as client:
            resp = await client.get(f"/api/v1/workspaces/{uuid.uuid4()}/findings")
            assert resp.status_code == 404
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_public_story_endpoint_returns_only_published_sanitized_fields() -> None:
    story = Story(
        id=uuid.uuid4(),
        workspace_id=uuid.uuid4(),
        slug="sample-public-story",
        audience="PUBLIC",
        title="A Quiet Year",
        markdown_body="Paragraph one.\n\nParagraph two.",
        is_published=True,
        privacy_audit={"excluded_atoms": 2, "leaks_detected": 0},
        is_stale=False,
    )
    fake_db = MagicMock()
    fake_db.execute = AsyncMock(return_value=_FakeResult(scalar=story))

    app.dependency_overrides[get_db] = lambda: fake_db
    try:
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as client:
            resp = await client.get("/api/v1/public/stories/sample-public-story")
            assert resp.status_code == 200
            data = resp.json()
            assert set(data.keys()) == {"slug", "audience", "title", "markdown_body", "privacy_audit"}
            assert data["privacy_audit"]["leaks_detected"] == 0
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_upload_rejects_unsupported_extension() -> None:
    fake_user = User(
        id=uuid.uuid4(),
        email="owner@example.com",
        password_hash="hashed",
        full_name="Owner",
    )
    fake_ws = MagicMock()
    fake_ws.id = uuid.uuid4()
    fake_db = MagicMock()
    fake_db.execute = AsyncMock(return_value=_FakeResult(scalar=fake_ws))

    app.dependency_overrides[get_current_user] = lambda: fake_user
    app.dependency_overrides[get_db] = lambda: fake_db
    try:
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as client:
            resp = await client.post(
                f"/api/v1/workspaces/{fake_ws.id}/sources/upload",
                files={"files": ("script.exe", b"MZ", "application/octet-stream")},
            )
            assert resp.status_code == 400
    finally:
        app.dependency_overrides.clear()
