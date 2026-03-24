#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import socket
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any


SERVER_NAME = "feishu-notifier"
SERVER_VERSION = "0.1.0"
DEFAULT_PROTOCOL_VERSION = "2025-11-25"
TOKEN_URL = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
MESSAGE_URL = "https://open.feishu.cn/open-apis/im/v1/messages"


@dataclass(frozen=True)
class Settings:
    app_id: str
    app_secret: str
    default_receive_id: str | None
    default_template_id: str | None
    receive_id_type: str
    template_version: str


def _require_env(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise ValueError(f"Missing required environment variable: {name}")
    return value


def load_settings() -> Settings:
    return Settings(
        app_id=_require_env("FEISHU_APP_ID"),
        app_secret=_require_env("FEISHU_APP_SECRET"),
        default_receive_id=os.environ.get("FEISHU_DEFAULT_RECEIVE_ID"),
        default_template_id=os.environ.get("FEISHU_DEFAULT_TEMPLATE_ID"),
        receive_id_type=os.environ.get("FEISHU_RECEIVE_ID_TYPE", "open_id"),
        template_version=os.environ.get("FEISHU_TEMPLATE_VERSION", "1.0.0"),
    )


def _require_str(arguments: dict[str, Any], name: str) -> str:
    value = arguments.get(name)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Missing required argument: {name}")
    return value


def _optional_str(arguments: dict[str, Any], name: str) -> str | None:
    value = arguments.get(name)
    if value is None:
        return None
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Argument must be a non-empty string: {name}")
    return value


def _link_url(arguments: dict[str, Any]) -> dict[str, str] | None:
    value = arguments.get("link_url")
    if value is None:
        return None
    if not isinstance(value, dict):
        raise ValueError("Argument must be an object: link_url")

    allowed_keys = {"url", "pc_url", "android_url", "ios_url"}
    extra_keys = set(value) - allowed_keys
    if extra_keys:
        raise ValueError(f"Unsupported link_url keys: {sorted(extra_keys)}")

    parsed: dict[str, str] = {}
    for key, item in value.items():
        if not isinstance(item, str) or not item.strip():
            raise ValueError(f"link_url.{key} must be a non-empty string")
        parsed[key] = item

    return parsed


def _post_json(
    url: str,
    payload: dict[str, Any],
    headers: dict[str, str] | None = None,
) -> dict[str, Any]:
    merged_headers = {"Content-Type": "application/json; charset=utf-8"}
    if headers:
        merged_headers.update(headers)

    request = urllib.request.Request(
        url=url,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers=merged_headers,
        method="POST",
    )

    try:
        with urllib.request.urlopen(request) as response:
            body = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Feishu HTTP {exc.code}: {body}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Feishu network error: {exc.reason}") from exc

    try:
        return json.loads(body)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Feishu returned invalid JSON: {body}") from exc


def _get_tenant_access_token(settings: Settings) -> str:
    response = _post_json(
        TOKEN_URL,
        {"app_id": settings.app_id, "app_secret": settings.app_secret},
    )
    if response.get("code") != 0:
        raise RuntimeError(f"Feishu auth failed: {response}")

    token = response.get("tenant_access_token")
    if not isinstance(token, str) or not token:
        raise RuntimeError(f"Feishu auth response missing tenant_access_token: {response}")
    return token


def _build_content(
    *,
    title: str,
    subtitle: str,
    content: str,
    tag: str,
    template_id: str,
    template_version: str,
    link_url: dict[str, str] | None,
) -> dict[str, Any]:
    template_variable: dict[str, Any] = {
        "title": title,
        "sub_title": subtitle,
        "tag": tag,
        "content": content,
        "footnote": f"Send From: {socket.gethostname()}",
        "is_disable_link": not (link_url and link_url.get("url")),
    }
    if link_url and link_url.get("url"):
        template_variable["link_url"] = link_url

    return {
        "type": "template",
        "data": {
            "template_id": template_id,
            "template_version_name": template_version,
            "template_variable": template_variable,
        },
    }


def send_feishu(arguments: dict[str, Any]) -> dict[str, Any]:
    settings = load_settings()
    title = _require_str(arguments, "title")
    subtitle = _require_str(arguments, "subtitle")
    content = _require_str(arguments, "content")
    tag = arguments.get("tag", "Finish")
    if not isinstance(tag, str) or not tag.strip():
        raise ValueError("Argument must be a non-empty string: tag")

    receive_id = _optional_str(arguments, "receive_id") or settings.default_receive_id
    if not receive_id:
        raise ValueError(
            "Missing receive_id. Pass receive_id or set FEISHU_DEFAULT_RECEIVE_ID."
        )

    template_id = _optional_str(arguments, "template_id") or settings.default_template_id
    if not template_id:
        raise ValueError(
            "Missing template_id. Pass template_id or set FEISHU_DEFAULT_TEMPLATE_ID."
        )

    link_url = _link_url(arguments)
    token = _get_tenant_access_token(settings)
    message_content = _build_content(
        title=title,
        subtitle=subtitle,
        content=content,
        tag=tag,
        template_id=template_id,
        template_version=settings.template_version,
        link_url=link_url,
    )
    response = _post_json(
        f"{MESSAGE_URL}?receive_id_type={settings.receive_id_type}",
        {
            "receive_id": receive_id,
            "msg_type": "interactive",
            "content": json.dumps(message_content, ensure_ascii=False),
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    if response.get("code") != 0:
        raise RuntimeError(f"Feishu send failed: {response}")

    return {
        "message_id": response.get("data", {}).get("message_id"),
        "receive_id": receive_id,
        "template_id": template_id,
    }


def _tool_definition() -> dict[str, Any]:
    return {
        "name": "send_feishu",
        "title": "Send Feishu Notification",
        "description": (
            "Send a Feishu template-card notification using app credentials from "
            "the MCP server environment."
        ),
        "annotations": {
            "title": "Send Feishu Notification",
            "destructiveHint": False,
            "idempotentHint": False,
            "readOnlyHint": False,
            "openWorldHint": True,
        },
        "inputSchema": {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "subtitle": {"type": "string"},
                "content": {"type": "string"},
                "tag": {"type": "string"},
                "receive_id": {"type": "string"},
                "template_id": {"type": "string"},
                "link_url": {
                    "type": "object",
                    "properties": {
                        "url": {"type": "string"},
                        "pc_url": {"type": "string"},
                        "android_url": {"type": "string"},
                        "ios_url": {"type": "string"},
                    },
                    "additionalProperties": False,
                },
            },
            "required": ["title", "subtitle", "content"],
            "additionalProperties": False,
        },
    }


def _response(request_id: Any, result: dict[str, Any]) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": request_id, "result": result}


def _error(request_id: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}}


def _handle_request(
    message: dict[str, Any],
    ready: bool,
) -> tuple[dict[str, Any] | None, bool]:
    method = message.get("method")
    request_id = message.get("id")
    params = message.get("params") or {}

    if method == "initialize":
        protocol_version = params.get("protocolVersion") or DEFAULT_PROTOCOL_VERSION
        return (
            _response(
                request_id,
                {
                    "protocolVersion": protocol_version,
                    "capabilities": {"tools": {"listChanged": False}},
                    "serverInfo": {
                        "name": SERVER_NAME,
                        "title": "Feishu Notifier",
                        "version": SERVER_VERSION,
                    },
                },
            ),
            True,
        )

    if method == "notifications/initialized":
        return None, True

    if method == "ping":
        return _response(request_id, {}), ready

    if not ready:
        return _error(request_id, -32002, "Server not initialized"), ready

    if method == "tools/list":
        return _response(request_id, {"tools": [_tool_definition()]}), ready

    if method == "tools/call":
        tool_name = params.get("name")
        arguments = params.get("arguments") or {}
        if tool_name != "send_feishu":
            return _error(request_id, -32602, f"Unknown tool: {tool_name}"), ready

        try:
            result = send_feishu(arguments)
            return (
                _response(
                    request_id,
                    {
                        "content": [
                            {
                                "type": "text",
                                "text": json.dumps(result, ensure_ascii=False),
                            }
                        ],
                        "isError": False,
                    },
                ),
                ready,
            )
        except Exception as exc:
            return (
                _response(
                    request_id,
                    {
                        "content": [{"type": "text", "text": str(exc)}],
                        "isError": True,
                    },
                ),
                ready,
            )

    if method and method.startswith("notifications/"):
        return None, ready

    return _error(request_id, -32601, f"Method not found: {method}"), ready


def _write_message(message: dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(message, ensure_ascii=False, separators=(",", ":")) + "\n")
    sys.stdout.flush()


def main() -> int:
    ready = False
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue

        try:
            message = json.loads(line)
        except json.JSONDecodeError as exc:
            print(f"Invalid JSON-RPC message: {exc}", file=sys.stderr)
            continue

        response, ready = _handle_request(message, ready)
        if response is not None:
            _write_message(response)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

