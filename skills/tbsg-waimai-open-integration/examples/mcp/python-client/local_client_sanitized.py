"""
淘宝闪购订单 MCP 客户端 - 本地联调脱敏版

来源：order-mcp/local_client.py 与 order-mcp/local_client_order_bathquery.py。
改造：移除硬编码 PPE 凭证，全部改为环境变量；示例订单号改为占位符。

用法：
    export TBSG_GATEWAY_URL="https://ppe-open.shop.ele.me/OpenMcp/openapi/order/query/mcp/stream"
    export TBSG_APP_KEY="<your-app-key>"
    export TBSG_APP_SECRET="<your-app-secret>"
    export TBSG_TOKEN="<your-access-token>"

    python3 local_client_sanitized.py list
    python3 local_client_sanitized.py call eleme.order.getOrder '{"orderId":"<your-order-id>"}'
"""

import asyncio
import hashlib
import json
import os
import sys
import time
import uuid

import httpx


GATEWAY_URL = os.environ.get("TBSG_GATEWAY_URL", "")
APP_KEY = os.environ.get("TBSG_APP_KEY", "")
APP_SECRET = os.environ.get("TBSG_APP_SECRET", "")
TOKEN = os.environ.get("TBSG_TOKEN", "")


class TbsgMcpClient:
    def __init__(
        self,
        gateway_url: str = GATEWAY_URL,
        app_key: str = APP_KEY,
        app_secret: str = APP_SECRET,
        token: str = TOKEN,
    ):
        self.gateway_url = gateway_url
        self.app_key = app_key
        self.app_secret = app_secret
        self.token = token

    def _check_config(self):
        missing = []
        if not self.gateway_url:
            missing.append("TBSG_GATEWAY_URL")
        if not self.app_key:
            missing.append("TBSG_APP_KEY")
        if not self.app_secret:
            missing.append("TBSG_APP_SECRET")
        if not self.token:
            missing.append("TBSG_TOKEN")
        if missing:
            raise RuntimeError(f"missing env: {', '.join(missing)}")

    def _sign(self, tool_name: str, timestamp: str, arguments_json: str) -> str:
        raw = f"{self.app_key}{tool_name}{timestamp}{self.token}{arguments_json}{self.app_secret}"
        return hashlib.sha256(raw.encode()).hexdigest()

    def _call_headers(self, tool_name: str, arguments_json: str) -> dict:
        ts = str(int(time.time() * 1000))
        rid = f"{uuid.uuid4().hex.upper()}|{ts}"
        return {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "User-Agent": "openmcp",
            "app_key": self.app_key,
            "token": self.token,
            "timestamp": ts,
            "req-id": rid,
            "signature": self._sign(tool_name, ts, arguments_json),
        }

    def _list_headers(self) -> dict:
        return {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "User-Agent": "openmcp",
            "app_key": self.app_key,
        }

    async def _post_sse(self, headers: dict, body: dict) -> dict | None:
        last = None
        async with httpx.AsyncClient(timeout=60) as client:
            async with client.stream("POST", self.gateway_url, headers=headers, json=body) as response:
                async for line in response.aiter_lines():
                    if not line.startswith("data:"):
                        continue
                    data_str = line[5:].strip()
                    if not data_str:
                        continue
                    try:
                        last = json.loads(data_str)
                    except json.JSONDecodeError:
                        pass
        return last

    async def list_tools(self) -> list[dict]:
        self._check_config()
        body = {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
        result = await self._post_sse(self._list_headers(), body)
        if result and "result" in result:
            return result["result"].get("tools", [])
        if result and "error" in result:
            raise RuntimeError(f"Remote error: {result['error']}")
        return []

    async def call_tool(self, name: str, arguments: dict | None = None) -> dict:
        self._check_config()
        arguments = arguments or {}
        arguments_json = json.dumps(arguments, ensure_ascii=False, separators=(",", ":"))
        headers = self._call_headers(name, arguments_json)
        body = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {"name": name, "arguments": arguments},
        }
        result = await self._post_sse(headers, body)
        if result and "result" in result:
            return result["result"]
        if result and "error" in result:
            raise RuntimeError(f"Remote error: {result['error']}")
        raise RuntimeError("Empty response from gateway")


async def main():
    if len(sys.argv) < 2:
        print("用法:")
        print("  python3 local_client_sanitized.py list")
        print('  python3 local_client_sanitized.py call <tool_name> [arguments_json]')
        sys.exit(1)

    client = TbsgMcpClient()
    cmd = sys.argv[1]

    if cmd == "list":
        tools = await client.list_tools()
        print(f"共 {len(tools)} 个工具:\n")
        for tool in tools:
            print(f"  {tool['name']}")
            if tool.get("description"):
                print(f"    {tool['description']}")
            schema = tool.get("inputSchema", {})
            props = schema.get("properties", {})
            if props:
                print(f"    参数: {', '.join(props.keys())}")
            print()
        return

    if cmd == "call":
        if len(sys.argv) < 3:
            print("缺少 tool_name", file=sys.stderr)
            sys.exit(1)
        tool_name = sys.argv[2]
        arguments = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
        result = await client.call_tool(tool_name, arguments)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    print(f"未知命令: {cmd}", file=sys.stderr)
    sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
