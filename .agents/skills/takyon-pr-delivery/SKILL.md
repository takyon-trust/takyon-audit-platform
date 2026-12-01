---
name: takyon-pr-delivery
description: >-
  Use this skill whenever branching, committing, verifying locally via Makefile, opening a pull
  request, watching CI checks, squash-merging to main, or closing tickets on monday.com in
  takyon-trust/takyon-audit-platform. Enforces Conventional Commits, monday.com PR traceability,
  per-subitem PR discipline, SHA-pinned Actions, BYO sovereignty checks, and the 5-tier testing gates.
---

# Takyon PR & Release Delivery Runbook

Follow this exact procedure for every change in `takyon-trust/takyon-audit-platform`.

## 1. Branching & Local Hook Setup

1. Ensure local git hooks are active once per clone:
   ```bash
   git config core.hooksPath .githooks
   ```
2. Sync `main` cleanly (`git checkout main && git pull --ff-only origin main`).
3. Create a focused **per-subitem** branch using a Conventional Commits prefix and the monday.com item ID:
   ```bash
   git checkout -b <type>/<monday-item-id>-<lowercase-slug>
   ```
   Allowed prefixes: `feat/`, `fix/`, `docs/`, `style/`, `refactor/`, `perf/`, `test/`, `build/`, `ci/`, `chore/`, `revert/`.
4. Mark the target monday.com subitem **Working on it** (subitems board `18441855983`, column `status`).

## 2. Pre-Commit Verification (`Makefile` Parity)

Run the same canonical targets used by GitHub Actions:

```bash
make lint      # Ruff Python lint & Bandit SAST rules (E, F, S)
make test      # pytest tests/unit tests/integration tests/smoke -v
make cfn-lint  # AWS cfn-lint on infra/cfn/ (ap-southeast-1)
make checkov   # Checkov IaC scan on infra/cfn/ and *.tf
make cfn-guard # AWS cfn-guard rules & infra/cfn/ validation
make evals     # Promptfoo guardrail & red-team suite
make verify    # Full pre-PR verification chain
```

### Additional Security & Sovereignty Checklist

- **IaC changes (`infra/cfn/`):** Confirm all templates live under `infra/cfn/` (never `infra/cloudformation/`) and support optional customer-owned BYO parameters (`ExistingKmsKeyArn`, `PermissionsBoundaryArn`, `ExistingCollectorRoleArn`/`ExistingExecutionRoleArn`, `VpcId`/`PrivateSubnetIds`/`SecurityGroupIds`).
- **Supply chain:** Pin any new GitHub Action to a 40-char commit SHA (must also be allowlisted in `allowed_actions: selected`). Keep core Python CI tools SHA-256 hash-locked in `.github/requirements-ci-core.txt`, IaC linters SHA-256 hash-locked in `.github/requirements-ci-iac.txt` (compiled from `.github/requirements-ci-iac.in` via `uv pip compile --generate-hashes`), Promptfoo pinned in `tests/evals/package.json`, and vendored skills recorded in `.agents/skills/VENDOR_MANIFEST.json`.
- **Zero static keys:** Never commit AWS access keys, tokens, or `.env` files. Use short-lived OIDC in CI and `aws sso login` / `aws login` locally.
- **Threat modeling:** For new collector stacks, AgentCore MCP tools, Cedar policies, or AWS Audit Manager publishing flows, run a STRIDE review via the `takyon-threat-composer-ai` MCP server.

## 3. Commits & Pull Request Traceability

1. Use Conventional Commits for every commit and the PR title, including `(#<monday-item-id>)` in the PR title:
   ```text
   <type>(<scope>): <concise summary> (#<monday-item-id>)
   ```
2. Include the clickable Takyon Trust monday.com ticket URL in the PR description (outside HTML comments):
   - Story board: `https://islamaymanelkadis-team-company.monday.com/boards/18441854782/pulses/<story-id>`
   - Subitem board: `https://islamaymanelkadis-team-company.monday.com/boards/18441855983/pulses/<subitem-id>`
3. Watch all **5 required status checks** until green:
   - `PR Baseline Check`
   - `SAST & SCA`
   - `SBOM (CycloneDX & SPDX)`
   - `Unit, Integration & Smoke Tests`
   - `Promptfoo Guardrail Evals`
   ```bash
   gh pr checks <pr-number> --repo takyon-trust/takyon-audit-platform --watch --required
   ```

## 4. Merge, Sync & Ticket Closure

1. Squash-merge and delete the remote feature branch (enforced by ruleset `Protect main branch`):
   ```bash
   gh pr merge <pr-number> --repo takyon-trust/takyon-audit-platform --squash --delete-branch
   ```
2. Fast-forward local `main` and remove the local feature branch:
   ```bash
   git checkout main && git branch -D <branch-name> && git pull --ff-only origin main
   ```
3. Mark the monday.com subitem **Done** (and close the parent story once all subitems are complete) with an audit update referencing the merged PR.
