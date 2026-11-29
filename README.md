# Takyon Trust — Audit Platform (`takyon-audit-platform`)

Automated compliance checks, read-only cloud posture evidence collection, regulatory cross-mapping, and verifiable audit readiness for Singapore Cyber Trust Mark (SS 712:2025), CCoP 2026, and MAS TRM (`ap-southeast-1`).

## Repository Governance

- **Branching model:** Trunk-based development on `main`. All non-`main` branches must use a Conventional Commits prefix (`feat/`, `fix/`, `docs/`, `style/`, `refactor/`, `perf/`, `test/`, `build/`, `ci/`, `chore/`, `revert/`) followed by a lowercase slug — enforced by GitHub Rulesets, required PR checks, and `.githooks/pre-push`.
- **Commit standard:** All commits and PR titles must follow [Conventional Commits](https://www.conventionalcommits.org/) (`<type>[optional (scope)][!]: <description>`) — enforced by GitHub Rulesets, required PR checks, and `.githooks/commit-msg`. Enable local hooks once per clone with:
  ```bash
  git config core.hooksPath .githooks
  ```
- **Protected `main` branch:** Direct pushes, force pushes, and branch deletions are blocked (including for admins). All changes go through pull requests with passing status checks, linear history, squash merges, and resolved review threads.
- **Audit traceability:** Every PR into `main` must link a valid Takyon Trust monday.com ticket URL in its description (boards `18441854782` or `18441855983`) and reference that ticket ID in the PR title (persisted into the squash commit on `main`). When `MONDAY_API_TOKEN` is configured as a repository secret, CI also verifies ticket existence and active status against the monday.com API.
- **Supply-chain hardening:** All third-party GitHub Actions in `.github/workflows/` must be pinned to immutable 40-character commit SHAs (enforced both by CI checks and GitHub's `sha_pinning_required` repository setting).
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
```
