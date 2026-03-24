# Feishu Notifier MCP

一个面向 AI 编程助手（Claude Code、Codex）的最小化 Feishu/Lark 通知工具，通过本地 `stdio` MCP server 工作。

[English README](README.md)

这个仓库打包了三部分内容：

- 一个不依赖第三方 Python 包的单文件 `stdio` MCP server
- 一个告诉 AI 助手何时调用该工具的 skill
- 一套 Claude Code 和 Codex 配置示例和说明文档

## 为什么有这个仓库

很多本地环境并没有现成的 `send_feishu.py` 辅助脚本。这个仓库把 MCP server 和 skill 一起打包出来，让 Feishu 通知能力可以跨环境复用。

## 特性

- 仅使用 Python 标准库
- 本地 `stdio` MCP server
- 基于环境变量鉴权，不硬编码密钥
- 支持默认 `receive_id` 和 `template_id`
- 可以直接软链接到 `~/.claude/skills` 或 `~/.codex/skills`
- 提供本地和远程 MCP 配置示例

## 仓库结构

```text
.
├── docs/
│   ├── configuration.md
│   └── security.md
├── examples/
│   ├── mcp-config.remote.toml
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

## 快速开始

### 1. 安装 skill

克隆仓库后，把 skill 软链接到你的 AI 助手：

**Claude Code:**
```bash
ln -s "/path/to/feishu-notifier-mcp/skill/feishu-notifier" "$HOME/.claude/skills/feishu-notifier"
```

**Codex:**
```bash
ln -s "/path/to/feishu-notifier-mcp/skill/feishu-notifier" "$HOME/.codex/skills/feishu-notifier"
```

### 2. 添加 MCP server

**Claude Code (JSON 格式):**

编辑 `~/.claude.json`：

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

**Claude Code (TOML 格式):**

把 [examples/mcp-config.stdio.toml](examples/mcp-config.stdio.toml) 的内容复制到你的 MCP 配置中，然后替换里面的占位符。

**Codex:**

把 [examples/mcp-config.stdio.toml](examples/mcp-config.stdio.toml) 的内容复制到 `~/.codex/config.toml`，然后替换里面的占位符。

必填密钥：

- `FEISHU_APP_ID`
- `FEISHU_APP_SECRET`

可选默认值：

- `FEISHU_DEFAULT_RECEIVE_ID`
- `FEISHU_DEFAULT_TEMPLATE_ID`
- `FEISHU_RECEIVE_ID_TYPE` 默认是 `open_id`
- `FEISHU_TEMPLATE_VERSION` 默认是 `1.0.0`

### 3. 重启 AI 助手

Claude Code 或 Codex 需要开启一个新会话，才能发现新的 MCP server 和 skill。

### 4. 使用 skill

示例：

```text
$feishu-notifier 这个任务完成后发一条飞书通知给我。标题用“训练完成”，副标题用“cdn1 benchmark”，正文总结结果，tag 用 Finish。
```

```text
修完这个问题后飞书通知我。标题：修复完成。副标题：缓存实验。tag：Finish。
```

## 工具接口

MCP server 暴露一个工具：

- `send_feishu(title, subtitle, content, tag?, receive_id?, template_id?, link_url?)`

必填参数：

- `title`
- `subtitle`
- `content`

可选参数：

- `tag`
- `receive_id`
- `template_id`
- `link_url`

`link_url` 必须是一个对象，可以包含：

- `url`
- `pc_url`
- `android_url`
- `ios_url`

## 配置文档

- [配置说明](docs/configuration.md)
- [安全说明](docs/security.md)

配置文档覆盖两类场景：

- 推荐的本地 `stdio` Claude Code 和 Codex 配置方式
- 参考智谱 MCP 文档风格整理的远程带鉴权 MCP 配置示例

## 安全模型

- 只在配置里保存长期 Feishu 应用凭据
- 不存储 `tenant_access_token`
- 每次发送时动态换取临时 token
- 不要提交真实密钥

如果这些密钥曾经出现在别的仓库或配置文件里，建议在公开前先轮换。

## 开发

运行测试：

```bash
python3 -m unittest discover -s tests -v
```

本地做协议 smoke test：

```bash
python3 skill/feishu-notifier/scripts/server.py
```

然后向 stdin 写入 JSON-RPC 消息。

## 关于远程 MCP 鉴权示例

这个仓库实际提供的是本地 `stdio` server，不提供 HTTP MCP gateway。

如果你之后把它包在自己的远程 MCP 网关后面，[docs/configuration.md](docs/configuration.md) 里提供了带 `Authorization` header 的配置示例，因为智谱的 MCP 文档也是按这个思路给远程服务做鉴权配置的。
