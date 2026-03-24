---
name: feishu-notifier
description: Send Feishu or Lark status notifications through a local stdio MCP server. Use when the user explicitly asks for Feishu/Lark alerts, completion notices, failure notices, benchmark summaries, deploy updates, or other task-status notifications, especially in environments that do not already provide a send_feishu helper script.
---

# Feishu Notifier

Use the local `feishu-notifier` MCP server instead of reimplementing Feishu HTTP calls in prompts or ad-hoc scripts.

## Workflow

1. Call the `send_feishu` MCP tool when the user explicitly wants a Feishu/Lark notification.
2. Pass `title`, `subtitle`, and `content`.
3. Pass `tag` when the status matters. Typical values are `Start`, `Finish`, `Error`, and `Warning`.
4. Pass `receive_id` or `template_id` only when the send should bypass the configured defaults.

## Rules

- Keep credentials in `[mcp_servers.feishu-notifier.env]`.
- Never put app secrets or temporary tokens in prompts, repo files, or tool arguments.
- Read `references/runtime.md` only when setting up the MCP server or checking which environment variables are required.
- If the MCP tool reports missing credentials, missing defaults, or a Feishu API error, surface that error directly.
- Do not add fallback transports, retries, token caches, or alternate send paths inside the task.

