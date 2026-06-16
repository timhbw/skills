"""
淘宝闪购订单 MCP 客户端 - 生产凭证服务版

来源：order-mcp/prod_client.py。
用途：演示生产环境中通过后端凭证服务动态获取 appKey/appSecret/token，
避免把敏感凭证写入客户端代码或 Agent 配置。

环境变量：
    TBSG_GATEWAY_URL       openMCP 网关地址
    CREDENTIAL_API_URL     凭证获取接口
    CREDENTIAL_API_TOKEN   凭证接口认证 token，可选
    CREDENTIAL_TTL         凭证缓存秒数，默认 300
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
CREDENTIAL_API_URL = os.environ.get("CREDENTIAL_API_URL", "")
CREDENTIAL_API_TOKEN = os.environ.get("CREDENTIAL_API_TOKEN", "")
CREDENTIAL_TTL = int(os.environ.get("CREDENTIAL_TTL", "300"))


class CredentialStore:
    def __init__(self, api_url: str, api_token: str = "", ttl: int = 300):
        self.api_url = api_url
        self.api_token = api_token
        self.ttl = ttl
        self.app_key = ""
        self.app_secret = ""
        self.token = ""
        self._fetched_at = 0.0

    @property
    def expired(self) -> bool:
        return time.time() - self._fetched_at > self.ttl

    async def ensure(self):
        if self.app_key and not self.expired:
            return
        await self.fetch()

    async def fetch(self):
        headers = {}
        if self.api_token:
            auth = self.api_token if self.api_token.lower().startswith("bearer ") else f"Bearer {self.api_token}"
            headers["Authorization"] = auth

        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(self.api_url, headers=headers)
            response.raise_for_status()
            body = response.json()

        data = body.get("data", body)
        self.app_key = data["appKey"]
        self.app_secret = data["appSecret"]
        self.token = data["token"]
        self._fetched_at = time.time()


class TbsgMcpClient:
    def __init__(self, gateway_url: str, cred_store: CredentialStore):
        self.gateway_url = gateway_url
        self._creds = cred_store

    def _sign(self, tool_name: str, timestamp: str, arguments_json: str) -> str:
        raw = f"{self._creds.app_key}{tool_name}{timestamp}{self._creds.token}{arguments_json}{self._creds.app_secret}"
        return hashlib.sha256(raw.encode()).hexdigest()

    def _call_headers(self, tool_name: str, arguments_json: str) -> dict:
        ts = str(int(time.time() * 1000))
        rid = f"{uuid.uuid4().hex.upper()}|{ts}"
        return {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "User-Agent": "openmcp",
            "app_key": self._creds.app_key,
            "token": self._creds.token,
            "timestamp": ts,
            "req-id": rid,
            "signature": self._sign(tool_name, ts, arguments_json),
        }

    def _list_headers(self) -> dict:
        return {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "User-Agent": "openmcp",
            "app_key": self._creds.app_key,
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
        await self._creds.ensure()
        body = {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
        result = await self._post_sse(self._list_headers(), body)
        if result and "result" in result:
            return result["result"].get("tools", [])
        if result and "error" in result:
            raise RuntimeError(f"Remote error: {result['error']}")
        return []

    async def call_tool(self, name: str, arguments: dict | None = None) -> dict:
        await self._creds.ensure()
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


def _check_env():
    missing = []
    if not GATEWAY_URL:
        missing.append("TBSG_GATEWAY_URL")
    if not CREDENTIAL_API_URL:
        missing.append("CREDENTIAL_API_URL")
    if missing:
        print(f"缺少环境变量: {', '.join(missing)}", file=sys.stderr)
        sys.exit(1)


def _make_client() -> TbsgMcpClient:
    _check_env()
    creds = CredentialStore(CREDENTIAL_API_URL, CREDENTIAL_API_TOKEN, CREDENTIAL_TTL)
    return TbsgMcpClient(GATEWAY_URL, creds)


async def main():
    if len(sys.argv) < 2:
        print("用法:")
        print("  python3 prod_client.py list")
        print('  python3 prod_client.py call <tool_name> [arguments_json]')
        sys.exit(1)

    client = _make_client()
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
