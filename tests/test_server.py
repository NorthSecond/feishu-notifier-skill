from __future__ import annotations

import importlib.util
import json
import os
import pathlib
import subprocess
import sys
import unittest
from unittest.mock import patch


ROOT = pathlib.Path(__file__).resolve().parents[1]
SERVER_PATH = ROOT / "skill" / "feishu-notifier" / "scripts" / "server.py"


def load_module():
    spec = importlib.util.spec_from_file_location("feishu_server", SERVER_PATH)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class FeishuNotifierTests(unittest.TestCase):
    def test_load_settings_requires_app_id(self):
        module = load_module()
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(ValueError, "FEISHU_APP_ID"):
                module.load_settings()

    def test_send_feishu_uses_defaults_and_fetches_token(self):
        module = load_module()
        calls = []

        def fake_post(url, payload, headers=None):
            calls.append((url, payload, headers))
            if url.endswith("/tenant_access_token/internal"):
                return {"code": 0, "tenant_access_token": "token-123"}
            return {"code": 0, "data": {"message_id": "om_123"}}

        env = {
            "FEISHU_APP_ID": "app-id",
            "FEISHU_APP_SECRET": "app-secret",
            "FEISHU_DEFAULT_RECEIVE_ID": "ou_123",
            "FEISHU_DEFAULT_TEMPLATE_ID": "AA_123",
        }
        with patch.dict(os.environ, env, clear=True):
            with patch.object(module, "_post_json", side_effect=fake_post):
                result = module.send_feishu(
                    {"title": "Title", "subtitle": "Sub", "content": "Body"}
                )

        self.assertEqual(result["message_id"], "om_123")
        self.assertTrue(calls[0][0].endswith("/tenant_access_token/internal"))
        content = json.loads(calls[1][1]["content"])
        self.assertEqual(content["data"]["template_id"], "AA_123")
        self.assertTrue(content["data"]["template_variable"]["is_disable_link"])

    def test_stdio_initialize_and_list_tools(self):
        messages = [
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2025-11-25",
                    "capabilities": {},
                    "clientInfo": {"name": "test", "version": "1.0"},
                },
            },
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
        ]
        proc = subprocess.run(
            [sys.executable, str(SERVER_PATH)],
            input="\n".join(json.dumps(item) for item in messages) + "\n",
            text=True,
            capture_output=True,
            check=True,
        )
        replies = [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]

        self.assertEqual(replies[0]["result"]["serverInfo"]["name"], "feishu-notifier")
        self.assertFalse(replies[0]["result"]["capabilities"]["tools"]["listChanged"])
        self.assertEqual(replies[1]["result"]["tools"][0]["name"], "send_feishu")

    def test_stdio_call_reports_missing_env(self):
        messages = [
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2025-11-25",
                    "capabilities": {},
                    "clientInfo": {"name": "test", "version": "1.0"},
                },
            },
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {
                    "name": "send_feishu",
                    "arguments": {"title": "T", "subtitle": "S", "content": "C"},
                },
            },
        ]
        proc = subprocess.run(
            [sys.executable, str(SERVER_PATH)],
            input="\n".join(json.dumps(item) for item in messages) + "\n",
            text=True,
            capture_output=True,
            check=True,
            env={},
        )
        replies = [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]
        self.assertTrue(replies[1]["result"]["isError"])
        self.assertIn("FEISHU_APP_ID", replies[1]["result"]["content"][0]["text"])


if __name__ == "__main__":
    unittest.main()

