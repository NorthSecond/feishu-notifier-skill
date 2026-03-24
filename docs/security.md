# Security Notes

## What is sensitive

Sensitive values:

- `FEISHU_APP_ID`
- `FEISHU_APP_SECRET`

Potentially sensitive operational defaults:

- `FEISHU_DEFAULT_RECEIVE_ID`
- `FEISHU_DEFAULT_TEMPLATE_ID`

Temporary value that should never be stored:

- `tenant_access_token`

## Publish-safe rules

- Do not commit real secrets to the repository
- Do not place secrets in `SKILL.md`
- Do not hardcode Feishu credentials in `server.py`
- Do not print secrets into prompts, logs, or issue trackers

## Why there is no token cache

This project intentionally avoids token caching to keep the behavior simple and easier to audit:

- app credentials are read from the MCP server environment
- a temporary token is requested from Feishu for each send
- the temporary token is kept in memory only for that request

## Before publishing

If any current Feishu secret has ever been committed to another repository or config file, rotate it before sharing this repository publicly.

## After publishing

Treat public examples as examples only. Keep real values in local Codex config:

- `~/.codex/config.toml`

or in whatever secret-management system you use for the MCP host process.

