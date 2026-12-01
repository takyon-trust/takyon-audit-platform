# Takyon Trust — Repository Agent Guidelines (`AGENTS.md`)

> **Mission:** *"Audit-ready for Singapore's Cyber Trust Mark, CCoP 2026, and MAS TRM in weeks—not months."*

This file defines non-negotiable engineering, security, and sovereignty contracts for AI coding agents working in `takyon-audit-platform`. Subsystem-specific rules live in scoped `AGENTS.md` files (`infra/`, `catalog/`, `app/collector/`, `app/agentcore/`, `app/audit-manager/`), and detailed references live in `docs/` and `.agents/skills/` (loaded on demand).

## 1. Product Scope & Regulatory Deadlines

- **Cloud & Region (Strict MVP Boundary):** Strictly **AWS-only** in **`ap-southeast-1` (Singapore)**. Do not introduce multi-cloud (Azure/GCP) engines or third-party HRIS connectors in MVP.
- **Target Frameworks & Hard Statutory Deadlines:**
  - **CSA CCoP 2026:** Section 12 interconnected systems (**July 29, 2027**) and Cyber Trust Mark Tier 5 mandate under Clause 3.3.1 (**December 31, 2027**).
  - **Singapore Cyber Trust Mark (SS 712:2025):** Tiers 1–5 across Classical, Cloud, OT, and AI pillars.
  - **MAS TRM** & **Notices FSM-N05 / FSM-N06**; **ISO/IEC 27001:2022**.
- **Lean Engineering & FinOps Discipline (>75% Margin Target):** Challenge feature bloat and design every component to be as low-cost as possible in both Takyon and customer AWS accounts:
  - Prefer scale-to-zero serverless primitives (EventBridge + Lambda / on-demand Fargate) over always-on compute.
  - Run baseline 36-control checks deterministically (zero LLM token burn); use Bedrock prompt caching and model tiering in `app/agentcore/`.
  - Publish **curated, deduplicated** evidence snapshots into AWS Audit Manager (`BatchImportEvidenceToAssessmentControl`) instead of noisy raw CloudTrail streams to protect customer AWS bills.
  - Use the vendored AWS FinOps skills (`aws-billing-and-cost-management`, `estimating-aws-workload-costs`, `agents-optimize`, `cost-regression-check`) before introducing new AWS services or polling cadences.
  - Ground all recommendations in real AWS primitives (`boto3`, CloudFormation, IAM, STS, KMS, CloudTrail, AWS Config Aggregator/SQL/Conformance Packs, Security Hub CSPM, IAM Access Analyzer, Inspector2, GuardDuty, Secrets Manager, VPC/WAF/Network Firewall, AWS Audit Manager, Amazon Bedrock AgentCore & Guardrails).

## 2. Single-Tenant Customer-Account Architecture & True Sovereignty

- **Single-Tenant Deployment Model:** Takyon Trust deploys directly inside **each customer's own AWS account (`ap-southeast-1`)** as a fully isolated single-tenant environment—never a shared multi-tenant SaaS collector. Optional multi-account collection via CloudFormation StackSets operates strictly within the *customer's own* AWS Organization.
- **Zero-Data-Egress Boundary:** Raw secret values, KMS key material, full IAM policy JSONs, private network topologies, vulnerability CVE dumps, and customer PII/NRIC **never** leave the customer's AWS account. All raw proofs remain inside the customer's KMS-encrypted, Object-Locked (WORM) S3 Evidence Vault in `ap-southeast-1`.
- **Read-Only MVP & Human Maker-Checker:** Posture discovery is strictly read-only. AgentCore may draft least-privilege IAM or CloudFormation remediation diffs, but **never** mutates customer production AWS resources.
- **Mandatory Customer-Owned BYO Flexibility:** Every CloudFormation template under `infra/cfn/` must work securely out-of-the-box *and* accept optional customer-owned overrides via CloudFormation Parameters & Conditions:
  1. **BYO KMS Key** (`ExistingKmsKeyArn`): Encrypt S3 Vault, logs, and state stores with the customer's existing CMK and skip KMS key creation when supplied.
  2. **BYO IAM Permissions Boundary** (`PermissionsBoundaryArn`): Attach the customer's corporate permissions boundary to every IAM role created by the stack.
  3. **BYO IAM Roles** (`ExistingCollectorRoleArn` / `ExistingExecutionRoleArn`): Accept pre-provisioned customer IAM role ARNs and skip IAM role creation when supplied.
  4. **BYO Networking** (`VpcId`, `PrivateSubnetIds`, `SecurityGroupIds`): Attach collector, runtime, and portal workloads into the customer's existing VPC, private subnets, security groups, and PrivateLink VPC endpoints.

## 3. Day-0 Security & Repository Governance

- **Zero Static AWS Keys:** Authenticate via short-lived OIDC (GitHub Actions CI/CD, AgentCore Identity) or `aws sso login` / `aws login` locally. Never commit AWS access keys, secrets, or `.env` files.
- **IaC Standardization:** All CloudFormation templates live exclusively under **`infra/cfn/`** (never `infra/cloudformation/`). Policy-as-code `cfn-guard` rules live under **`infra/guard/`**.
- **Supply-Chain Hardening:**
  - All GitHub Actions in `.github/workflows/` must be pinned to 40-character immutable commit SHAs.
  - Python runtime and CI dependencies live in `pyproject.toml` (`[project.dependencies]` + `[dependency-groups]`) and are universally SHA-256 hash-locked in `uv.lock`; Checkov runs isolated via pinned `uvx` (`Makefile`); Promptfoo lives in `tests/evals/package.json` (all monitored by Dependabot).
  - Vendored upstream Agent Skills under `.agents/skills/` are pinned by exact upstream commit SHA and verified against `.agents/skills/VENDOR_MANIFEST.json` SHA-256 digests.
- **Git, PR & Traceability Rules:**
  - Branch names must use Conventional Commits prefixes (`feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert/<lowercase-slug>`).
  - Every commit and PR title must follow Conventional Commits and link a valid Takyon Trust monday.com ticket URL (boards `18441854782` or `18441855983`) in the PR description with matching ticket ID in the PR title.
  - Prefer focused **per-subitem PRs**; squash-merge to `main` only after all 5 required CI checks pass (`PR Baseline Check`, `SAST & SCA`, `SBOM (CycloneDX & SPDX)`, `Unit, Integration & Smoke Tests`, `Promptfoo Guardrail Evals`).
- **Unified Local & CI Execution:** Run canonical commands via the root `Makefile` (`make lint`, `make emulator-start`, `make test`, `make emulator-stop`, `make cfn-lint`, `make cfn-guard`, `make checkov`, `make evals`, `make verify`) so local verification matches CI identically. Level 2 integration tests run against the official **AWS Emulator** (`127.0.0.1:9297`, isolated account `000000000000`, TLS verified) with `moto` as a fallback for `501 Not Implemented` compliance APIs.

## 4. MCP Tools, Skills & Canonical References

- **MCP Servers (`.agents/mcp/mcp_config.json` & Global Plugin `takyon-aws-dev`):**
  - Use `takyon-aws-mcp` for authoritative AWS service API validation, documentation lookups, and read-only posture queries (`ap-southeast-1`).
  - Use `takyon-threat-composer-ai` to run and maintain STRIDE threat models whenever adding or modifying collector stacks, AgentCore MCP tools, Cedar policies, or AWS Audit Manager publishing flows.
- **On-Demand Canonical Docs (`docs/`):**
  - Architecture & Design Document: [docs/architecture/design-doc.md](docs/architecture/design-doc.md)
  - MVP Implementation Specification: [docs/ANTIGRAVITY_MVP_SPEC.md](docs/ANTIGRAVITY_MVP_SPEC.md)
  - Control Mapping Schema & 36 Starter Checks: [docs/architecture/control-mapping-schema.md](docs/architecture/control-mapping-schema.md)
  - Local AI-Assisted Dev Setup: [docs/ai-assisted-dev.md](docs/ai-assisted-dev.md)
- **Domain Skills (`.agents/skills/`):** Prefer vendored official AWS (`aws/agent-toolkit-for-aws`, including `aws-emulator` and FinOps skills `aws-billing-and-cost-management`, `estimating-aws-workload-costs`, `agents-optimize`, `cost-regression-check`) and Promptfoo (`promptfoo/promptfoo`) skills alongside Takyon's custom `takyon-regulatory-mapping` and `takyon-pr-delivery` skills.
