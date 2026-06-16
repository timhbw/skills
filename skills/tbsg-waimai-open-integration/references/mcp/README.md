# MCP/openMCP 接入模块

淘宝闪购服务商平台 MCP 接入 Skill。它把 openMCP 网关调用、SaaS/ISV Adapter、智能体平台配置、订单 Tool 联调和上线检查整理成一套可被 LLM/Agent 调用的接入作业资料。

## 核心定位

原接入指南适合开发者通读；本目录面向智能体执行，把同一批事实拆成“识别用户问题、选择接入路径、读取局部资料、生成最小实现、定位故障、检查上线风险”的工作单元。

## 使用入口

将本目录作为 `tbsg-waimai-open-integration` 的 MCP/openMCP 接入模块使用。它覆盖服务商应用准备、商户授权、Adapter 实现、智能体平台接入、订单 Tool 调用、联调验收和故障处理。

如只需要查看原始人类文档，可读取 `../../sources/mcp/淘宝闪购服务商平台_MCP_接入指南_V0.1.full.md`；如需要可运行代码，优先读取 `../../examples/mcp/`。

## 能力地图

| 能力 | 触发场景 | 说明 |
| --- | --- | --- |
| 接入模式选择 | Claude Code、Codex、Coze、HTTP Tool、标准 MCP、自研 Agent | 判断应通过标准 MCP Server、HTTP API、SDK 还是联调脚本接入 |
| 协议与签名 | `tools/list`、`tools/call`、请求头、signature、streamable-http | 解释下游 openMCP 调用协议和签名算法 |
| 可运行样例 | Node.js Adapter、Python 客户端、credential-server、生产凭证模式 | 复用原始文档和 `order-mcp` 代码资产，提供可运行 demo 和脱敏示例 |
| 智能体平台接入 | MCP Client、平台型 Agent、工作流平台 | 说明 Agent 只连 Adapter，不直接持有平台凭证 |
| 联调验收 | 上线前检查、验收材料、测试用例 | 覆盖连接、工具发现、订单查询、安全和错误场景 |
| 上线前核查 | Adapter 代码 review、上线前检查、安全隐患扫描 | 按 S0/S1/S2 输出上线阻断项、重点整改项和优化项 |
| 错误排查 | 签名失败、token 失效、权限不足、调用无结果 | 按错误类型给出排查顺序和修复建议 |
| 原文核对与覆盖审计 | 原文怎么说、是否 100% 覆盖、代码来源 | 通过 `../../sources/mcp/` 和 `../../examples/mcp/CODE-SOURCES.md` 做可追溯核对 |

## 文件结构

```text
skills/tbsg-waimai-open-integration/
├── SKILL.md
├── references/
│   └── mcp/
│       ├── README.md
│       ├── 01-接入模式选择.md
│       ├── 02-openMCP协议与签名.md
│       ├── 03-Adapter最小实现.md
│       ├── 04-智能体平台接入.md
│       ├── 05-联调验收清单.md
│       ├── 06-错误映射与排障.md
│       ├── 07-文档检索与问答.md
│       ├── 08-接入质量评估.md
│       ├── 09-示例代码使用规范.md
│       ├── 10-Quickstart接入状态机.md
│       └── 11-动态资料与Schema核验.md
├── examples/
│   └── mcp/
├── sources/
│   └── mcp/
└── evals/
    └── evals.json
```

## MCP reference 文件

```text
references/mcp/
│   ├── 01-接入模式选择.md
│   ├── 02-openMCP协议与签名.md
│   ├── 03-Adapter最小实现.md
│   ├── 04-智能体平台接入.md
│   ├── 05-联调验收清单.md
│   ├── 06-错误映射与排障.md
│   ├── 07-文档检索与问答.md
│   ├── 08-接入质量评估.md
│   ├── 09-示例代码使用规范.md
│   ├── 10-Quickstart接入状态机.md
│   └── 11-动态资料与Schema核验.md
```

## 与原接入指南的关系

原始《淘宝闪购服务商平台 MCP 接入指南》保留为人类阅读母文档。这里提供面向智能体的任务化消费层，适合在真实接入过程中做动态问答、生成最小实现、检查联调质量和辅助排障。

## 可运行 Demo

[../../examples/mcp/canyin-mcp-adapter-demo.js](../../examples/mcp/canyin-mcp-adapter-demo.js) 是从原始 MCP 接入指南沉淀出来的单文件 Node.js 最小 Adapter demo。默认 mock 模式运行，不需要真实凭证；真实网关模式通过环境变量读取网关地址、appKey、appSecret 和 token。

`../../examples/mcp/python-client/` 提供 Python 客户端示例：本地联调脱敏版和生产动态凭证版。`../../examples/mcp/credential-server/` 提供凭证服务脱敏示例。

## 原始文档覆盖

原始 MCP 接入指南全文保存在 [../../sources/mcp/淘宝闪购服务商平台_MCP_接入指南_V0.1.full.md](../../sources/mcp/淘宝闪购服务商平台_MCP_接入指南_V0.1.full.md)。覆盖矩阵见 [../../sources/mcp/COVERAGE.md](../../sources/mcp/COVERAGE.md)，用于追踪原文每个章节在 Skill 中的落点。

## Quickstart 与动态核验

首次接入、完整 demo、生产联调或上线准备时，先按 [10-Quickstart接入状态机.md](10-Quickstart接入状态机.md) 收敛接入形态、开放平台前置条件、Adapter 边界和输出范围。涉及正式 Tool schema、字段、错误码、平台能力或“最新文档”时，按 [11-动态资料与Schema核验.md](11-动态资料与Schema核验.md) 回到当前 `tools/list`、原文或最新资料核验。
