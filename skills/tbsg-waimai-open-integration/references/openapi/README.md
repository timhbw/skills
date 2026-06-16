# OpenAPI/H5 接入模块

服务商平台 OpenAPI 接入子包，占位。

## 定位

面向淘宝闪购服务商平台传统 OpenAPI 接入，覆盖 H5 SDK、JWT、OpenAPI 调用、支付/订单/账单/回调等非 MCP 链路。它需要与 MCP 子模块保持边界清晰：MCP 走 `tools/list`、`tools/call` 和 openMCP signature；OpenAPI/H5 走对应产品文档定义的鉴权、签名和回调验签。

计划覆盖：

- 淘宝闪购服务商平台传统 OpenAPI 接入。
- H5 SDK / JWT / 支付 / 订单 / 账单 / 回调。
- 示例代码和接入质量检查。
- 常见问题和排障。

## 计划 references

| 文件 | 说明 |
| --- | --- |
| 计划文件 | 说明 |
| --- | --- |
| `01-接入模式选择.md` | 判断 H5 SDK、服务端 OpenAPI、回调、MCP 的边界 |
| `02-H5-SDK与JWT.md` | H5 授权、JWT 生成、前后端边界和安全红线 |
| `03-OpenAPI调用与签名.md` | OpenAPI 请求构造、签名、错误码和重试 |
| `04-支付订单账单回调.md` | 关键业务域接入说明 |
| `05-联调验收与排障.md` | 验收用例、回调验签、日志脱敏和问题定位 |

## 红线

- 不要把 MCP signature 套用到 OpenAPI/H5 链路。
- 不要把 H5 JWT、服务端密钥或回调验签密钥放到前端明文。
- 缺少当前接口文档时，不要虚构字段或错误码。
