import uuid
import pytest
from fastapi import HTTPException

from app.core.config import Settings
from app.core.rate_limit import SlidingWindowRateLimiter
from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password_async,
    verify_password_async,
)
from app.db.session import build_async_db_url_and_connect_args
from app.graphs.reckoning_graph import _verify_findings_node


def test_production_jwt_secret_validation_fails_fast() -> None:
    with pytest.raises(ValueError):
        Settings(ENVIRONMENT="production", JWT_SECRET="dev-only-change-in-production-secret-key")

    with pytest.raises(ValueError):
        Settings(ENVIRONMENT="production", JWT_SECRET="too-short")

    ok = Settings(ENVIRONMENT="production", JWT_SECRET="a" * 48)
    assert len(ok.JWT_SECRET) == 48


@pytest.mark.asyncio
async def test_async_bcrypt_and_jwt_roundtrip() -> None:
    pw_hash = await hash_password_async("secure-passphrase-2026")
    assert await verify_password_async("secure-passphrase-2026", pw_hash) is True
    assert await verify_password_async("wrong-passphrase", pw_hash) is False

    uid = uuid.uuid4()
    token = create_access_token(uid, "user@example.com")
    payload = decode_access_token(token)
    assert payload["sub"] == str(uid)
    assert payload["email"] == "user@example.com"
    assert "exp" in payload

    with pytest.raises(HTTPException) as exc:
        decode_access_token("not.a.valid.jwt")
    assert exc.value.status_code == 401


def test_sliding_window_rate_limiter_enforces_429() -> None:
    limiter = SlidingWindowRateLimiter(max_requests=2, window_seconds=60)
    limiter.check("k1")
    limiter.check("k1")
    with pytest.raises(HTTPException) as exc:
        limiter.check("k1")
    assert exc.value.status_code == 429


def test_db_url_normalization_strips_sslmode_and_channel_binding() -> None:
    url, args = build_async_db_url_and_connect_args(
        "postgresql://u:p@ep-host.neon.tech/db?sslmode=require&channel_binding=require",
        environment="production",
    )
    assert url.startswith("postgresql+asyncpg://")
    assert "sslmode" not in url
    assert "channel_binding" not in url
    assert args == {"ssl": True}

    local_url, local_args = build_async_db_url_and_connect_args(
        "postgresql://postgres:postgres@localhost:5432/reflections",
        environment="production",
    )
    assert local_url.startswith("postgresql+asyncpg://")
    assert local_args == {}


def test_reckoning_verifier_enforces_citations_privacy_and_thin_strength() -> None:
    out = _verify_findings_node(
        {
            "workspace_title": "Personal 2026",
            "workspace_mode": "PERSONAL",
            "year": 2026,
            "telemetry_summary": "",
            "atoms_context": "",
            "valid_ref_codes": ["EV-001", "EV-002"],
            "private_ref_codes": ["EV-002"],
            "thin_months": ["2026-11"],
            "raw_findings": [
                {
                    "kind": "BLIND_SPOT",
                    "title": "November Gap!",
                    "thesis": "Only one entry exists in November.",
                    "evidence_strength": "STRONG",
                    "epistemic_caveat": "Sparse data.",
                    "cited_atom_ids": ["EV-001", "EV-999"],
                },
                {
                    "kind": "PATTERN",
                    "title": "Private Link",
                    "thesis": "Connected to private log.",
                    "evidence_strength": "STRONG",
                    "epistemic_caveat": "Private.",
                    "cited_atom_ids": ["EV-001", "EV-002"],
                },
            ],
            "verified_findings": [],
        }
    )["verified_findings"]

    assert len(out) == 2
    assert out[0]["cited_atom_ids"] == ["EV-001"]
    assert out[0]["evidence_strength"] == "THIN"
    assert "!" not in out[0]["title"]
    assert out[1]["contains_private_evidence"] is True
