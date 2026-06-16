# credential-server 部署指南

本示例用于给 `examples/mcp/python-client/prod_client.py` 提供凭证接口。生产环境应优先复用 ISV 自有的密钥管理、配置中心、KMS 或内部网关能力。

## 1. 安装

```bash
cd skills/tbsg-waimai-open-integration/examples/mcp/credential-server
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## 2. 配置

```bash
cp .env.example .env
vim .env
```

`.env` 只应存在于受控服务端，不要提交到仓库。

## 3. 启动测试

```bash
export $(grep -v '^#' .env | xargs)
.venv/bin/python3 server.py
```

另开终端验证：

```bash
curl http://127.0.0.1:8100/health
curl -H "Authorization: Bearer <your-random-secret-token>" \
  http://127.0.0.1:8100/api/mcp/credentials
```

## 4. 客户端对接

```bash
export TBSG_GATEWAY_URL="https://open.shop.ele.me/OpenMcp/openapi/order/query/mcp/stream"
export CREDENTIAL_API_URL="http://127.0.0.1:8100/api/mcp/credentials"
export CREDENTIAL_API_TOKEN="<your-random-secret-token>"

python3 ../python-client/prod_client.py list
```

## 生产改造建议

- 不要将凭证接口直接暴露到公网。
- 凭证接口需要鉴权、限流、审计和来源控制。
- 日志不要输出 Authorization、appSecret、token 明文。
- 建议接入 KMS、配置中心或内部密钥管理系统。
