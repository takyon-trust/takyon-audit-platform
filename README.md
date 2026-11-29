# Takyon Trust — Audit Platform (`takyon-audit-platform`)

Automated compliance checks, read-only cloud posture evidence collection, regulatory cross-mapping, and verifiable audit readiness for Singapore Cyber Trust Mark (SS 712:2025), CCoP 2026, and MAS TRM (`ap-southeast-1`).

## Repository Governance

- **Branching model:** Trunk-based development on `main`.
- **Protected `main` branch:** Direct pushes, force pushes, and branch deletions are blocked (including for admins). All changes go through pull requests with passing status checks, linear history, squash merges, and resolved review threads.
- **Release gates:** Release tags (`v*`) are immutable; `staging` and `production` environments accept deployments from protected branches only, with manual approval required for `production`.
