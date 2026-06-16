# 02-openMCP 协议与签名

本文件描述 SaaS/ISV Adapter 到淘宝闪购 openMCP 网关的下游调用要求。

## 网关与方法

订单服务 openMCP 网关示例：

```text
https://ppe-open.shop.ele.me/OpenMcp/openapi/order/query/mcp/stream
```

该地址示例属于闪购内网/PPE 环境，通常需要 IP 白名单。正式环境地址以平台提供为准。

| JSON-RPC 方法 | 用途 | 请求体示例 |
| --- | --- | --- |
| `tools/list` | 获取当前可用 Tool 列表 | `{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}` |
| `tools/call` | 调用指定 Tool | `{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"eleme.order.getOrder","arguments":{"orderId":"xxx"}}}` |

## streamable-http 响应

Adapter 通过 HTTP POST 调用网关：

- `Content-Type: application/json`
- `Accept: application/json, text/event-stream`

响应可能是：

- `application/json`：直接解析 JSON-RPC。
- `text/event-stream`：逐行读取 `data:` 内容，并解析其中的 JSON-RPC 消息。

Adapter 应以 JSON-RPC 的 `result` 或 `error` 作为下游结果，再映射为上游 Agent 能理解的返回。

## 请求头

获取 Tool 列表时，通常只需要：

| 请求头 | 说明 |
| --- | --- |
| `Content-Type` | `application/json` |
| `Accept` | `application/json, text/event-stream` |
| `User-Agent` | 固定值：`openmcp` |
| `app_key` | 开放平台应用 appKey |

调用 Tool 时，需要：

| 请求头 | 说明 |
| --- | --- |
| `Content-Type` | `application/json` |
| `Accept` | `application/json, text/event-stream` |
| `User-Agent` | 固定值：`openmcp` |
| `app_key` | 开放平台应用 appKey |
| `token` | 商户授权或应用授权后的访问 token |
| `timestamp` | 毫秒级时间戳 |
| `req-id` | 请求唯一标识，推荐 `UUID_HEX|timestamp` |
| `signature` | 按平台签名算法生成 |

可选环境字段：

- `x-env-agent-id`
- `x-env-agent-type`
- `x-env-agent-version`
- `x-env-device-id`
- `x-env-device-type`

## 签名算法

签名原文按以下顺序拼接：

```text
appKey + toolName + timestamp + token + argumentsJson + appSecret
```

再做 SHA-256：

```text
signature = sha256(appKey + toolName + timestamp + token + argumentsJson + appSecret)
```

`argumentsJson` 必须是紧凑 JSON 字符串，不应包含多余空格，并应与实际请求体中的 `params.arguments` 语义一致。

示例：

```json
{"orderId":"xxx"}
```

## 常见误区

- `tools/list` 成功不代表 `tools/call` 可以不带 `token`、`timestamp`、`req-id` 和 `signature`。
- 签名时的 `toolName` 必须和 `tools/call.params.name` 一致。
- 签名时的 `argumentsJson` 和实际发送参数不一致，会导致验签失败。
- `timestamp` 应使用毫秒级时间戳。
- 不同环境的 `appKey`、`appSecret`、`token` 不能混用。
