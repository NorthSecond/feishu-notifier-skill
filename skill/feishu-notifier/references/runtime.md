# Runtime

Use a local `stdio` MCP server. Keep long-lived credentials in your MCP configuration under `[mcp_servers.feishu-notifier.env]`.

**Claude Code:** Add to your MCP configuration.
**Codex:** Add to `~/.codex/config.toml`.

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
```

Required variables:

- `FEISHU_APP_ID`
- `FEISHU_APP_SECRET`

Optional defaults:

- `FEISHU_DEFAULT_RECEIVE_ID`
- `FEISHU_DEFAULT_TEMPLATE_ID`
- `FEISHU_RECEIVE_ID_TYPE` defaults to `open_id`
- `FEISHU_TEMPLATE_VERSION` defaults to `1.0.0`

Do not store or hardcode `tenant_access_token`. The server exchanges `FEISHU_APP_ID` and `FEISHU_APP_SECRET` for a temporary token on every send.

If `FEISHU_DEFAULT_RECEIVE_ID` or `FEISHU_DEFAULT_TEMPLATE_ID` is not set, pass `receive_id` or `template_id` in the `send_feishu` tool call.

