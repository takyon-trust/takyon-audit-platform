---
name: takyon-regulatory-mapping
description: >-
  Use this skill when authoring, updating, or cross-mapping Takyon Trust control definitions
  (catalog/), AWS deterministic check runners (app/collector/), or Certification Body (CB) Stage 1/2
  evidence narratives against Singapore Cyber Trust Mark (SS 712:2025 Tiers 1-5 & Classical/Cloud/OT/AI
  pillars), CSA CCoP 2026 (Section 12 & Clause 3.3.1), MAS TRM / Notices FSM-N05 & FSM-N06, and
  ISO/IEC 27001:2022.
---

# Takyon Regulatory Mapping & Control Authoring

Follow this procedure whenever adding or modifying control definitions in `catalog/`, mapping AWS posture checks to Singapore compliance frameworks, or authoring CB Stage 1/2 auditor evidence payloads.

## Hard Invariants

1. **Zero Hallucinated Clauses:** Every regulatory citation (`SS 712:2025`, `CCoP 2026`, `MAS TRM`, `FSM-N05`, `FSM-N06`, `ISO/IEC 27001:2022`) must come strictly from verified catalog entries in [references/control-catalog-36.md](./references/control-catalog-36.md) or authoritative framework sources—never invent clause numbers.
2. **Single-Tenant Sovereignty & Zero Egress:** Evidence pointers reference the customer's own KMS-encrypted, Object-Locked (WORM) S3 Evidence Vault in `ap-southeast-1` (supporting customer-owned `ExistingKmsKeyArn`, `PermissionsBoundaryArn`, pre-provisioned IAM roles, and private VPC endpoints). Sanitized evaluation results must never include raw secret values, KMS key material, full IAM policy JSONs, private IP topologies, or Singapore NRIC/FIN/PII.
3. **Hard Statutory Deadlines:**
   - **July 29, 2027:** CSA CCoP 2026 Section 12 (interconnected systems).
   - **December 31, 2027:** Cyber Trust Mark SS 712:2025 Tier 5 mandate under CCoP Clause 3.3.1.

## Workflow

1. **Select Control Family & ID:** Assign a stable ID across the six MVP families (`CTL-IAM`, `CTL-NET`, `CTL-CMP`, `CTL-DAT`, `CTL-LOG`, `CTL-AI`) using `TKY-<FAMILY>-<NN>`. Consult [references/control-catalog-36.md](./references/control-catalog-36.md) for all 36 starter definitions.
2. **Author Against Canonical Schema:** Structure every YAML/JSON definition in `catalog/` strictly per `control-definition-v1` in [references/schemas.md](./references/schemas.md), including:
   - `scope_eligibility`: Cyber Trust preparedness tiers (`[1..5]`) and technology pillars (`CLASSICAL_IT`, `CLOUD`, `OT`, `AI`).
   - `regulatory_mappings`: Exact clauses across `cyber_trust_ss712_2025`, `csa_ccop_2026`, `mas_trm_2021`, `mas_notices`, and `iso_27001_2022`.
   - `telemetry_sources`: Real read-only AWS APIs (`boto3`, AWS Config Aggregator/SQL, Security Hub CSPM, IAM Access Analyzer, Inspector2, GuardDuty, CloudTrail).
   - `evaluation_logic`: Deterministic `pass_condition`, `conditional_pass` (exception tag + expiry), and `fail_condition`.
   - `cb_auditor_evidence`: Artifact type, CB Stage 2 sampling guidance, retention (`>= 365` days; `1,095` days for Tier 5 / MAS TRM), and immutable S3 Vault path template.
   - `remediation`: Strictly `GUIDED_MAKER_CHECKER` (never autonomous production mutation).
3. **Validate Sanitized Output Contract:** Verify that collector outputs conform to the Zero-Egress Control Evaluation Result schema in [references/schemas.md](./references/schemas.md), recording `evidence_proof.payload_sha256` and `kms_key_id_hash` (supporting BYO KMS keys).
4. **Verify Before PR:**
   - Run `make lint` and `make test` to ensure unit, integration, and smoke tests pass.
   - If the change updates AgentCore prompts or regulatory narratives, also run `make evals` (Promptfoo) to verify zero fabricated clause citations.
