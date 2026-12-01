# Takyon Trust — Hybrid MVP Implementation Specification

*"Audit-ready for Singapore's Cyber Trust Mark, CCoP 2026, and MAS TRM in weeks—not months."*

---

## 1. Product Mission, Deadlines & Day-0 Security Guardrails

- **Brand & Tagline:** **Takyon Trust** — *"Audit-ready for Singapore's Cyber Trust Mark, CCoP 2026, and MAS TRM in weeks—not months."*
- **Target Statutory Deadlines:** Singapore CSA **CCoP 2026 Section 12** (July 29, 2027) and **Cyber Trust Mark SS 712:2025 Tier 5** (December 31, 2027), alongside **MAS TRM / Notices FSM-N05 & FSM-N06** and **ISO/IEC 27001:2022**.
- **Day-0 Security Imperative:** Security is Job Day 0. Every code change, CloudFormation template (`infra/cfn/`), container image, and agentic prompt must pass controlled CI/CD gates (**SAST**, **DAST**, **SCA**, **CycloneDX/SPDX SBOM + provenance signing**, and multi-tier **Unit**, **Integration**, **Smoke**, **E2E**, and **Promptfoo** regression tests) using short-lived OIDC federation—never static long-lived AWS keys. Both local developers and GitHub Actions run identical commands through the root `Makefile`.
- **v1 Scope Discipline:**
  - **Cloud & Region:** Strictly **AWS-only** in `ap-southeast-1` (Singapore). Multi-cloud (Azure/GCP) and third-party HRIS connectors are out of scope for MVP.
  - **Deployment Model:** **Single-tenant per customer AWS account** (`ap-southeast-1`). Every customer deploys the full compliance stack inside their own AWS account with zero shared multi-tenant data aggregation.
  - **IaC Standard:** Modular **CloudFormation YAML** under `infra/cfn/` (`takyon-collector.yaml`, `takyon-conformance-pack.yaml`) with zero state-file overhead, StackSets readiness for customer-owned AWS Organizations, and full **BYO sovereignty parameters** (`ExistingKmsKeyArn`, `PermissionsBoundaryArn`, `ExistingCollectorRoleArn`, `ExistingExecutionRoleArn`, `VpcId`, `PrivateSubnetIds`, `SecurityGroupIds`).
  - **Execution & Safety Mode:** Strictly **read-only posture discovery + human-gated remediation drafting** in MVP. No automated mutations to customer production resources.

---

## 2. Single-Tenant Two-Layer Architecture & True Sovereignty

```text
+-----------------------------------------------------------------------------------+
|               CUSTOMER AWS ACCOUNT (SINGLE-TENANT — ap-southeast-1)               |
|    Optional BYO: KMS CMK · Permissions Boundary · IAM Roles · VPC/Subnets/SGs     |
|                                                                                   |
|  LAYER 1: DETERMINISTIC IN-ACCOUNT SENSOR & WORM EVIDENCE VAULT                   |
|  +-----------------------+     +-------------------+     +---------------------+  |
|  | AWS Config / Security | --> |   boto3 Sensor    | --> | Customer S3 Vault   |  |
|  | Hub / Inspector / IAM |     | Engine (Read-Only)|     | (KMS CMK + WORM)    |  |
|  +-----------------------+     +-------------------+     +---------------------+  |
|                                          | Sanitized Control Summaries & Digests  |
|                                          v (Zero Raw Secrets / Policy JSON / PII) |
|  LAYER 2: GOVERNED BEDROCK AGENTCORE REASONING & CB AUDITOR PLANE                 |
|  +-----------------------+     +-------------------+     +---------------------+  |
|  | Bedrock AgentCore     | --> | Cedar Authz Policy| --> |  Bedrock Guardrails |  |
|  | MCP Gateway (Tools)   |     | (Deny Mutations)  |     |  (PII / NRIC Mask)  |  |
|  +-----------------------+     +-------------------+     +---------------------+  |
+-----------------------------------------------------------------------------------+
```

### Layer 1: Deterministic Customer In-Account Sensor & Evidence Vault (`ap-southeast-1`)

1. **CloudFormation Onboarding Stack (`infra/cfn/takyon-collector.yaml`):**
   - Deploys in the customer's AWS account (and optionally via StackSets across member accounts within the customer's own AWS Organization).
   - Supports full customer-owned **BYO Sovereignty** via CloudFormation `Parameters` and `Conditions`:
     - `ExistingKmsKeyArn`: uses customer's CMK instead of provisioning a new KMS key.
     - `PermissionsBoundaryArn`: attaches corporate IAM permissions boundary to every stack-created IAM role.
     - `ExistingCollectorRoleArn` / `ExistingExecutionRoleArn`: binds directly to pre-provisioned customer IAM roles and skips IAM role creation.
     - `VpcId`, `PrivateSubnetIds`, `SecurityGroupIds`: attaches workloads to the customer's existing private subnets, security groups, and PrivateLink VPC endpoints.
   - Provisions a customer-owned **S3 Evidence Vault** encrypted with KMS CMK (annual auto-rotation when created), `aws:SecureTransport: false` denied, S3 Block Public Access enabled, and S3 Object Lock (WORM) configured.
   - Deploys a starter **AWS Config Conformance Pack** (`infra/cfn/takyon-conformance-pack.yaml`) and optionally attaches to the customer's **AWS Config Organization Aggregator**.
2. **Deterministic Collector Engine (`app/collector/`):**
   - Executes read-only deterministic checks inside the customer's account across all **6 Core Control Families** (`CTL-IAM`, `CTL-NET`, `CTL-CMP`, `CTL-DAT`, `CTL-LOG`, `CTL-AI`) using AWS Config Advanced SQL queries, Security Hub CSPM, IAM Access Analyzer, Inspector2, GuardDuty, CloudTrail, and read-only `boto3` APIs.
   - Writes raw JSON snapshots and proofs directly to the customer's S3 Evidence Vault with SHA-256 checksums.

### Zero-Data-Egress Boundary

- Raw secret values, KMS key material, full IAM policy JSONs, private network IP topologies, raw vulnerability CVE dumps, and customer PII/NRIC **never** leave the customer's AWS account.
- Sanitized control evaluation records passed to the in-account reasoning/audit plane contain **only sanitized evaluation summaries**: `account_alias_hash`, `region`, `control_id`, `family`, `status` (`PASS | FAIL | DRIFT | ERROR`), `severity`, `resource_counts`, `evidence_sha256`, `local_s3_uri`, `evaluated_at`, and `framework_mappings`.

### Layer 2: Governed Amazon Bedrock AgentCore Reasoning & Audit Plane (`ap-southeast-1`)

1. **AgentCore Runtime (`app/agentcore/runtime/`):** Runs isolated in-account microVM sessions for:
   - **Cross-Service Root-Cause Triage:** Correlates related failures across IAM, Network, Compute, Data, Logging, and AI controls.
   - **Stage 1 Policy vs. Stage 2 Posture Gap Analysis:** Compares customer-uploaded SOPs / ISO 27001 SoA against live AWS control states to auto-complete overlapping SS 712:2025 / CCoP 2026 controls and isolate gaps.
   - **Remediation & CAR Composer:** Drafts tailored CloudFormation / IAM least-privilege diffs, CISO executive summaries, and Certification Body (CB) Corrective Action Request (CAR) responses.
2. **AgentCore Gateway + Cedar Policy Engine (`app/agentcore/gateway/`, `app/agentcore/policies/`):**
   - Exposes backend actions as governed **MCP tools** (`query_sanitized_control_states`, `get_regulatory_cross_mapping`, `analyze_stage1_policy_document`, `draft_cfn_remediation_diff`, `compile_cb_evidence_narrative`).
   - Enforces external **Cedar Policies** before every tool call to guarantee account-scoped isolation, `ap-southeast-1` region lock, and a hard `forbid` on any mutating AWS action or raw secret access.
3. **AgentCore Identity & Bedrock Guardrails:**
   - Uses **AgentCore Identity** for short-lived, session-scoped STS credentials (zero static keys).
   - Uses **Bedrock Guardrails** in `ap-southeast-1` (zero model data retention) for prompt-injection filtering and Singapore NRIC/FIN/PII redaction.

---

## 3. Complete Core Control Catalog (36 `TKY-*` Checks Across 6 Families)

| Control ID | Control Name | Target Risk / Enforcement Objective | Primary Compliance Mappings |
| :--- | :--- | :--- | :--- |
| **CTL-IAM-01** | Root Account Hardening & MFA | Enforce root account locks, zero access keys, mandatory hardware/TOTP MFA. | SS 712:2025 Tier 1; CCoP 2026 12.1; MAS TRM 11.1 |
| **CTL-IAM-02** | Dormant Credential & Key Rotation | Detect access keys and IAM users inactive >90 days; enforce 90-day key rotation. | SS 712:2025 Tier 2; CCoP 2026 12.2; ISO 27001 A.9.4 |
| **CTL-IAM-03** | Least-Privilege Wildcard Elimination | Identify policies granting `Action: "*"` or `Resource: "*"` on sensitive APIs. | SS 712:2025 Tier 3; CCoP 2026 12.1.3; MAS TRM 11.1.3 |
| **CTL-IAM-04** | External Trust Boundary Guardrails | Validate `sts:AssumeRole` trust policies for explicit `ExternalId` / `PrincipalOrgID`. | SS 712:2025 Tier 4; CCoP 2026 3.3.1; ISO 27001 A.13.2 |
| **CTL-IAM-05** | Service Account / Interactive Misuse | Block interactive console logins for non-human deployment/service accounts. | SS 712:2025 Tier 3; CCoP 2026 12.1; MAS TRM 11.2 |
| **CTL-IAM-06** | IdP Federation & Mandatory SSO | Mandate SAML 2.0 / OIDC enterprise IdP federation; disallow local IAM user creation. | SS 712:2025 Tier 5; CCoP 2026 12.1.2; MAS TRM 11.1.1 |
| **CTL-IAM-07** | Mandatory IAM Resource Tagging | Mandate `Owner`, `Environment`, and `DataClassification` tags on all IAM roles/users. | SS 712:2025 Tier 2; ISO 27001 A.8.1 |
| **CTL-NET-01** | Public Admin Port Elimination | Block inbound `0.0.0.0/0` rules for SSH (22), RDP (3389), and DB ports across Security Groups. | SS 712:2025 Tier 1; CCoP 2026 12.3; MAS TRM 10.1 |
| **CTL-NET-02** | Multi-Tier Subnet Isolation | Guarantee public subnets contain only ALBs/NAT GWs; app/DB tiers strictly in private subnets. | SS 712:2025 Tier 2; CCoP 2026 12.3.2; ISO 27001 A.13.1 |
| **CTL-NET-03** | Data Perimeter SCP Enforcement | Enforce AWS Organizations SCPs restricting API traffic to approved org principals/VPCEs. | SS 712:2025 Tier 5; CCoP 2026 3.3.1; MAS TRM 10.2 |
| **CTL-NET-04** | Edge WAF Protection | Ensure all public internet-facing endpoints are protected by AWS WAFv2 managed rule sets. | SS 712:2025 Tier 3; CCoP 2026 12.3.4; MAS TRM 10.1.4 |
| **CTL-NET-05** | Egress Network & DNS Firewalling | Restrict outbound VPC traffic using AWS Network Firewall and Route 53 DNS Firewall rules. | SS 712:2025 Tier 4; CCoP 2026 12.3.1; ISO 27001 A.13.1.2 |
| **CTL-NET-06** | PrivateLink Endpoint Enclosure | Mandate AWS PrivateLink for intra-service AWS API access to eliminate public internet exposure. | SS 712:2025 Tier 4; MAS TRM 10.2.1 |
| **CTL-CMP-01** | Vulnerability Remediation SLAs | Enforce Inspector2 SLAs: Critical CVEs remediated within 7–14 days, High within 30 days. | SS 712:2025 Tier 3; CCoP 2026 12.4; MAS TRM 9.1 |
| **CTL-CMP-02** | SSM Patch Baseline Compliance | Verify all EC2 instances match corporate Systems Manager (SSM) approved patch baselines. | SS 712:2025 Tier 2; CCoP 2026 12.4.1; ISO 27001 A.12.6 |
| **CTL-CMP-03** | Immutable Image & ECR Hygiene | Enforce ECR tag immutability, vulnerability scan-on-push, and hardened base AMIs. | SS 712:2025 Tier 4; CCoP 2026 12.4.3 |
| **CTL-CMP-04** | Metadata & Host Hardening | Require IMDSv2 (token hop limit=1) on all EC2 instances; block unencrypted root disks. | SS 712:2025 Tier 2; CCoP 2026 12.4.2; MAS TRM 9.2 |
| **CTL-CMP-05** | Direct Bastion Elimination | Eliminate SSH key bastions in favor of fully audited AWS Systems Manager Session Manager. | SS 712:2025 Tier 3; CCoP 2026 12.1.4; MAS TRM 11.1.4 |
| **CTL-CMP-06** | Runtime EDR & Security Monitoring | Ensure Inspector/GuardDuty runtime monitoring agent active on all compute nodes/Fargate. | SS 712:2025 Tier 5; CCoP 2026 12.5; ISO 27001 A.12.4 |
| **CTL-DAT-01** | Public Data Exposure Lockdown | Block all public access at AWS account-level S3 settings and RDS/EBS snapshot levels. | SS 712:2025 Tier 1; CCoP 2026 12.6; MAS TRM 8.1 |
| **CTL-DAT-02** | Data-at-Rest KMS CMK Encryption | Enforce Customer Managed Keys (KMS CMK) for S3, RDS, DynamoDB, EBS, and EFS encryption. | SS 712:2025 Tier 2; CCoP 2026 12.6.2; ISO 27001 A.10.1 |
| **CTL-DAT-03** | KMS Key Custody & Rotation | Mandate annual KMS CMK auto-rotation and least-privilege key policy access lists. | SS 712:2025 Tier 3; CCoP 2026 12.6.3; MAS TRM 8.2 |
| **CTL-DAT-04** | Plaintext Secret Exposure Audit | Scan environment variables, S3, and code for hardcoded secrets; enforce Secrets Manager. | SS 712:2025 Tier 3; CCoP 2026 12.6.1; ISO 27001 A.10.1.2 |
| **CTL-DAT-05** | Transport Layer Security Enforcement | Deny unencrypted HTTP/TLS <1.2 connections on S3, CloudFront, ALBs, and API Gateways. | SS 712:2025 Tier 2; CCoP 2026 12.6.4; MAS TRM 8.3 |
| **CTL-DAT-06** | Ransomware Vault Lock Protection | Require AWS Backup policies with immutable WORM Vault Lock for critical state backups. | SS 712:2025 Tier 4; CCoP 2026 12.7; ISO 27001 A.12.3 |
| **CTL-LOG-01** | Multi-Region CloudTrail Integrity | Enforce multi-region AWS CloudTrail with log validation enabled and S3 KMS encryption. | SS 712:2025 Tier 1; CCoP 2026 12.5.1; MAS TRM 12.1 |
| **CTL-LOG-02** | Config Recorder Global Coverage | Guarantee AWS Config recording active across all regions for all supported resource types. | SS 712:2025 Tier 2; CCoP 2026 12.5.2; ISO 27001 A.12.4.1 |
| **CTL-LOG-03** | Immutable Audit Log Retention | Enforce S3 Object Lock retention (365 days minimum; up to 3 years for MAS TRM alignment). | SS 712:2025 Tier 3; CCoP 2026 12.5.3; MAS TRM 12.2 |
| **CTL-LOG-04** | Threat Detection Activation | Verify AWS GuardDuty threat detection enabled across all accounts and key feature sets. | SS 712:2025 Tier 2; CCoP 2026 12.5.4; ISO 27001 A.12.4.3 |
| **CTL-LOG-05** | Security Hub & Real-time Alerts | Confirm Security Hub integration with EventBridge for real-time CRITICAL finding alerts. | SS 712:2025 Tier 3; CCoP 2026 12.5.5; MAS TRM 12.3 |
| **CTL-LOG-06** | Network Traffic & DNS Audit Trails | Mandate VPC Flow Logs and Route 53 Resolver DNS Query Logs delivered to centralized S3. | SS 712:2025 Tier 4; CCoP 2026 12.5.6; ISO 27001 A.13.1.1 |
| **CTL-AI-01** | Shadow AI Model Inventory | Discover all deployed Bedrock custom models, SageMaker endpoints, and EC2 AI workloads. | SS 712:2025 AI Pillar; CCoP 2026 12.8; MAS TRM AI Annex |
| **CTL-AI-02** | AI Agent Role Boundary | Enforce explicit IAM execution boundaries and session policies on Bedrock Agent roles. | SS 712:2025 AI Pillar; CCoP 2026 12.8.1; ISO 27001 A.9.2 |
| **CTL-AI-03** | Bedrock Guardrail Enforcement | Validate active Bedrock Guardrails for prompt injection, safety filters, and NRIC/PII masking. | SS 712:2025 AI Pillar; CCoP 2026 12.8.2; MAS TRM AI Annex |
| **CTL-AI-04** | AI Network & Key Perimeter | Restrict SageMaker/Bedrock VPC endpoints, enforce KMS CMK on model artifacts & storage. | SS 712:2025 AI Pillar; CCoP 2026 12.8.3 |
| **CTL-AI-05** | Prompt & Invocation Audit Logs | Enforce full payload and invocation logging for Bedrock and LLM endpoints to S3/CloudWatch. | SS 712:2025 AI Pillar; CCoP 2026 12.8.4; MAS TRM 12.1 |

---

## 4. Five-Tier Testing Pyramid & Definition of Done

1. **Level 1 — Unit & Policy Tests (`tests/unit/`, `tests/cedar_policy_tests/`):** Pure functional tests of 36 `TKY-*` rules, zero-egress sanitizer, SHA-256 hashing, and Cedar policy `DENY` assertions (`<30s`).
2. **Level 2 — Integration Tests (`tests/integration/`):** `pytest` + official **AWS Emulator** (primary fast local/CI AWS API backend on `127.0.0.1:9297`, isolated account `000000000000`, TLS verified) with `moto` fallback for `501 Not Implemented` compliance APIs, validating in-account execution, BYO KMS/IAM/VPC CloudFormation conditions, S3 Vault writes, Config SQL queries, and MCP tool contracts.
3. **Level 3 — Promptfoo Agentic & Red-Team Evals (`tests/evals/promptfooconfig.yaml`):** Prompt injection, jailbreak, NRIC/FIN leak prevention, zero hallucinated clauses, valid CloudFormation diff syntax.
4. **Level 4 — Full-Stack E2E Tests (`tests/e2e/`):** Ephemeral `ap-southeast-1` sandbox account with seeded drift fixtures across all 6 families + AWS Audit Manager assessment publish, `CreateAssessmentReport`, and `ValidateAssessmentReportIntegrity` verification.
5. **Level 5 — Post-Deploy Smoke & Canary (`tests/smoke/`):** Liveness, TLS, Guardrail ping, OIDC token check, and 1-control canary verification.

---

## 5. Canonical Repository Layout

```text
takyon-audit-platform/
├── AGENTS.md
├── Makefile
├── pyproject.toml
├── uv.lock
├── .agents/
│   └── skills/
├── .github/
│   ├── dependabot.yml
│   └── workflows/
│       ├── pr-checks.yml
│       ├── security-and-test.yml
│       ├── release.yml
│       └── post-deploy-verification.yml
├── docs/
│   ├── ANTIGRAVITY_MVP_SPEC.md
│   ├── ai-assisted-dev.md
│   └── architecture/
│       ├── design-doc.md
│       └── control-mapping-schema.md
├── infra/
│   ├── AGENTS.md
│   ├── cfn/
│   │   ├── takyon-collector.yaml
│   │   └── takyon-conformance-pack.yaml
│   └── guard/
│       ├── takyon-security.guard
│       └── takyon-security_tests.yaml
├── catalog/
│   ├── AGENTS.md
│   └── mappings/
├── app/
│   ├── collector/
│   │   ├── AGENTS.md
│   │   └── src/
│   │       └── runners/
│   ├── agentcore/
│   │   ├── AGENTS.md
│   │   ├── gateway/
│   │   ├── policies/
│   │   ├── runtime/
│   │   └── prompts/
│   └── audit-manager/
│       ├── AGENTS.md
│       └── src/
└── tests/
    ├── unit/
    ├── integration/
    ├── e2e/
    ├── smoke/
    ├── cedar_policy_tests/
    ├── fixtures/
    └── evals/
        ├── package.json
        └── promptfooconfig.yaml
```
