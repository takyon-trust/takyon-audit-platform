import os
import urllib.request

import pytest


@pytest.mark.e2e
def test_staging_endpoint_e2e_contract() -> None:
    target_url = os.environ.get("TARGET_URL", "").strip()
    if not target_url:
        pytest.skip("TARGET_URL not set; skipping live E2E test until staging is deployed")

    if not target_url.startswith(("http://", "https://")):
        pytest.fail(f"TARGET_URL must start with http:// or https:// (got: {target_url})")

    req = urllib.request.Request(  # noqa: S310
        target_url, headers={"User-Agent": "takyon-e2e-test/1.0"}
    )
    with urllib.request.urlopen(req, timeout=15) as resp:  # noqa: S310
        assert resp.status == 200
        body = resp.read().decode("utf-8", errors="replace")
        assert "Traceback" not in body
        assert "Internal Server Error" not in body
