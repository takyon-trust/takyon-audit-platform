# Takyon Trust — Control Definition & Zero-Egress Result Schemas

## 1. Control Definition Schema (`control-definition-v1`)

Required top-level keys for every YAML/JSON control specification under `catalog/`:

- `$schema`: `"https://takyontrust.sg/schemas/control-definition-v1.json"`
- `control_id`: `TKY-(IAM|NET|CMP|DAT|LOG|AI)-[0-9]{2}`
- `family`: `CTL-IAM | CTL-NET | CTL-CMP | CTL-DAT | CTL-LOG | CTL-AI`
- `title`, `severity` (`CRITICAL | HIGH | MEDIUM | LOW`), `evaluation_mode`, `cadence_minutes`
- `scope_eligibility`: `cyber_trust_tiers` (`[1..5]`), `technology_pillars` (`CLASSICAL_IT | CLOUD | OT | AI`), `account_types`
- `regulatory_mappings`: `cyber_trust_ss712_2025`, `csa_ccop_2026` (with statutory `deadline`), `mas_trm_2021`, `mas_notices`, `iso_27001_2022`
- `telemetry_sources`: list of read-only AWS service APIs / Config rules / Security Hub controls
- `evaluation_logic`: `pass_condition`, `conditional_pass`, `fail_condition`
- `cb_auditor_evidence`: `artifact_type`, `sampling_guidance`, `retention_days` (`>= 365`, `1095` for MAS TRM / Tier 5), `immutable_vault_path`
- `remediation`: `mode: "GUIDED_MAKER_CHECKER"`, `workflow`

## 2. Sanitized Control Evaluation Result Schema (Single-Tenant Zero-Egress)

Allowed fields only (any raw secret, KMS key material, full IAM policy JSON, private IP map, or NRIC/PII is strictly forbidden):

```json
{
  "evaluation_id": "eval-9f8e7d6c-5b4a-3210-fedc-ba9876543210",
  "account_alias_hash": "sha256:8a9c4f...e12b",
  "region": "ap-southeast-1",
  "control_id": "TKY-IAM-01",
  "family": "CTL-IAM",
  "timestamp_utc": "2026-11-30T03:30:00Z",
  "status": "PASS",
  "compliance_score_weight": 10,
  "metrics": {
    "total_evaluated": 48,
    "passed": 48,
    "failed": 0,
    "excepted_approved": 0,
    "high_blast_radius_failures": 0
  },
  "evidence_proof": {
    "local_s3_uri": "s3://customer-takyon-evidence-vault/evidence/acct-01/TKY-IAM-01/20261130T033000Z.json",
    "payload_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "kms_key_id_hash": "sha256:3c71a9...904d",
    "sovereignty_mode": {
      "single_tenant_in_account": true,
      "byo_kms_key": true,
      "byo_iam_role": false,
      "byo_permissions_boundary": true,
      "byo_vpc_networking": true
    }
  },
  "framework_impact": {
    "cyber_trust_tier_5": "COMPLIANT",
    "ccop_2026_sec12": "COMPLIANT",
    "mas_trm_9_2_2": "COMPLIANT"
  }
}
```
