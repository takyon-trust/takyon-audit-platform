# Takyon Trust — Audit Platform (`takyon-audit-platform`)

Automated compliance checks, read-only cloud posture evidence collection, regulatory cross-mapping, and verifiable audit readiness for Singapore Cyber Trust Mark (SS 712:2025), CCoP 2026, and MAS TRM (`ap-southeast-1`).

## Repository Governance

- **Branching model:** Trunk-based development on `main`. All non-`main` branches must use a Conventional Commits prefix (`feat/`, `fix/`, `docs/`, `style/`, `refactor/`, `perf/`, `test/`, `build/`, `ci/`, `chore/`, `revert/`) followed by a lowercase slug — enforced by GitHub Rulesets, required PR checks, and `.githooks/pre-push`.
- **Commit standard:** All commits and PR titles must follow [Conventional Commits](https://www.conventionalcommits.org/) (`<type>[optional (scope)][!]: <description>`) — enforced on `main` via required PR checks (`PR Baseline Check`) and locally via `.githooks/commit-msg` (with GitHub Ruleset `commit_message_pattern` pre-configured for push-time enforcement on GitHub Enterprise). Enable local hooks once per clone with:
  ```bash
  git config core.hooksPath .githooks
  ```
- **Protected `main` branch:** Direct pushes, force pushes, and branch deletions are blocked (including for admins). All changes go through pull requests with passing status checks, linear history, squash merges, and resolved review threads.
- **Audit traceability:** Every PR into `main` must link a valid Takyon Trust monday.com ticket URL in its description (boards `18441854782` or `18441855983`) and reference that ticket ID in the PR title (persisted into the squash commit on `main`). When `MONDAY_API_TOKEN` is configured as a repository secret, CI also verifies ticket existence and active status against the monday.com API.
- **Supply-chain hardening:** GitHub Actions are restricted via `allowed_actions: selected` (GitHub-owned + explicitly allowlisted security/AWS/`astral-sh/setup-uv` actions only) and `sha_pinning_required: true` (all 40-char commit SHAs, Node 24-native `actions/checkout@v7.0.1`). Downloaded binaries (`cfn-guard`) verify exact SHA-256 checksums before execution, and Python dependencies (`ruff`, `pytest`, `cfn-lint`, plus upcoming runtime packages) are universally SHA-256 hash-locked in `uv.lock` (`pyproject.toml` `[dependency-groups]`).
- **Release gates:** Release tags (`v*` and `sha256-*`) are protected against deletion, updates, force pushes, and unauthorized creation; GitHub Native **Immutable Releases** locks published assets and tags permanently; `staging` and `production` environments accept deployments from `main` only, with manual approval required for `production`.

## Immutable & Verifiable Releases

Releases are built deterministically by `.github/workflows/release.yml` using native `git archive | gzip -n -9`, verified byte-for-byte across two independent GitHub Actions runners, attested via keyless OIDC SLSA v1.0 provenance (`actions/attest-build-provenance`), and published through the `production` approval gate as immutable GitHub Releases.

Customers and Certification Body (CB) auditors can independently verify any downloaded release:

```bash
sha256sum -c SHA256SUMS
gh attestation verify takyon-audit-platform-vX.Y.Z.tar.gz \
  --repo takyon-trust/takyon-audit-platform \
  --signer-workflow "takyon-trust/takyon-audit-platform/.github/workflows/release.yml" \
  --predicate-type "https://slsa.dev/provenance/v1"
gh attestation verify takyon-audit-platform-vX.Y.Z.tar.gz \
  --repo takyon-trust/takyon-audit-platform \
  --signer-workflow "takyon-trust/takyon-audit-platform/.github/workflows/release.yml" \
  --predicate-type "https://cyclonedx.org/bom"
```

## CI/CD Security & Testing Stack

Every pull request into `main` runs 100% free, open-source, and GitHub-native gates (all GitHub Actions SHA-pinned):

- **SAST & IaC (`.github/workflows/security-and-test.yml`):** GitHub CodeQL (`actions`, `python`), Trivy (`vuln,misconfig,secret` across code/CloudFormation/Terraform), Checkov (CloudFormation & Terraform), AWS `cfn-lint` (`ap-southeast-1`), AWS `cfn-guard` (`infra/guard/takyon-security.guard`), and Ruff Bandit rules (`E,F,S`).
- **SCA:** GitHub Dependency Review Action (`high` severity + GPL/AGPL license deny), Trivy FS vulnerability scan, and Dependabot alerts/updates.
- **CycloneDX & SPDX SBOM + Signing:** Anchore Syft generates both `sbom.cdx.json` and `sbom.spdx.json`, validated on every PR and cryptographically signed via keyless OIDC (`actions/attest-sbom`) on every release.
- **Testing & AI Guardrails:** `pytest` across `tests/unit`, `tests/integration`, `tests/smoke`, and `tests/e2e`, plus Promptfoo compliance guardrail evaluations (`tests/evals/promptfooconfig.yaml`).
- **Post-Deploy DAST & Live Verification (`.github/workflows/post-deploy-verification.yml`):** OWASP ZAP Baseline DAST scan plus live Smoke & E2E checks against `STAGING_URL` (and runnable on-demand with `run_self_test=true`).

## AI-Assisted Development & Architecture Context

- **Agent Rules:** [AGENTS.md](AGENTS.md) (root contracts; subsystem rules live in scoped `AGENTS.md` files)
- **Master System Architecture & Design Document:** [docs/architecture/design-doc.md](docs/architecture/design-doc.md)
- **MVP Implementation Specification:** [docs/ANTIGRAVITY_MVP_SPEC.md](docs/ANTIGRAVITY_MVP_SPEC.md)
- **Control-Mapping Schema & Starter Checks:** [docs/architecture/control-mapping-schema.md](docs/architecture/control-mapping-schema.md)
- **Local & CI Command Runner:** [Makefile](Makefile) — run `make help` to view targets (`make lint`, `make test`, `make cfn-lint`, `make cfn-guard`, `make checkov`, `make evals`, `make verify`)
- **Local Tooling Setup (AWS Toolkit, AWS MCP Server, Threat Composer AI MCP):** [docs/ai-assisted-dev.md](docs/ai-assisted-dev.md)
