# Takyon Trust — Bedrock AgentCore & Cedar Rules (`app/agentcore/AGENTS.md`)

- **Single-Tenant In-Account Execution (`ap-southeast-1`):** AgentCore Runtime, MCP Gateway, Cedar policy evaluation, and Amazon Bedrock inference run strictly in `ap-southeast-1` inside the customer's single-tenant environment with zero model data retention and support for customer BYO execution roles (`ExistingExecutionRoleArn`), KMS keys (`ExistingKmsKeyArn`), and private VPC endpoints.
- **Cedar Deny-By-Default Authorization (`app/agentcore/policies/`):**
  - Every MCP tool exposed through `app/agentcore/gateway/` must be explicitly authorized in Cedar (`gateway_authz.cedar`).
  - Maintain unconditional `forbid` rules blocking any mutating AWS API call (`action.is_mutating == true`) and any raw secret access (`action.accesses_raw_secrets == true`).
  - Enforce `principal.account_id == resource.account_id`, `principal.aws_region == "ap-southeast-1"`, and `principal.session_authenticated == true`.
  - Every policy change requires automated Cedar `DENY` & `PERMIT` unit tests under `tests/cedar_policy_tests/`.
- **Bedrock Guardrails & Zero Hallucination:**
  - Every Bedrock invocation must attach a Bedrock Guardrail configured for prompt-injection filtering and Singapore NRIC/FIN/credential redaction.
  - Prompts under `app/agentcore/prompts/` must ground every cited `TKY-*` control ID and regulatory clause strictly in deterministic JSON tool outputs—never free-form fabrication.
  - Remediation drafting is human-gated (maker-checker diffs only; zero direct writes to customer AWS resources).
- **Mandatory Gates:** Any change to `app/agentcore/` or `tests/evals/` must pass `make evals` (Promptfoo compliance + adversarial red-team suite) and receive a STRIDE review via `takyon-threat-composer-ai`.
