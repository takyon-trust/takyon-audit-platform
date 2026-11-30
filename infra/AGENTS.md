# Takyon Trust — Infrastructure & IaC Rules (`infra/AGENTS.md`)

- **Canonical Directory Structure:** All CloudFormation YAML templates live exclusively under `infra/cfn/` (e.g., `infra/cfn/takyon-collector.yaml`, `infra/cfn/takyon-conformance-pack.yaml`). Do not create `infra/cloudformation/`. All `cfn-guard` policy-as-code rules and test fixtures live under `infra/guard/`.
- **Single-Tenant Customer-Account Target:** Templates deploy inside each customer's own AWS account in `ap-southeast-1` (StackSets-ready for member accounts inside the *customer's own* AWS Organization). Zero external Terraform state files required for onboarding.
- **Mandatory Customer-Owned BYO Flexibility (True Sovereignty):** Every stack provisioning KMS keys, IAM roles, or VPC-attached workloads must expose optional CloudFormation `Parameters` and `Conditions` so customers can supply their own enterprise-governed resources while preserving secure defaults when omitted:
  - `ExistingKmsKeyArn`: When provided, skip KMS CMK creation (`CreateKmsKey` false) and encrypt the S3 Evidence Vault, logs, and state stores with the customer's CMK. When omitted, create a dedicated CMK with `EnableKeyRotation: true`.
  - `PermissionsBoundaryArn`: When provided, attach `PermissionsBoundary: !Ref PermissionsBoundaryArn` to **every** IAM role created by the stack (otherwise `AWS::NoValue`).
  - `ExistingCollectorRoleArn` / `ExistingExecutionRoleArn`: When provided, skip creating the corresponding IAM role and bind workloads directly to the customer's pre-audited role ARN.
  - `VpcId`, `PrivateSubnetIds`, `SecurityGroupIds`: When provided, attach workloads directly to the customer's existing private subnets, security groups, and PrivateLink VPC endpoints (no public ingress).
- **Non-Negotiable Hardening Baseline:**
  - S3 Evidence Vault must enable `BlockPublicAcls`, `BlockPublicPolicy`, `IgnorePublicAcls`, `RestrictPublicBuckets`, KMS CMK encryption, S3 Object Lock (WORM), and a bucket policy denying `aws:SecureTransport: false`.
  - IAM roles must follow strict least privilege (read-only telemetry APIs + scoped S3 Vault writes; zero `Action: "*"` on `Resource: "*"`).
  - Any cross-account intra-Org role trust must require `aws:PrincipalOrgID` or explicit `sts:ExternalId`.
- **Verification Gate:** Before opening a PR touching `infra/`, run `make cfn-lint`, `make checkov`, and `make cfn-guard` (`ap-southeast-1`), and run a Threat Composer STRIDE review (`takyon-threat-composer-ai`) for any trust-boundary or IAM change.
