import hashlib
import json
import os
from pathlib import Path
import re
import urllib.request

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
SKILLS_DIR = REPO_ROOT / ".agents" / "skills"
VENDOR_MANIFEST = SKILLS_DIR / "VENDOR_MANIFEST.json"


@pytest.mark.smoke
def test_repository_governance_artifacts_present() -> None:
    required_paths = [
        "AGENTS.md",
        "Makefile",
        "docs/ANTIGRAVITY_MVP_SPEC.md",
        "docs/architecture/design-doc.md",
        "docs/architecture/control-mapping-schema.md",
        "infra/AGENTS.md",
        "catalog/AGENTS.md",
        "app/collector/AGENTS.md",
        "app/agentcore/AGENTS.md",
        "app/audit-manager/AGENTS.md",
        ".agents/mcp/mcp_config.json",
        ".agents/mcp/README.md",
        ".github/workflows/pr-checks.yml",
        ".github/workflows/release.yml",
        ".github/workflows/security-and-test.yml",
        ".github/workflows/post-deploy-verification.yml",
        ".github/pull_request_template.md",
        ".github/dependabot.yml",
        ".github/requirements-ci-core.txt",
        ".github/requirements-ci-iac.in",
        ".github/requirements-ci-iac.txt",
        ".githooks/commit-msg",
        ".githooks/pre-push",
        "infra/guard/takyon-security.guard",
        "tests/evals/package.json",
        "tests/evals/promptfooconfig.yaml",
    ]
    for rel_path in required_paths:
        assert (REPO_ROOT / rel_path).is_file(), f"Missing required governance artifact: {rel_path}"


@pytest.mark.smoke
def test_agents_md_respects_size_budget() -> None:
    root_agents = REPO_ROOT / "AGENTS.md"
    size_bytes = root_agents.stat().st_size
    assert 0 < size_bytes <= 24_000, (
        f"Root AGENTS.md ({size_bytes} bytes) exceeds Antigravity 24,000-byte per-file cap"
    )
    for scoped in (
        "infra/AGENTS.md",
        "catalog/AGENTS.md",
        "app/collector/AGENTS.md",
        "app/agentcore/AGENTS.md",
        "app/audit-manager/AGENTS.md",
    ):
        scoped_size = (REPO_ROOT / scoped).stat().st_size
        assert 0 < scoped_size <= 24_000, f"{scoped} ({scoped_size} bytes) exceeds 24,000-byte cap"


@pytest.mark.smoke
def test_agent_skills_frontmatter_and_vendor_manifest_integrity() -> None:
    assert SKILLS_DIR.is_dir(), "Missing .agents/skills directory"
    skill_dirs = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir())
    assert skill_dirs, "Expected at least one skill under .agents/skills/"

    frontmatter_re = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.DOTALL)
    for skill_dir in skill_dirs:
        skill_md = skill_dir / "SKILL.md"
        assert skill_md.is_file(), f"Missing SKILL.md in {skill_dir.relative_to(REPO_ROOT)}"
        content = skill_md.read_text(encoding="utf-8")
        match = frontmatter_re.match(content)
        assert match, f"{skill_md.relative_to(REPO_ROOT)} missing YAML frontmatter"
        fm = match.group(1)
        assert re.search(r"^name:\s*\S+", fm, re.MULTILINE), (
            f"{skill_md.relative_to(REPO_ROOT)} frontmatter missing name"
        )
        assert re.search(r"^description:\s*\S+", fm, re.MULTILINE), (
            f"{skill_md.relative_to(REPO_ROOT)} frontmatter missing description"
        )

    assert VENDOR_MANIFEST.is_file(), "Missing .agents/skills/VENDOR_MANIFEST.json"
    manifest = json.loads(VENDOR_MANIFEST.read_text(encoding="utf-8"))
    skills = manifest.get("skills", {})
    assert skills, "VENDOR_MANIFEST.json must list vendored skills"

    sha40_re = re.compile(r"^[0-9a-f]{40}$")
    for skill_name, meta in skills.items():
        assert sha40_re.match(meta.get("commit_sha", "")), (
            f"Vendored skill '{skill_name}' must be pinned to a 40-char commit SHA"
        )
        files = meta.get("files", {})
        assert files, f"Vendored skill '{skill_name}' has no recorded files"
        for rel_file, expected_sha256 in files.items():
            target = REPO_ROOT / rel_file
            assert target.is_file(), f"Missing vendored file: {rel_file}"
            actual_sha256 = hashlib.sha256(target.read_bytes()).hexdigest()
            assert actual_sha256 == expected_sha256, (
                f"SHA-256 mismatch for vendored file {rel_file}: "
                f"{actual_sha256} != {expected_sha256}"
            )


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
