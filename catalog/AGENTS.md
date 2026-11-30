# Takyon Trust — Regulatory Control Catalog Rules (`catalog/AGENTS.md`)

- **Canonical Schema:** Every control definition in `catalog/` must conform to `control-definition-v1` (see `docs/architecture/control-mapping-schema.md` and `.agents/skills/takyon-regulatory-mapping/`).
- **Control Families:** All 36 MVP checks belong to one of six families: `CTL-IAM`, `CTL-NET`, `CTL-CMP`, `CTL-DAT`, `CTL-LOG`, `CTL-AI` using stable `TKY-<FAMILY>-<NN>` IDs.
- **Zero Clause Hallucination:** Every regulatory citation under `catalog/mappings/` (`ss712_2025.yaml`, `ccop_2026.yaml`, `mas_trm.yaml`, `iso27001_2022.yaml`) must map strictly to verified Singapore Cyber Trust Mark (SS 712:2025 Tiers 1–5 & Classical/Cloud/OT/AI pillars), CSA CCoP 2026 (Section 12 / Clause 3.3.1), MAS TRM / Notices FSM-N05 & FSM-N06, or ISO/IEC 27001:2022 clauses. Never fabricate clause numbers.
- **Evidence & Retention Alignment:** Every control definition must specify deterministic AWS telemetry sources, pass/fail/conditional thresholds, CB Stage 1/2 sampling guidance, and immutable S3 Evidence Vault retention (`>= 365` days; `1,095` days for MAS TRM / Tier 5 workloads).
