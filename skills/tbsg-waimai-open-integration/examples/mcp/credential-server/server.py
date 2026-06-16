"""
MCP 凭证分发服务 - 脱敏示例

来源：order-mcp/credential-server/server.py。
改造：不打印 Authorization、API_TOKEN、appSecret、token 明文，只返回给通过鉴权的受控客户端。
生产环境应优先使用 KMS、配置中心或内部密钥管理系统。
"""

import os
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException


env_file = Path(__file__).parent / ".env"
if env_file.exists():
    for line in env_file.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, _, value = line.partition("=")
            os.environ.setdefault(key.strip(), value.strip())

app = FastAPI(title="MCP Credential Server")

API_TOKEN = os.environ.get("API_TOKEN", "")
CREDENTIALS = {
    "appKey": os.environ.get("TBSG_APP_KEY", ""),
    "appSecret": os.environ.get("TBSG_APP_SECRET", ""),
    "token": os.environ.get("TBSG_TOKEN", ""),
}


def _validate_config():
    missing = []
    if not API_TOKEN:
        missing.append("API_TOKEN")
    for key, value in CREDENTIALS.items():
        if not value:
            missing.append(key)
    if missing:
        raise HTTPException(status_code=500, detail=f"Missing server config: {', '.join(missing)}")


@app.get("/api/mcp/credentials")
async def get_credentials(authorization: str = Header(default="")):
    _validate_config()
    token = authorization.removeprefix("Bearer ").strip()
    if token != API_TOKEN:
        raise HTTPException(status_code=401, detail="Unauthorized")
    return CREDENTIALS


@app.get("/health")
async def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("PORT", "8100"))
    uvicorn.run(app, host="0.0.0.0", port=port)
