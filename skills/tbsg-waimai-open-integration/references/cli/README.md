# CLI 诊断模块

开放平台 CLI 工具子包，占位。

## 定位

面向本地联调、验收前自检和问题复现，把签名生成、请求构造、响应解析、错误定位做成可重复执行的命令行能力。它不替代 MCP/OpenAPI 接入文档，而是把“怎么确认链路真的通了”工具化。

计划覆盖：

- 命令行诊断工具。
- 签名生成与请求构造。
- openMCP / OpenAPI 调用验证。
- 错误码和链路排障自动化。

## 计划模块

| 模块 | 说明 |
| --- | --- |
| `mcp:doctor` | 检查 Adapter 配置、网关连通性、`tools/list`、`tools/call`、请求头完整性 |
| `mcp:sign` | 根据 appKey、toolName、timestamp、token、argumentsJson 生成签名并解释参与签名的字段 |
| `openapi:sign` | 传统 OpenAPI/H5 签名或 JWT 诊断，避免与 MCP signature 混用 |
| `redact` | 对日志、请求、验收材料做 token、Authorization、订单敏感信息脱敏 |
| `report` | 输出联调报告，沉淀 req-id、Tool、参数摘要、错误码和耗时 |

## 与其他子模块的关系

- MCP 协议和 Adapter 规则来自 `../mcp/`。
- OpenAPI/H5 规则后续来自 `../openapi/`。
- CLI 的输出格式应反哺 `evals/` 和上线前核查 checklist。
