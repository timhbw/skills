# examples

本目录放置可运行示例代码，供 Agent 在用户要求 demo、最小 Adapter、联调脚本或代码落地时引用。

代码来源和安全化处理见 `CODE-SOURCES.md`。

## canyin-mcp-adapter-demo.js

一个单文件 Node.js 最小 Adapter demo，不依赖第三方 npm 包。

包含能力：

- `GET /health`：健康检查。
- `GET /tools`：返回可用 Tool 列表。
- `POST /tools/orders/get`：平台 HTTP Tool 查询订单示例。
- `GET /tools/users/current`：查询授权主体示例。
- `POST /mcp`：简化 JSON-RPC MCP 风格入口，支持 `tools/list` 和 `tools/call`。
- mock 模式：默认开启，不需要真实凭证。
- 真实网关模式：配置环境变量后调用淘宝闪购 openMCP 网关。

### 本地 mock 模式

```bash
node skills/tbsg-waimai-open-integration/examples/mcp/canyin-mcp-adapter-demo.js
```

健康检查：

```bash
curl http://127.0.0.1:8787/health
```

获取工具列表：

```bash
curl http://127.0.0.1:8787/tools
```

通过 HTTP Tool 查询订单：

```bash
curl -X POST http://127.0.0.1:8787/tools/orders/get \
  -H 'Content-Type: application/json' \
  -d '{"orderId":"demo-order-1"}'
```

通过 JSON-RPC 风格入口调用订单 Tool：

```bash
curl -X POST http://127.0.0.1:8787/mcp \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"eleme.order.getOrder","arguments":{"orderId":"demo-order-1"}}}'
```

### 真实网关模式

真实网关模式只应在 SaaS/ISV 受控服务端运行。不要把真实凭证提交到仓库或配置到智能体平台。

```bash
MOCK_MODE=false \
TBSG_GATEWAY_URL='https://open.shop.ele.me/OpenMcp/openapi/order/query/mcp/stream' \
TBSG_APP_KEY='<your-app-key>' \
TBSG_APP_SECRET='<your-app-secret>' \
TBSG_TOKEN='<your-access-token>' \
node skills/tbsg-waimai-open-integration/examples/mcp/canyin-mcp-adapter-demo.js
```

## 使用约束

这个 demo 用于理解链路和联调，不是生产方案。进入生产前需要补齐上游鉴权、凭证存储、多租户、token 刷新、错误映射、审计日志、限流熔断和数据脱敏。

## python-client

`python-client/local_client_sanitized.py` 是本地联调脱敏版 Python 客户端，适合验证签名、SSE 解析和 Tool 行为。

`python-client/prod_client.py` 是生产动态凭证版客户端，凭证通过后端接口获取并按 TTL 缓存。

```bash
cd skills/tbsg-waimai-open-integration/examples/mcp/python-client
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

本地联调：

```bash
export TBSG_GATEWAY_URL="https://ppe-open.shop.ele.me/OpenMcp/openapi/order/query/mcp/stream"
export TBSG_APP_KEY="<your-app-key>"
export TBSG_APP_SECRET="<your-app-secret>"
export TBSG_TOKEN="<your-access-token>"

.venv/bin/python local_client_sanitized.py list
```

生产动态凭证：

```bash
export TBSG_GATEWAY_URL="https://open.shop.ele.me/OpenMcp/openapi/order/query/mcp/stream"
export CREDENTIAL_API_URL="http://127.0.0.1:8100/api/mcp/credentials"
export CREDENTIAL_API_TOKEN="<your-random-secret-token>"

.venv/bin/python prod_client.py list
```

## credential-server

`credential-server/` 是凭证分发服务脱敏示例，用于说明生产环境不要把平台凭证写入客户端代码或 Agent 配置。部署说明见 `credential-server/deploy.md`。
