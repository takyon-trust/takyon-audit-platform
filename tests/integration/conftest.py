"""Shared Level 2 integration fixtures for AWS Emulator and moto fallback."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import boto3
from botocore.exceptions import ClientError
import pytest

EMULATOR_ACCOUNT_ID = "000000000000"
EMULATOR_IDENTITY_ARN = "arn:aws:iam::000000000000:user/emulator"
DEFAULT_AWS_REGION = "ap-southeast-1"


def _is_ci() -> bool:
    return os.environ.get("CI", "").strip().lower() in {"1", "true", "yes"}


def is_not_implemented_error(exc: ClientError) -> bool:
    """Return True when AWS Emulator reports an unimplemented operation (HTTP 501)."""
    meta = exc.response.get("ResponseMetadata", {})
    code = exc.response.get("Error", {}).get("Code", "")
    return meta.get("HTTPStatusCode") == 501 or code in {
        "NotImplemented",
        "UnknownOperationException",
    }


@pytest.fixture(scope="session")
def aws_emulator_session() -> boto3.Session:
    """Return a verified boto3 Session targeting the local AWS Emulator.

    Safety guarantees:
    - Requires HTTPS endpoint + per-run CA bundle (TLS verification stays ON).
    - Fails hard in CI if AWS Emulator is not configured.
    - Asserts STS caller identity is account 000000000000 so tests can never
      accidentally execute against a live AWS account.
    """
    endpoint_url = os.environ.get("AWS_ENDPOINT_URL", "").strip()
    ca_bundle = os.environ.get("AWS_CA_BUNDLE", "").strip()

    if not endpoint_url:
        msg = (
            "AWS_ENDPOINT_URL is not set. Run `make emulator-start` and "
            "`source ~/.aws/emulator/9297.env` (or `make test-integration`) to run "
            "live AWS Emulator integration tests."
        )
        if _is_ci():
            pytest.fail(f"CI requires live AWS Emulator: {msg}")
        pytest.skip(msg)

    assert endpoint_url.startswith("https://127.0.0.1:") or endpoint_url.startswith(
        "https://localhost:"
    ), f"Refusing to run emulator tests against non-local endpoint: {endpoint_url}"

    assert ca_bundle and Path(ca_bundle).is_file(), (
        f"AWS_CA_BUNDLE must point to an existing emulator ca.pem file (got: {ca_bundle!r})"
    )

    region = os.environ.get("AWS_REGION", DEFAULT_AWS_REGION)
    session = boto3.Session(region_name=region)

    sts = session.client("sts")
    identity: dict[str, Any] = sts.get_caller_identity()
    assert identity.get("Account") == EMULATOR_ACCOUNT_ID, (
        f"Safety guard tripped: expected emulator account {EMULATOR_ACCOUNT_ID}, "
        f"got {identity.get('Account')!r}"
    )
    assert identity.get("Arn") == EMULATOR_IDENTITY_ARN, (
        f"Safety guard tripped: unexpected emulator identity ARN {identity.get('Arn')!r}"
    )
    return session


@pytest.fixture
def isolated_moto_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Isolate moto fallback tests from any active AWS Emulator environment variables."""
    for var in (
        "AWS_ENDPOINT_URL",
        "AWS_CA_BUNDLE",
        "AWS_CONFIG_FILE",
        "AWS_SHARED_CREDENTIALS_FILE",
        "AWS_PROFILE",
        "AWS_SESSION_TOKEN",
        "AWS_WEB_IDENTITY_TOKEN_FILE",
        "AWS_ROLE_ARN",
    ):
        monkeypatch.delenv(var, raising=False)

    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "testing")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "testing")
    monkeypatch.setenv("AWS_DEFAULT_REGION", DEFAULT_AWS_REGION)
    monkeypatch.setenv("AWS_REGION", DEFAULT_AWS_REGION)
    monkeypatch.setenv("AWS_EC2_METADATA_DISABLED", "true")
