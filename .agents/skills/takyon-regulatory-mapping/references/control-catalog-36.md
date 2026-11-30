# Takyon Trust — 36 Core Controls & Singapore Regulatory Cross-Map

> **Statutory Deadlines:** CCoP 2026 Section 12 (**July 29, 2027**) · Cyber Trust Mark SS 712:2025 Tier 5 / CCoP Clause 3.3.1 (**December 31, 2027**) · Primary Region: `ap-southeast-1` (Single-Tenant Customer AWS Account).

## Family 1: Identity, Access & Non-Human Identity Governance (`CTL-IAM`)

| Control ID | Control Name | Primary AWS Telemetry (Read-Only) | Pass / Fail Summary | Primary Regulatory Mappings |
| :--- | :--- | :--- | :--- | :--- |
| `TKY-IAM-01` | Static IAM User Access Keys & Rotation | IAM `GetCredentialReport`, Config `access-keys-rotated`, Security Hub `IAM.3`, CloudTrail `CreateAccessKey` | Zero active static keys (or approved `TKY-Exception-ID` with age <= 90d & used <= 30d) | SS 712:2025 Dom 7 (T1–T5) & Cloud (`CLD-ID-02`); CCoP 2026 Sec 12.2 / 3.3.1; MAS TRM 9.2.2; FSM-N06 4.1; ISO A.5.17 |
| `TKY-IAM-02` | Dormant NHIs, Stale Keys & Unused Roles | IAM Access Analyzer `UnusedAccess`, `GetRole`, `GetAccessKeyLastUsed`, Config `iam-user-unused-credentials-check` | All active keys/roles used within 45d (90d for `RoleType=DR`) | SS 712:2025 Dom 7 (T2–T5); CCoP 2026 Sec 12.2.3; MAS TRM 9.1.5 & 9.2.2; FSM-N06 4.1; ISO A.5.18 |
| `TKY-IAM-03` | Execution & Service Role Ownership & Tagging | Config Aggregator SQL on `AWS::IAM::Role` + Lambda/ECS/EKS/EC2 bindings | 100% of customer-managed roles tagged (`Owner`, `Service`, `Environment`, `DataClassification`) & bound | SS 712:2025 Dom 4 & 7 (T1–T5); CCoP 2026 Sec 12.1; MAS TRM 9.2.2; ISO A.5.9 / A.5.15 |
| `TKY-IAM-04` | Least-Privilege & Wildcard Policy Prevention | IAM Access Analyzer policy validation & unused permissions; Config policy JSON check | Zero customer-managed policies with `Action:"*"` + `Resource:"*"` or unconstrained `iam:PassRole` | SS 712:2025 Dom 7 (T3–T5) & Cloud; CCoP 2026 Sec 12.2.2; MAS TRM 9.1.2; FSM-N06 4.1; ISO A.8.2 |
| `TKY-IAM-05` | Cross-Account & External Trust Guardrails | IAM Access Analyzer `ExternalAccess`; Config SQL on `AssumeRolePolicyDocument` | Zero `Principal:"*"`; external trusts enforce `sts:ExternalId` or `aws:PrincipalOrgID` | SS 712:2025 Dom 7 & 19 (T3–T5); CCoP 2026 Sec 12.2 & 12.3; MAS TRM 9.2.3; ISO A.5.19 |
| `TKY-IAM-06` | NHI Blast-Radius & Interactive Misuse Detection | CloudTrail `AssumeRole`/data events + workload binding correlation | Blast-radius computed for 100% NHIs; zero interactive console logins by machine credentials | SS 712:2025 Dom 7 & 14 (T4–T5); CCoP 2026 Sec 12.7; MAS TRM 9.2.4; ISO A.8.15 |
| `TKY-IAM-07` | Human Workforce Federation & Phishing-Resistant MFA | IAM Identity Center SSO, `GetAccountSummary`, Config `root-account-mfa-enabled` & `iam-user-mfa-enabled` | Root hardware/passkey MFA + zero root keys; human workforce federated with MFA | SS 712:2025 Dom 7 (T1–T5); CCoP 2026 Sec 12.2.1; MAS TRM 9.1.3; FSM-N06 4.2; ISO A.8.5 |

## Family 2: Network Segmentation, Perimeter & Data Boundary (`CTL-NET`)

| Control ID | Control Name | Primary AWS Telemetry (Read-Only) | Pass / Fail Summary | Primary Regulatory Mappings |
| :--- | :--- | :--- | :--- | :--- |
| `TKY-NET-01` | Elimination of Public Admin Ports (SSH/RDP/DB) | EC2 `DescribeSecurityGroups`, Config `incoming-ssh-disabled` & `restricted-common-ports`, Inspector Reachability | Zero `0.0.0.0/0` or `::/0` ingress on ports 22, 3389, 23, 3306, 5432 | SS 712:2025 Dom 9 (T1–T5); CCoP 2026 Sec 12.4; MAS TRM 10.1.2; FSM-N06 4.4; ISO A.8.20 |
| `TKY-NET-02` | Multi-Tier VPC Segmentation & Subnet Isolation | EC2 `DescribeVpcs`/`DescribeSubnets`/`DescribeRouteTables`/`DescribeNetworkAcls` | Prod app/DB workloads strictly in private subnets (no direct IGW route) | SS 712:2025 Dom 9 (T2–T5) & Cloud; CCoP 2026 Sec 12.4.1; MAS TRM 10.1.1; ISO A.8.22 |
| `TKY-NET-03` | Data Perimeter Guardrails (SCPs & RCPs) | Organizations `ListPolicies`/`DescribePolicy` (`SERVICE_CONTROL_POLICY`, `RESOURCE_CONTROL_POLICY`) | Active SCPs/RCPs enforce `aws:PrincipalOrgID` / `aws:SourceVpc` on S3, KMS, STS, Secrets Manager | SS 712:2025 Cloud (`CLD-NET-01`, T4–T5); CCoP 2026 Sec 12.3 & 12.4; MAS TRM Cloud; ISO A.8.22 |
| `TKY-NET-04` | WAF & Edge Perimeter Protection | WAFv2 `ListWebACLs`/`ListResourcesForWebACL`, ELBv2, API Gateway, CloudFront | 100% of internet-facing endpoints attached to WAFv2 WebACL in `BLOCK` mode | SS 712:2025 Dom 9 (T3–T5) & Cloud; CCoP 2026 Sec 12.4.3; MAS TRM 10.1.4; FSM-N06 4.4; ISO A.8.20 |
| `TKY-NET-05` | Centralized Egress Inspection & DNS Firewall | Network Firewall `ListFirewalls`, Route53Resolver `ListFirewallRuleGroups` | Prod egress traverses Network Firewall/inspection appliance; DNS Firewall blocks malicious domains | SS 712:2025 Dom 9 (T4–T5); CCoP 2026 Sec 12.4.2 & 12.7; MAS TRM 10.1.3; ISO A.8.20 / A.8.23 |
| `TKY-NET-06` | Private AWS Service Connectivity (PrivateLink) | EC2 `DescribeVpcEndpoints` for S3, KMS, Secrets Manager, STS, SSM, Bedrock | Sensitive data-plane services accessed via PrivateLink/Gateway VPC endpoints with endpoint policies | SS 712:2025 Cloud (T3–T5); CCoP 2026 Sec 12.4; MAS TRM 10.1.5; ISO A.8.22 |

## Family 3: Compute Hardening, Patch Currency & Vulnerability Management (`CTL-CMP`)

| Control ID | Control Name | Primary AWS Telemetry (Read-Only) | Pass / Fail Summary | Primary Regulatory Mappings |
| :--- | :--- | :--- | :--- | :--- |
| `TKY-CMP-01` | Critical & High CVE Remediation SLAs | Inspector2 `ListFindings` (EC2, ECR, Lambda), Security Hub Inspector controls | Zero unpatched CRITICAL CVEs > 7–14d and HIGH CVEs > 30d in prod | SS 712:2025 Dom 11 (T1–T5); CCoP 2026 Sec 12.5; MAS TRM 11.1.2; FSM-N06 4.3; ISO A.8.8 |
| `TKY-CMP-02` | Automated OS Patch Baseline & SSM Compliance | SSM `DescribeInstancePatchStates`, Config `ec2-managedinstance-patch-compliance-status-check` | 100% running EC2 instances SSM-managed & `COMPLIANT` against approved baselines | SS 712:2025 Dom 11 (T1–T5); CCoP 2026 Sec 12.5.1; MAS TRM 11.1.1; FSM-N06 4.3; ISO A.8.8 |
| `TKY-CMP-03` | Approved Golden AMI & ECR Image Provenance | EC2 `DescribeInstances`, Config `approved-amis-by-id`/`tag`, ECR immutability & scan-on-push | Prod EC2 uses approved golden AMIs (< 90d); ECR immutable tags & scan-on-push | SS 712:2025 Dom 10 (T2–T5); CCoP 2026 Sec 12.5.2; MAS TRM 11.2.1; FSM-N06 4.5; ISO A.8.9 |
| `TKY-CMP-04` | IMDSv2 & Container Runtime Hardening | EC2 `MetadataOptions.HttpTokens`, ECS `DescribeTaskDefinition`, EKS Pod Security | 100% EC2 requires IMDSv2 (`hop limit=1`); zero unapproved privileged/hostNetwork containers | SS 712:2025 Dom 10 & Cloud (T3–T5); CCoP 2026 Sec 12.5; MAS TRM 11.2.3; ISO A.8.9 |
| `TKY-CMP-05` | Bastion Elimination & Audited Interactive Access | EC2 keypairs, SSM `DescribeSessions`, CloudTrail `StartSession` | Interactive shell strictly via SSM Session Manager with encrypted logging; zero public bastions | SS 712:2025 Dom 7 & 10 (T3–T5); CCoP 2026 Sec 12.2 & 12.7; MAS TRM 9.2.4; ISO A.8.15 / A.8.20 |
| `TKY-CMP-06` | Runtime EDR & Workload Security Monitoring | GuardDuty Runtime Monitoring (EC2/ECS/EKS), SSM `DescribeInstanceInformation` | 100% active compute nodes report healthy EDR / GuardDuty Runtime Monitoring | SS 712:2025 Dom 12 (T1–T5); CCoP 2026 Sec 12.5.4; MAS TRM 11.3.1; FSM-N06 4.6; ISO A.8.7 |

## Family 4: Data Protection, Cryptography & Backup Resilience (`CTL-DAT`)

| Control ID | Control Name | Primary AWS Telemetry (Read-Only) | Pass / Fail Summary | Primary Regulatory Mappings |
| :--- | :--- | :--- | :--- | :--- |
| `TKY-DAT-01` | Block Public Access on S3 Buckets & Snapshots | S3Control `GetPublicAccessBlock`, S3 `GetBucketPolicyStatus`, EC2/RDS snapshot visibility | Account-level S3 Block Public Access enabled; zero public buckets or snapshots | SS 712:2025 Dom 8 (T1–T5); CCoP 2026 Sec 12.6.1; MAS TRM 12.1.1; PDPA; ISO A.8.12 |
| `TKY-DAT-02` | Encryption at Rest with Customer-Managed KMS Keys | Config `s3-bucket-server-side-encryption-enabled`, `encrypted-volumes`, `rds-storage-encrypted`, DynamoDB/Secrets Manager | 100% storage encrypted at rest; Tier 4/5 & MAS TRM workloads use KMS CMKs (supports BYO CMK) | SS 712:2025 Dom 8 & 13 (T2–T5); CCoP 2026 Sec 12.6.2; MAS TRM 12.2.1; ISO A.8.24 |
| `TKY-DAT-03` | KMS Key Rotation & Restrictive Custody Policies | KMS `ListKeys`/`GetKeyRotationStatus`/`GetKeyPolicy`, Config `cmk-backing-key-rotation-enabled` | Annual auto-rotation enabled on symmetric CMKs; zero `Principal:"*"` key policies | SS 712:2025 Dom 13 (T3–T5); CCoP 2026 Sec 12.6.3; MAS TRM 12.2.2; ISO A.8.24 |
| `TKY-DAT-04` | Secrets Manager Rotation & Zero Plaintext Secrets | Secrets Manager `ListSecrets`/`DescribeSecret` (metadata only — never `GetSecretValue`), Config check | Prod secrets in Secrets Manager with rotation <= 90d; zero plaintext secrets in env/user-data | SS 712:2025 Dom 7 & 13 (T2–T5); CCoP 2026 Sec 12.2 & 12.6; MAS TRM 9.2.2 & 12.2; ISO A.5.17 / A.8.24 |
| `TKY-DAT-05` | TLS 1.2+ Encryption in Transit | ELBv2 `SslPolicy`, API Gateway `SecurityPolicy`, CloudFront, S3 `aws:SecureTransport` | Zero TLS 1.0/1.1 or HTTP-only listeners; S3 policies deny `aws:SecureTransport == false` | SS 712:2025 Dom 8 & 13 (T2–T5); CCoP 2026 Sec 12.6.4; MAS TRM 12.1.3; ISO A.8.24 |
| `TKY-DAT-06` | Automated Backup, Multi-AZ & WORM Vault Lock | AWS Backup `ListBackupPlans`/`DescribeBackupVault` (`Locked`), RDS Multi-AZ | Prod stateful data covered by AWS Backup with immutable WORM Vault Lock & Multi-AZ | SS 712:2025 Dom 16 (T2–T5); CCoP 2026 Sec 12.8; MAS TRM 13.1.1; ISO A.8.13 |

## Family 5: Continuous Logging, Threat Detection & Incident Readiness (`CTL-LOG`)

| Control ID | Control Name | Primary AWS Telemetry (Read-Only) | Pass / Fail Summary | Primary Regulatory Mappings |
| :--- | :--- | :--- | :--- | :--- |
| `TKY-LOG-01` | Multi-Region CloudTrail & Log File Integrity | CloudTrail `DescribeTrails`/`GetTrailStatus` (`IsMultiRegionTrail`, `LogFileValidationEnabled`, `KmsKeyId`) | Active multi-region trail with SHA-256 log validation, KMS CMK, and S3 Object Lock | SS 712:2025 Dom 14 (T1–T5); CCoP 2026 Sec 12.7.1; MAS TRM 14.1.1; ISO A.8.15 |
| `TKY-LOG-02` | AWS Config Recorder & Aggregator Coverage | Config `DescribeConfigurationRecorders`/`Status`/`Aggregators` | Config recording all supported resources in `ap-southeast-1` + `us-east-1` (IAM) with zero errors | SS 712:2025 Dom 4 & 14 (T2–T5); CCoP 2026 Sec 12.1 & 12.7; MAS TRM 14.1.2; ISO A.8.15 / A.8.16 |
| `TKY-LOG-03` | Centralized Log Retention & Immutability | CloudWatch `DescribeLogGroups`, S3 Lifecycle & Object Lock config | Audit logs retained >= 365d (1,095d for Tier 5 / MAS TRM) in immutable storage | SS 712:2025 Dom 14 (T3–T5); CCoP 2026 Sec 12.7.2; MAS TRM 14.1.3; ISO A.8.15 |
| `TKY-LOG-04` | Amazon GuardDuty Threat Detection Plans | GuardDuty `ListDetectors`/`GetDetector`/`ListFindings` | GuardDuty active with S3, EKS, Runtime, Malware plans; zero unacknowledged HIGH/CRITICAL > 24h | SS 712:2025 Dom 14 & 15 (T2–T5); CCoP 2026 Sec 12.7.3; MAS TRM 14.2.1; ISO A.8.16 |
| `TKY-LOG-05` | Security Hub CSPM & Real-Time Drift Alerting | Security Hub `DescribeHub`/`GetEnabledStandards`, Config Conformance Packs, EventBridge rules | Security Hub active with EventBridge routing CRITICAL/HIGH drift within 5 minutes | SS 712:2025 Dom 14 & 15 (T3–T5); CCoP 2026 Sec 12.7.4; MAS TRM 14.2.2; ISO A.8.16 |
| `TKY-LOG-06` | VPC Flow Logs & DNS Query Logging Coverage | EC2 `DescribeFlowLogs`, Route53Resolver `ListResolverQueryLogConfigs` | 100% prod VPCs stream Flow Logs and DNS Query Logs to immutable encrypted storage | SS 712:2025 Dom 9 & 14 (T3–T5); CCoP 2026 Sec 12.7.1; MAS TRM 14.1.4; ISO A.8.15 |

## Family 6: Cloud & AI Workload Governance (`CTL-AI` — SS 712:2025 AI Pillar)

| Control ID | Control Name | Primary AWS Telemetry (Read-Only) | Pass / Fail Summary | Primary Regulatory Mappings |
| :--- | :--- | :--- | :--- | :--- |
| `TKY-AI-01` | AI/ML Asset, Model & Agent Inventory Discovery | Bedrock `ListCustomModels`/`ListAgents`/`ListKnowledgeBases`/`ListGuardrails`, SageMaker `ListEndpoints`/`Domains` | 100% AI endpoints/agents tagged (`Owner`, `ModelRiskTier`, `DataSensitivity`); zero shadow AI | SS 712:2025 AI Pillar (`AI-GOV-01`, T3–T5); CCoP 2026 Clause 3.9; MAS FEAT / TRM AI; ISO 42001 / 27001 A.5.9 |
| `TKY-AI-02` | AI Agent & Execution Role Least-Privilege Isolation | IAM inspection of Bedrock Agent/KB roles, SageMaker execution roles, EKS Pod Identity | Dedicated per-agent execution role (supports BYO `PermissionsBoundaryArn`); zero wildcard roles | SS 712:2025 AI Pillar (`AI-IAM-02`) & Cloud; CCoP 2026 Clause 3.9 & Sec 12.2; MAS TRM 9.1.2; ISO A.8.2 |
| `TKY-AI-03` | Prompt Injection, Content & PII Guardrails | Bedrock `ListGuardrails`/`GetGuardrail` (`contentPolicyConfig`, `sensitiveInformationPolicyConfig`, `promptAttackConfig`) | Prod Bedrock endpoints attach Guardrail enforcing prompt-attack & NRIC/FIN/PII redaction | SS 712:2025 AI Pillar (`AI-SEC-03`, T4–T5); PDPA; MAS TRM; ISO A.8.12 |
| `TKY-AI-04` | AI Training & KB Data Boundary & Encryption | Bedrock `GetKnowledgeBase`, SageMaker `DescribeEndpointConfig`/`DescribeDomain` (`VpcConfig`, `KmsKeyId`) | Private VPC subnets (no direct internet), KMS CMK encryption, zero external prompt retention | SS 712:2025 AI Pillar (`AI-DAT-04`) & Cloud; CCoP 2026 Sec 12.4 & 12.6; PDPA; ISO A.8.22 / A.8.24 |
| `TKY-AI-05` | Model Invocation Logging & AI Audit Trail | Bedrock `GetModelInvocationLoggingConfiguration`, CloudTrail data events for Bedrock & SageMaker | Invocation logging & CloudTrail AI data events enabled to encrypted immutable storage | SS 712:2025 AI Pillar (`AI-MON-05`) & Dom 14 (T3–T5); CCoP 2026 Sec 12.7; MAS TRM 14.1.1; ISO A.8.15 |
