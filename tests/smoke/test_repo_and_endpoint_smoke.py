import os
from pathlib import Path
import urllib.request

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.smoke
def test_repository_governance_artifacts_present() -> None:
    required_paths = [
        ".github/workflows/pr-checks.yml",
        ".github/workflows/release.yml",
        ".github/workflows/security-and-test.yml",
        ".github/workflows/post-deploy-verification.yml",
        ".github/pull_request_template.md",
        ".github/dependabot.yml",
        ".githooks/commit-msg",
        ".githooks/pre-push",
        "infra/guard/takyon-security.guard",
        "evals/promptfooconfig.yaml",
    ]
    for rel_path in required_paths:
        assert (REPO_ROOT / rel_path).is_file(), f"Missing required governance artifact: {rel_path}"


@pytest.mark.smoke
def test_live_endpoint_health_smoke() -> None:
    target_url = os.environ.get("TARGET_URL", "").strip()
    if not target_url:
        pytest.skip("TARGET_URL not set; skipping live HTTP smoke check until staging is deployed")

    if not target_url.startswith(("http://", "https://")):
        pytest.fail(f"TARGET_URL must start with http:// or https:// (got: {target_url})")

    req = urllib.request.Request(  # noqa: S310
        target_url, headers={"User-Agent": "takyon-smoke-test/1.0"}
    )
    with urllib.request.urlopen(req, timeout=15) as resp:  # noqa: S310
        assert 200 <= resp.status < 400
        body = resp.read().decode("utf-8", errors="replace")
        assert len(body) > 0
