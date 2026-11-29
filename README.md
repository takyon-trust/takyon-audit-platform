# Takyon Trust — Audit Platform (`takyon-audit-platform`)

Automated compliance checks, read-only cloud posture evidence collection, regulatory cross-mapping, and verifiable audit readiness for Singapore Cyber Trust Mark (SS 712:2025), CCoP 2026, and MAS TRM (`ap-southeast-1`).

## Repository Governance

- **Branching model:** Trunk-based development on `main`.
- **Protected `main` branch:** Direct pushes, force pushes, and branch deletions are blocked (including for admins). All changes go through pull requests with passing status checks, linear history, squash merges, and resolved review threads.
- **Supply-chain hardening:** All third-party GitHub Actions in `.github/workflows/` must be pinned to immutable 40-character commit SHAs (enforced both by CI checks and GitHub's `sha_pinning_required` repository setting).
- **Release gates:** Release tags (`v*` and `sha256-*`) are protected against deletion, updates, force pushes, and unauthorized creation (temporarily allowing `RepositoryAdmin` bypass until the dedicated Takyon Release GitHub App is registered); `staging` and `production` environments accept deployments from `main` only, with manual approval required for `production`.
