# Build Notes

本文件记录 `tbsg-canyin-open-mcp` 的构建决策。

## 目标

把原始《淘宝闪购服务商平台 MCP 接入指南》100% 纳入 Skill 的可追溯上下文，并补充 `order-mcp` 中可复用的 demo、客户端和凭证服务代码资产。

## 覆盖策略

- 原始 MCP 指南全文复制到 `sources/淘宝闪购服务商平台_MCP_接入指南_V0.1.full.md`，作为最终事实来源。
- `sources/COVERAGE.md` 映射原文每个章节到 Skill 的 `references/`、`examples/` 或 `sources/`。
- `examples/CODE-SOURCES.md` 记录 `order-mcp` 代码资产的来源和安全化处理。

## order-mcp 处理

| 原文件 | 处理 |
| --- | --- |
| `order-mcp/canyin-mcp-adapter-demo.js` | 纳入 `examples/canyin-mcp-adapter-demo.js` |
| `order-mcp/local_client.py` | 因含硬编码 PPE 凭证，只纳入脱敏改造版 `examples/python-client/local_client_sanitized.py` |
| `order-mcp/local_client_order_bathquery.py` | 同样因含硬编码 PPE 凭证，只合并其形态到脱敏客户端说明 |
| `order-mcp/prod_client.py` | 纳入 `examples/python-client/prod_client.py` |
| `order-mcp/credential-server/server.py` | 纳入脱敏改造版 `examples/credential-server/server.py`，移除明文日志 |
| `order-mcp/credential-server/.env.example` | 替换真实样例值为占位符 |
| `order-mcp/credential-server/.env` | 未读取、未复制 |

## 命名决策

最初草案名偏协议实现，无法一眼看出业务对象。最终放入 `tbsg-canyin-open-skills/tbsg-canyin-open-mcp`，表达“淘宝闪购餐饮开放平台 Skills / 餐饮服务商平台 MCP 接入”的层级关系。

## 方法取舍

保留：

- 使用“产品/场景 + integration”的命名方式。
- `SKILL.md` frontmatter 增加 `author`、`version` 和高召回 description。
- 能力概览前置，让 Agent 先判断任务类型再加载资料。
- 引入“意图识别、技术原文保留、局部资料核验、文件级依据标注”的问答方法。
- 可运行样例优先来自受控示例文件，减少临场生成导致的字段和签名漂移。
- 上线前核查采用风险检查面和 S0/S1/S2 分级输出。

不采用：

- 不引入外部文档同步脚本，事实源固定在本地 `sources/` 和 `examples/`。
- 不强制所有问题都等待多轮确认；简单知识问答直接回答，只有接入路径或代码目标不明确时追问。
- 不引入与餐饮服务商平台 MCP 无关的角色、版本或产品路由。
- 不引入社区二维码、问卷、公网文档 URL 强依赖。
- 不照搬其他领域的检查项，而是改写为 MCP Adapter 的凭证、租户、签名、审计和脱敏检查。

## 校验

- Node demo 通过 `node -c`。
- Python 示例通过 `python3 -m py_compile`。
- `evals/evals.json` 可被 JSON 解析。
- 原始全文 copy 与根目录原始 MD 一致。
- 敏感值扫描未命中 `order-mcp` 中发现的硬编码 appKey/appSecret/token、个人域名、示例订单号。
- 无 `__pycache__` 残留。
