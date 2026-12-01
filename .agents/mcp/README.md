# Takyon Trust — Repository MCP Server Configuration

This directory stores the version-controlled, pinned Model Context Protocol (MCP) server definitions used for AI-assisted development on `takyon-audit-platform`:

- **`takyon-aws-mcp`:** Pinned `mcp-proxy-for-aws-cli@2.0.0` connecting to the official AWS MCP Server in `ap-southeast-1` (`--disable-telemetry`) for authoritative AWS documentation lookups, API validation, and read-only posture checks.
- **`takyon-threat-composer-ai`:** Pinned to commit `5f3ff9b9e0fc23fb566e311e9c6d6df6cb0ceceb` of `awslabs/threat-composer` (`packages/threat-composer-ai`) for automated STRIDE threat modeling across `infra/cfn/`, `app/collector/`, `app/agentcore/`, and `app/audit-manager/`.

## Prerequisites & Zero-Static-Key Auth

1. Install `uv` (`uvx`) and `awscli` (`brew install uv awscli` on macOS).
2. Authenticate using short-lived credentials only — never static AWS access keys:
   ```bash
   aws sso login   # or: aws login
   ```
3. In Antigravity, register these servers via a global plugin (e.g. `~/.gemini/config/plugins/takyon-aws-dev/mcp_config.json`) or copy the `mcpServers` entries into your MCP client config (`~/.gemini/config/mcp_config.json`). See [docs/ai-assisted-dev.md](../../docs/ai-assisted-dev.md) for full setup details.
