# AI-Assisted Development Setup

This workspace is configured for AI-assisted AWS development and STRIDE threat modeling targeting `ap-southeast-1` (Singapore).

## 1. Local Prerequisites (macOS / Homebrew)

```bash
brew install uv awscli
```

Authenticate to AWS using short-lived credentials (never commit static AWS keys):

```bash
aws sso login   # or: aws login
```

## 2. AWS Toolkit for Antigravity IDE / VS Code

Recommended workspace extensions are declared in `.vscode/extensions.json`, including **AWS Toolkit** (`amazonwebservices.aws-toolkit-vscode`).

Install from the command line in Antigravity IDE:

```bash
"/Applications/Antigravity IDE.app/Contents/Resources/app/bin/antigravity-ide" \
  --install-extension amazonwebservices.aws-toolkit-vscode
```

## 3. MCP Servers (Antigravity Plugin: `takyon-aws-dev`)

Install the `takyon-aws-dev` plugin at `~/.gemini/config/plugins/takyon-aws-dev/mcp_config.json` to connect:

- **AWS MCP Server** (`takyon-aws-mcp` via `mcp-proxy-for-aws-cli@2.0.0`, `https://aws-mcp.ap-southeast-1.api.aws/mcp`)
- **AWS Labs Threat Composer AI MCP** (`takyon-threat-composer-ai` pinned to `awslabs/threat-composer@5f3ff9b9e0fc23fb566e311e9c6d6df6cb0ceceb`)

```json
{
  "mcpServers": {
    "takyon-aws-mcp": {
      "command": "/opt/homebrew/bin/uvx",
      "args": [
        "mcp-proxy-for-aws-cli@2.0.0",
        "https://aws-mcp.ap-southeast-1.api.aws/mcp",
        "--region",
        "ap-southeast-1",
        "--metadata",
        "AWS_REGION=ap-southeast-1",
        "--disable-telemetry"
      ],
      "env": {
        "AWS_REGION": "ap-southeast-1"
      }
    },
    "takyon-threat-composer-ai": {
      "command": "/opt/homebrew/bin/uvx",
      "args": [
        "--from",
        "git+https://github.com/awslabs/threat-composer.git@5f3ff9b9e0fc23fb566e311e9c6d6df6cb0ceceb#subdirectory=packages/threat-composer-ai",
        "threat-composer-ai-mcp"
      ],
      "env": {
        "AWS_REGION": "ap-southeast-1"
      }
    }
  }
}
```

*(Tip: add `"--read-only"` to `takyon-aws-mcp.args` whenever you want strictly read-only AWS MCP tool execution.)*
