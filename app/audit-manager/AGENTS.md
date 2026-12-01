# Takyon Trust — AWS Audit Manager Publisher Rules (`app/audit-manager/AGENTS.md`)

- **Purpose (Stage 1):** Publish Takyon's deterministic findings to the customer's **own** AWS Audit Manager (`ap-southeast-1`) so Certification Body (CB) auditors review evidence natively — there is no custom portal or web UI in Stage 1.
- **Custom Singapore Frameworks:** Register SS 712:2025 (Tiers 1–5 & Cloud/OT/AI pillars), CSA CCoP 2026 (Section 12 / Clause 3.3.1), and MAS TRM / FSM-N05 & FSM-N06 as Audit Manager custom frameworks generated from `catalog/` (never hand-typed clause IDs).
- **Evidence Import:** Use `BatchImportEvidenceToAssessmentControl` (max 50 items per call) with `s3ResourcePath` pointing at the customer's KMS-encrypted, Object-Locked S3 Evidence Vault. Import **curated, deduplicated** evidence snapshots only — never stream raw high-volume CloudTrail/Config data (cost control, see FinOps skills).
- **Signed Reports:** Export with `CreateAssessmentReport` and always verify with `ValidateAssessmentReportIntegrity` before handing to auditors.
- **Single-Tenant & BYO Sovereignty:** Runs inside the customer's account; honor `ExistingKmsKeyArn` (Audit Manager encryption), `ExistingExecutionRoleArn`, `PermissionsBoundaryArn`, and private VPC endpoints. Never include raw secrets, KMS material, full IAM policy JSONs, private IP topologies, or NRIC/PII in imported evidence.
- **FinOps Gate:** Estimate Audit Manager + Config + Security Hub per-customer monthly cost with the vendored `estimating-aws-workload-costs` / `cost-regression-check` skills before adding new evidence sources or assessment frequency.
- **Testing:** Cover with `moto`/stubbed `auditmanager` clients in `tests/unit/` and `tests/integration/`; run `make lint` and `make test` before pushing.
