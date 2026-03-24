# Configuration

## Recommended: local stdio MCP in Codex

This repository is designed for a local `stdio` MCP server. That keeps the setup small and avoids running a separate HTTP service.

Add a block like this to `~/.codex/config.toml`:

```toml
[mcp_servers.feishu-notifier]
type = "stdio"
command = "python3"
args = ["/absolute/path/to/feishu-notifier-mcp/skill/feishu-notifier/scripts/server.py"]

[mcp_servers.feishu-notifier.env]
FEISHU_APP_ID = "cli_xxx"
FEISHU_APP_SECRET = "xxx"
FEISHU_DEFAULT_RECEIVE_ID = "ou_xxx"
FEISHU_DEFAULT_TEMPLATE_ID = "AA_xxx"
FEISHU_RECEIVE_ID_TYPE = "open_id"
FEISHU_TEMPLATE_VERSION = "1.0.0"
```

Required:

- `FEISHU_APP_ID`
- `FEISHU_APP_SECRET`

Optional but usually practical:

- `FEISHU_DEFAULT_RECEIVE_ID`
- `FEISHU_DEFAULT_TEMPLATE_ID`

If you do not set the two default values, pass `receive_id` and `template_id` in the tool call.

## Why this server uses env-based auth

The server authenticates to Feishu directly. That means the long-lived values belong in the local MCP server environment:

- `FEISHU_APP_ID`
- `FEISHU_APP_SECRET`

The server exchanges them for a temporary `tenant_access_token` on every send. It does not store that token.

## Remote authenticated MCP pattern

This repository does not ship a remote HTTP MCP service, but some users may wrap it behind their own gateway, relay, or team service.

In that case, Codex-side authentication usually looks like this:

```toml
[mcp_servers.feishu-notifier]
type = "http"
url = "https://example.com/mcp/feishu-notifier"
headers = { Authorization = "Bearer your_api_key" }

[mcp_servers.feishu-notifier.http_headers]
Authorization = "Bearer your_api_key"
```

This header-auth pattern matches how authenticated remote MCP services are documented by Zhipu for tools such as Web Reader and ZRead:

- https://docs.bigmodel.cn/cn/coding-plan/mcp/reader-mcp-server
- https://docs.bigmodel.cn/cn/coding-plan/mcp/zread

Use that pattern only when you actually host a remote MCP endpoint. For this project itself, prefer local `stdio`.

## Installing the shipped Codex skill

Symlink the skill into Codex:

```bash
ln -s "/absolute/path/to/feishu-notifier-mcp/skill/feishu-notifier" "$HOME/.codex/skills/feishu-notifier"
```

Then restart Codex.

## Troubleshooting

### Missing `FEISHU_APP_ID` or `FEISHU_APP_SECRET`

The tool will fail immediately with a direct error. Add those values to `[mcp_servers.feishu-notifier.env]`.

### Missing `receive_id` or `template_id`

Either:

- set `FEISHU_DEFAULT_RECEIVE_ID` and `FEISHU_DEFAULT_TEMPLATE_ID`, or
- pass `receive_id` and `template_id` in the tool call

### Feishu API failure

The server returns the raw Feishu failure context as an MCP tool error result. Fix the underlying credential, template, or target issue instead of adding retries.

