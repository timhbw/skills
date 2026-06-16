---
name: tbsg-waimai-open-integration
description: >
  淘宝闪购服务商平台集成 Skill，用于 MCP/openMCP、服务商平台 OpenAPI/H5 SDK、平台 CLI 诊断工具、Skill 编写治理的接入路由和任务指导。Use when user mentions 淘宝闪购服务商平台、服务商平台、MCP、openMCP、服务商平台 OpenAPI、H5 SDK、JWT、CLI 诊断、签名排查、接入文档 Skill 化，or asks how to integrate agents/tools with 淘宝闪购服务商平台.
author: tbsg-waimai-open-platform
version: "0.1"
---

# 淘宝闪购服务商平台集成

本入口只负责判断用户要处理的开放平台任务类型，并路由到对应子模块。回答时默认使用中文。

## 路由原则

1. 先保留用户原始术语：接口名、Tool 名、Header、错误码、URL、日志片段、文件路径不要改写。
2. 能明确判断时直接路由，不额外追问。
3. 只有当路由会影响后续做法时，才问一个关键问题。
4. 子模块已经有自己的作业流程时，不要在总入口重复实现细节。
5. 当前只有 MCP 子模块已可用；其他子模块处于规划态时，先说明边界，再用已有资料或通用开放平台经验辅助。

## 子模块状态

| 子模块 | 状态 | 入口 | 适用场景 |
| --- | --- | --- | --- |
| MCP/openMCP | 已可用 | `references/mcp/README.md` | MCP/openMCP、服务商 Adapter、Agent/Coze/Claude Code/Codex 接入、`tools/list`、`tools/call`、签名、联调、排障、上线核查 |
| OpenAPI/H5 | 规划中 | `references/openapi/README.md` | 服务商平台 OpenAPI、H5 SDK、JWT、支付、订单、账单、回调 |
| CLI 诊断 | 规划中 | `references/cli/README.md` | CLI 诊断、签名生成、请求构造、链路探测、错误码定位 |
| Skill 治理 | 规划中 | `references/skill-governance/README.md` | 开放平台知识 Skill 化、references/examples/evals 治理、质量评估 |

## Route Table

| 用户意图 | 触发示例 | 路由 |
| --- | --- | --- |
| MCP 接入 | “淘宝闪购 MCP 怎么接”、"Coze 调订单 Tool"、"Claude Code 能不能直连 openMCP" | `references/mcp/README.md` |
| MCP 协议/签名 | "`tools/list` 成功但 `tools/call` 签名失败"、"`app_key/token/timestamp/signature` 怎么带" | `references/mcp/02-openMCP协议与签名.md` |
| MCP Adapter 代码 | "写一个 Node/Python Adapter demo"、"streamable-http 怎么解析" | `references/mcp/03-Adapter最小实现.md`，完整示例见 `examples/mcp/` |
| MCP 上线核查 | "上线前 review Adapter"、"有没有凭证泄露/越权风险" | `references/mcp/08-接入质量评估.md` |
| 传统 OpenAPI/H5 | "H5 SDK 怎么接"、"JWT 怎么签"、"订单/账单/支付 OpenAPI" | `references/openapi/README.md`，说明仍在规划 |
| CLI 诊断 | "做个命令行验证签名"、"用 CLI 跑 tools/call"、"自动检查 req-id/token" | `references/cli/README.md`，说明仍在规划 |
| Skill 治理 | "把开放平台文档做成 Skill"、"补 evals/coverage"、"skill 质量怎么评估" | `references/skill-governance/README.md`，说明仍在规划 |

## 产品识别辅助

| 用户说法 | 可能含义 | 默认处理 |
| --- | --- | --- |
| "智能体接订单"、"Agent 调订单"、"工作流查订单" | 通过 Adapter 暴露 MCP/HTTP Tool | 先路由 MCP |
| "签名失败" | 可能是 MCP signature，也可能是 OpenAPI/JWT | 看上下文；出现 `tools/call`、`app_key`、`req-id` 时路由 MCP |
| "SDK/H5/JWT" | 传统开放平台或 H5 SDK | 路由 OpenAPI/H5 |
| "脚本/命令行/自动诊断" | CLI 工具需求 | 路由 CLI；若问题是当前 MCP 排障，可借用 MCP 资料 |
| "文档拆分/Skill/评测/coverage" | Skill 治理 | 路由 Skill 治理 |

## 当前可执行路径

当路由到 MCP 时，读取 `references/mcp/README.md` 并由该模块继续处理。

当路由到规划中子模块时：

1. 明确说明该子模块尚未沉淀成正式 Skill。
2. 如果问题可由 MCP 资料覆盖，转回 MCP 子模块。
3. 如果是新子模块建设需求，先输出建议的模块边界、references 结构、eval 用例和上线顺序。
4. 不要声称已有不存在的正式文档、脚本或代码。

## 总入口红线

- 不要把 MCP、OpenAPI、H5 SDK、CLI 的签名机制混为一谈。
- 不要在缺少当前平台文档或 Tool schema 时虚构字段。
- 不要建议把 `appSecret`、商户 token、Authorization、签名算法放到 Agent 平台、前端、移动端或公开仓库。
- 不要让规划中子模块看起来已经生产可用。
