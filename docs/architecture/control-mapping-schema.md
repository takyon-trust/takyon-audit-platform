# Takyon Trust — Control-Mapping Schema & Starter Check Definitions

> **Aligned to:** Singapore Cyber Trust Mark (SS 712:2025, Tiers 1–5 & Cloud/AI Pillars), CSA CCoP 2026 (Section 12 & Clause 3.3.1), MAS TRM / Notices FSM-N05 & FSM-N06, and ISO/IEC 27001:2022.
> **Deployment Model:** Single-Tenant In-Customer-Account (`ap-southeast-1`) with Customer-Owned BYO KMS, IAM, Permissions Boundary, and VPC Flexibility.

---

## 1. Canonical Control Definition Schema (`control-definition-v1`)

Every check in `catalog/` is authored as a versioned YAML/JSON specification so a single deterministic AWS check satisfies multiple regulatory clauses simultaneously and generates tamper-evident CB Stage 1/2 evidence packets:

```json
{
  "$schema": "https://takyontrust.sg/schemas/control-definition-v1.json",
  "control_id": "TKY-IAM-01",
  "family": "CTL-IAM",
  "title": "Eliminate Long-Lived Static IAM User Access Keys & Enforce Rotation",
  "severity": "CRITICAL",
  "evaluation_mode": "CONTINUOUS_EVENT_AND_SCHEDULED",
  "cadence_minutes": 60,
  "scope_eligibility": {
    "cyber_trust_tiers": [1, 2, 3, 4, 5],
    "technology_pillars": ["CLASSICAL_IT", "CLOUD", "AI"],
    "account_types": ["MANAGEMENT", "SECURITY", "PRODUCTION", "NON_PROD"]
  },
  "regulatory_mappings": {
    "cyber_trust_ss712_2025": [
      { "domain": "Domain 7: Access Control", "clause": "7.2.1", "tier_min": 1 },
      { "domain": "Cloud Pillar: Cloud Identity", "clause": "CLD-ID-02", "tier_min": 3 }
    ],
    "csa_ccop_2026": [
      { "section": "Section 12: Interconnected Systems", "clause": "12.2.1", "deadline": "2027-07-29" },
      { "section": "Section 3: Governance & CTM", "clause": "3.3.1", "deadline": "2027-12-31" }
    ],
    "mas_trm_2021": [
      { "section": "9.2 System & Service Accounts", "clause": "9.2.2" },
      { "section": "9.1 User Access Management", "clause": "9.1.4" }
    ],
    "mas_notices": ["FSM-N06 Clause 4.1 (Administrative & System Accounts)", "FSM-N05"],
    "iso_27001_2022": ["A.5.15", "A.5.17", "A.8.5"]
  },
  "telemetry_sources": [
    { "service": "iam", "api": "GenerateCredentialReport / GetCredentialReport", "primary": true },
    { "service": "config", "rule": "access-keys-rotated", "aggregator_sql": true },
    { "service": "securityhub", "control_id": "IAM.3" },
    { "service": "cloudtrail", "event_filter": "CreateAccessKey, UpdateAccessKey" }
  ],
  "evaluation_logic": {
    "pass_condition": "access_key_1_active == false AND access_key_2_active == false (federated IAM Identity Center / STS roles used)",
    "conditional_pass": "If documented exception tag 'TKY-Exception-ID' exists AND key_age_days <= 90 AND last_used_days <= 30",
    "fail_condition": "Any active IAM user access key with age > 90 days OR unused > 45 days OR lacking owner/exception metadata"
  },
  "cb_auditor_evidence": {
    "artifact_type": "IAM_CREDENTIAL_REPORT_AND_DRIFT_PROOF",
    "sampling_guidance": "100% population check; CB Stage 2 samples top 5 non-compliant or excepted service accounts",
    "retention_days": 1095,
    "immutable_vault_path": "s3://${CUSTOMER_VAULT}/evidence/${ACCOUNT_ID}/CTL-IAM/TKY-IAM-01/${TIMESTAMP}.json"
  },
  "remediation": {
    "mode": "GUIDED_MAKER_CHECKER",
    "workflow": "Create Jira/Slack owner attestation -> Provision IAM Role / Roles Anywhere -> Dry-run disable -> Revoke key"
  }
}
```

---

## 2. Sanitized Control Evaluation Result Schema (Zero-Egress Payload)

All raw proofs stay inside the customer's KMS-encrypted, WORM S3 Evidence Vault. Only sanitized control evaluation summaries are surfaced to the reasoning engine and AWS Audit Manager (the CB auditor review surface):

```json
{
  "evaluation_id": "eval-9f8e7d6c-5b4a-3210-fedc-ba9876543210",
  "account_alias_hash": "sha256:8a9c4f...e12b",
  "region": "ap-southeast-1",
  "control_id": "TKY-IAM-01",
  "family": "CTL-IAM",
  "timestamp_utc": "2026-11-30T03:30:00Z",
  "status": "FAIL",
  "compliance_score_weight": 10,
  "metrics": {
    "total_evaluated": 48,
    "passed": 45,
    "failed": 3,
    "excepted_approved": 0,
    "high_blast_radius_failures": 1
  },
  "evidence_proof": {
    "local_s3_uri": "s3://takyon-evidence-vault-sg-042/evidence/acct-01/TKY-IAM-01/20261130T033000Z.json",
    "payload_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "kms_key_id_hash": "sha256:3c71a9...904d"
  },
  "framework_impact": {
    "cyber_trust_tier_5": "AT_RISK",
    "ccop_2026_sec12": "NON_COMPLIANT",
    "mas_trm_9_2_2": "NON_COMPLIANT"
  }
}
```

---

## 3. AWS Config Aggregator & Advanced SQL Query References

### Query A: Multi-Account NHI & Execution Role Trust/Tag Audit

```sql
SELECT
  accountId,
  awsRegion,
  resourceId,
  resourceName,
  configuration.assumeRolePolicyDocument,
  tags
WHERE
  resourceType = 'AWS::IAM::Role'
  AND resourceName NOT LIKE 'AWSServiceRoleFor%'
```

### Query B: Non-Compliant Security Groups, Unencrypted Volumes & Storage Controls

```sql
SELECT
  accountId,
  awsRegion,
  resourceType,
  resourceId,
  resourceName,
  configuration.compliance.complianceType
WHERE
  resourceType IN (
    'AWS::EC2::SecurityGroup',
    'AWS::EC2::Volume',
    'AWS::S3::Bucket',
    'AWS::RDS::DBInstance',
    'AWS::KMS::Key'
  )
  AND configuration.compliance.complianceType = 'NON_COMPLIANT'
```

*(For the complete 36-control catalog across `CTL-IAM`, `CTL-NET`, `CTL-CMP`, `CTL-DAT`, `CTL-LOG`, and `CTL-AI`, see [docs/ANTIGRAVITY_MVP_SPEC.md](../ANTIGRAVITY_MVP_SPEC.md) and `.agents/skills/takyon-regulatory-mapping/references/control-catalog-36.md`.)*
