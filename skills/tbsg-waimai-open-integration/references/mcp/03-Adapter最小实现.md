# 03-Adapter 最小实现

## Adapter 职责

Adapter 是 SaaS/ISV 服务端中的一层适配能力，不是要求额外部署独立产品。它对上承接 Agent、MCP Client、HTTP Tool 或内部 SDK，对下调用淘宝闪购 openMCP 网关。

核心职责：

| 职责 | 说明 |
| --- | --- |
| 上游接入 | 暴露标准 MCP Server、HTTP Tool API 或内部 SDK |
| 租户映射 | 识别上游调用方、SaaS 租户、商户、门店和授权范围 |
| 凭证管理 | 保存 appKey/appSecret/token，支持刷新、轮换和租户隔离 |
| 签名生成 | 按平台算法生成 `signature` |
| 协议转换 | 将上游 MCP/HTTP 调用转换为下游 JSON-RPC |
| 响应解析 | 处理 JSON 或 `text/event-stream` 响应 |
| 错误映射 | 将下游错误转换为 Agent 和开发者可理解的错误 |
| 审计日志 | 记录上游请求 ID、下游 `req-id`、Tool、参数摘要、耗时和错误码 |
| 上游安全控制 | 鉴权、限流、脱敏、访问范围控制 |

## 新手最小路径

1. 本地跑通 mock Adapter：返回模拟 Tool 列表和模拟订单数据。
2. 接真实 openMCP 网关：配置网关地址、appKey、appSecret、token。
3. 接一个智能体平台：标准 MCP Client 或 HTTP Tool 二选一。
4. 补齐安全能力：上游鉴权、日志脱敏、错误映射、token 更新机制。
5. 扩展生产能力：多租户、多商户、多 Tool、限流、审计和监控。

## 最小函数

Adapter 至少包含：

| 函数 | 作用 |
| --- | --- |
| `compactJson(arguments)` | 把 Tool 参数转成紧凑 JSON，保证签名原文稳定 |
| `createSignature(...)` | 生成 `signature` |
| `callOpenMcp(toolName, arguments)` | 组装 Header、JSON-RPC 请求体并调用 openMCP 网关 |
| `parseMcpJsonRpcResponse(responseText)` | 从 JSON 或 streamable-http 响应中提取 JSON-RPC result/error |

## Node.js 最小代码片段

以下代码用于解释核心逻辑。生产实现不限语言。

如果用户需要完整可运行 demo，优先引用：

```text
examples/mcp/canyin-mcp-adapter-demo.js
```

该 demo 默认 mock 模式运行，包含 `GET /health`、`GET /tools`、`POST /tools/orders/get`、`GET /tools/users/current`、`POST /mcp`，并支持配置环境变量后调用真实 openMCP 网关。

```js
const crypto = require("node:crypto");

function compactJson(value) {
  return JSON.stringify(value || {});
}

function sha256Hex(text) {
  return crypto.createHash("sha256").update(text, "utf8").digest("hex");
}

function createSignature({ appKey, appSecret, token, toolName, timestamp, argumentsJson }) {
  const raw = `${appKey}${toolName}${timestamp}${token}${argumentsJson}${appSecret}`;
  return sha256Hex(raw);
}

function createReqId(timestamp) {
  const uuidHex = crypto.randomUUID().replace(/-/g, "").toUpperCase();
  return `${uuidHex}|${timestamp}`;
}
```

调用下游：

```js
async function callOpenMcp({ gatewayUrl, appKey, appSecret, token, toolName, args }) {
  const timestamp = String(Date.now());
  const argumentsJson = compactJson(args);
  const signature = createSignature({
    appKey,
    appSecret,
    token,
    toolName,
    timestamp,
    argumentsJson,
  });

  const body = {
    jsonrpc: "2.0",
    id: Date.now(),
    method: "tools/call",
    params: {
      name: toolName,
      arguments: args || {},
    },
  };

  const response = await fetch(gatewayUrl, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json, text/event-stream",
      "User-Agent": "openmcp",
      app_key: appKey,
      token,
      timestamp,
      "req-id": createReqId(timestamp),
      signature,
    },
    body: JSON.stringify(body),
  });

  return parseMcpJsonRpcResponse(await response.text());
}
```

解析响应：

```js
function parseMcpJsonRpcResponse(text) {
  const trimmed = text.trim();
  if (!trimmed) return {};

  try {
    return JSON.parse(trimmed);
  } catch {
    // Continue with event-stream parsing.
  }

  const messages = [];
  for (const line of trimmed.split(/\r?\n/)) {
    if (!line.startsWith("data:")) continue;
    const data = line.slice("data:".length).trim();
    if (!data || data === "[DONE]") continue;
    messages.push(JSON.parse(data));
  }
  return messages.length > 0 ? messages[messages.length - 1] : { raw: text };
}
```

## Demo 到生产的改造点

| 能力 | Demo 常见状态 | 生产建议 |
| --- | --- | --- |
| 上游鉴权 | 未内置 | 增加 API Token、OAuth、内部网关鉴权或平台签名 |
| 凭证存储 | 环境变量 | 接入 KMS、配置中心、密钥管理或数据库加密存储 |
| 多租户 | 未内置 | 按租户、商户、门店维护 appKey/token 映射 |
| token 刷新 | 未内置 | 接入授权流程，处理过期、解除授权和重新授权 |
| 错误映射 | 最小返回 | 标准化签名失败、无权限、参数错误、token 失效 |
| 监控审计 | 控制台日志 | 记录请求 ID、`req-id`、Tool、参数摘要、耗时、错误码 |
| 限流熔断 | 未内置 | 增加频率控制、超时、重试和降级 |
| 数据脱敏 | 示例级别 | 对订单号、手机号、地址、用户信息、token 做脱敏 |
