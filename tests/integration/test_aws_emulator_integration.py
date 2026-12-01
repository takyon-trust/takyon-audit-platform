"""Level 2 integration tests against AWS Emulator with moto fallback coverage."""

from __future__ import annotations

import hashlib
import json
import uuid

import boto3
from moto import mock_aws
import pytest

DEFAULT_AWS_REGION = "ap-southeast-1"
EMULATOR_ACCOUNT_ID = "000000000000"
EMULATOR_IDENTITY_ARN = "arn:aws:iam::000000000000:user/emulator"


@pytest.mark.integration
def test_aws_emulator_identity_is_isolated_zero_account(
    aws_emulator_session: boto3.Session,
) -> None:
    """Verify STS caller identity over TLS confirms isolated 000000000000 account."""
    sts = aws_emulator_session.client("sts")
    identity = sts.get_caller_identity()
    assert identity["Account"] == EMULATOR_ACCOUNT_ID
    assert identity["Arn"] == EMULATOR_IDENTITY_ARN


@pytest.mark.integration
def test_aws_emulator_s3_evidence_vault_sha256_roundtrip(
    aws_emulator_session: boto3.Session,
) -> None:
    """Verify S3 evidence write/read roundtrip preserves byte-for-byte SHA-256 digest."""
    s3 = aws_emulator_session.client("s3", region_name=DEFAULT_AWS_REGION)
    bucket_name = f"takyon-emulator-vault-{uuid.uuid4().hex[:12]}"
    object_key = "evidence/TKY-SG-001/sanitized-snapshot.json"

    payload = {
        "control_id": "TKY-SG-001",
        "region": DEFAULT_AWS_REGION,
        "status": "PASS",
        "evidence_items": [{"resource_type": "AWS::S3::Bucket", "encrypted": True}],
    }
    raw_bytes = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    expected_sha256 = hashlib.sha256(raw_bytes).hexdigest()

    s3.create_bucket(
        Bucket=bucket_name,
        CreateBucketConfiguration={"LocationConstraint": DEFAULT_AWS_REGION},
    )
    try:
        s3.put_object(
            Bucket=bucket_name,
            Key=object_key,
            Body=raw_bytes,
            ContentType="application/json",
            Metadata={"sha256": expected_sha256},
        )
        response = s3.get_object(Bucket=bucket_name, Key=object_key)
        fetched_bytes = response["Body"].read()
        assert hashlib.sha256(fetched_bytes).hexdigest() == expected_sha256
        assert response["Metadata"].get("sha256") == expected_sha256
        assert json.loads(fetched_bytes.decode("utf-8")) == payload
    finally:
        s3.delete_object(Bucket=bucket_name, Key=object_key)
        s3.delete_bucket(Bucket=bucket_name)


@pytest.mark.integration
def test_moto_fallback_handles_compliance_apis(isolated_moto_env: None) -> None:
    """Verify moto fallback runs cleanly alongside AWS Emulator for 501 APIs."""
    with mock_aws():
        kms = boto3.client("kms", region_name=DEFAULT_AWS_REGION)
        key = kms.create_key(Description="Takyon Trust evidence vault test CMK")
        key_id = key["KeyMetadata"]["KeyId"]
        described = kms.describe_key(KeyId=key_id)
        assert described["KeyMetadata"]["KeyId"] == key_id
        assert described["KeyMetadata"]["Enabled"] is True
