# Feishu Notifier MCP

Minimal Feishu/Lark notification delivery for AI coding assistants (Claude Code, Codex) through a local `stdio` MCP server.

[简体中文 README](README.zh-CN.md)

This repository packages three things:

- A single-file `stdio` MCP server with no third-party Python dependencies
- A skill that tells the model when to call the MCP tool
- Example configuration and setup documentation for Claude Code and Codex

The current implementation is intentionally narrow:

- One tool: `send_feishu`
- One transport: Feishu app credentials -> temporary `tenant_access_token` -> template-card send
- No token cache
- No retry layer
- No fallback transport

## Why This Repo Exists

Many local environments do not already have a `send_feishu.py` helper script. This repo makes Feishu notifications portable across environments by shipping the MCP server and the skill together.

## Features

- Standard-library-only Python implementation
- Local `stdio` MCP server for Claude Code and Codex
- Environment-based authentication with no hardcoded secrets
- Optional default `receive_id` and `template_id`
- Skill bundle ready to symlink into `~/.claude/skills` or `~/.codex/skills`
- Example local and remote MCP configuration snippets

## Repository Layout

```text
.
├── docs/
│   ├── configuration.md
│   └── security.md
├── examples/
│   ├── mcp-config.remote.json
│   ├── mcp-config.remote.toml
│   ├── mcp-config.stdio.json
│   └── mcp-config.stdio.toml
├── skill/
│   └── feishu-notifier/
│       ├── agents/openai.yaml
│       ├── references/runtime.md
│       ├── scripts/server.py
│       └── SKILL.md
├── tests/
│   └── test_server.py
├── .gitignore
├── LICENSE
└── README.md
```

## Quick Start

### 1. Install the skill

Clone this repository, then symlink the shipped skill:

**For Claude Code:**
```bash
ln -s "/path/to/feishu-notifier-mcp/skill/feishu-notifier" "$HOME/.claude/skills/feishu-notifier"
```

**For Codex:**
```bash
ln -s "/path/to/feishu-notifier-mcp/skill/feishu-notifier" "$HOME/.codex/skills/feishu-notifier"
```

### 2. Add the MCP server

**For Claude Code (JSON format):**

Edit `~/.claude.json`:

```json
{
  "mcpServers": {
    "feishu-notifier": {
      "type": "stdio",
      "command": "python3",
      "args": ["/path/to/feishu-notifier-mcp/skill/feishu-notifier/scripts/server.py"],
      "env": {
        "FEISHU_APP_ID": "cli_xxx",
        "FEISHU_APP_SECRET": "xxx",
        "FEISHU_DEFAULT_RECEIVE_ID": "ou_xxx",
        "FEISHU_DEFAULT_TEMPLATE_ID": "AA_xxx"
      }
    }
  }
}
```

**For Claude Code (TOML format):**

Copy the contents of [examples/mcp-config.stdio.toml](examples/mcp-config.stdio.toml) into your MCP configuration and replace the placeholder values.

**For Codex:**

Copy the contents of [examples/mcp-config.stdio.toml](examples/mcp-config.stdio.toml) into `~/.codex/config.toml` and replace the placeholder values.

Required secrets:

- `FEISHU_APP_ID`
- `FEISHU_APP_SECRET`

Optional defaults:

- `FEISHU_DEFAULT_RECEIVE_ID`
- `FEISHU_DEFAULT_TEMPLATE_ID`
- `FEISHU_RECEIVE_ID_TYPE` defaults to `open_id`
- `FEISHU_TEMPLATE_VERSION` defaults to `1.0.0`

### 3. Restart your AI assistant

Claude Code or Codex needs a new session to discover the MCP server and the skill.

### 4. Use the skill

Examples:

```text
$feishu-notifier 这个任务完成后发一条飞书通知给我。标题用“训练完成”，副标题用“cdn1 benchmark”，正文总结结果，tag 用 Finish。
```

```text
修完这个问题后飞书通知我。标题：修复完成。副标题：缓存实验。tag：Finish。
```

## Tool Contract

The MCP server exports one tool:

- `send_feishu(title, subtitle, content, tag?, receive_id?, template_id?, link_url?)`

Required arguments:

- `title`
- `subtitle`
- `content`

Optional arguments:

- `tag`
- `receive_id`
- `template_id`
- `link_url`

`link_url` must be an object with any of:

- `url`
- `pc_url`
- `android_url`
- `ios_url`

## Configuration Docs

- [Configuration Guide](docs/configuration.md)
- [Security Notes](docs/security.md)

The configuration guide includes both:

- Recommended local `stdio` setup for Claude Code and Codex
- Remote authenticated MCP config examples using `Authorization` headers, following the same header-style pattern shown in Zhipu's MCP docs

## Security Model

- Keep only long-lived Feishu app credentials in config
- Never store `tenant_access_token`
- Exchange app credentials for a temporary token on every send
- Do not commit real secrets

If any current secret has already been committed elsewhere, rotate it before publishing.

## Development

Run tests:

```bash
python3 -m unittest discover -s tests -v
```

Run a local protocol smoke test:

```bash
python3 skill/feishu-notifier/scripts/server.py
```

Then write JSON-RPC messages to stdin.

## Notes on MCP Auth Examples

This repository ships a local `stdio` server. It does not ship an HTTP MCP gateway.

For people who deploy the server behind their own remote MCP wrapper, [docs/configuration.md](docs/configuration.md) includes a header-auth example because Zhipu's MCP docs use the same idea for authenticated remote MCP services.
