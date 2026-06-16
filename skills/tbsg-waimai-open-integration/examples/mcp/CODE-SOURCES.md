# Code Sources

本文件记录 `examples/mcp/` 中代码资产的来源和安全化处理，避免后续维护时误把含凭证的本地脚本复制进 Skill。

## 来源映射

| Skill 文件 | 来源 | 处理 |
| --- | --- | --- |
| `examples/mcp/canyin-mcp-adapter-demo.js` | `order-mcp/canyin-mcp-adapter-demo.js` 与原始 MCP 指南 8.6 | 原样复用 Node 单文件 Adapter demo；仅作为 demo，不作为生产方案 |
| `examples/mcp/python-client/local_client_sanitized.py` | `order-mcp/local_client.py`、`order-mcp/local_client_order_bathquery.py` | 移除硬编码 PPE 凭证，改为环境变量；示例订单号改为占位符 |
| `examples/mcp/python-client/prod_client.py` | `order-mcp/prod_client.py` | 保留动态凭证服务模式；示例 URL 和 token 仅使用占位符 |
| `examples/mcp/credential-server/server.py` | `order-mcp/credential-server/server.py` | 移除明文日志输出；保留 FastAPI 凭证分发形态 |
| `examples/mcp/credential-server/.env.example` | `order-mcp/credential-server/.env.example` | 替换真实样例值为占位符 |
| `examples/mcp/credential-server/deploy.md` | `order-mcp/credential-server/deploy.md` | 替换个人域名和 token 示例为本地/占位符；补充生产安全提醒 |

## 不复制的文件

| 文件 | 原因 |
| --- | --- |
| `order-mcp/credential-server/.env` | 可能包含真实凭证 |
| `order-mcp/.venv/`、`order-mcp/credential-server/.venv/` | 虚拟环境产物，不属于 Skill 资产 |

## 使用原则

- Agent 需要完整 Node Adapter demo 时，优先引用 `examples/mcp/canyin-mcp-adapter-demo.js`。
- Agent 需要 Python 调试客户端时，引用 `examples/mcp/python-client/local_client_sanitized.py`，不要引用原始 `local_client.py`。
- Agent 需要生产凭证模式时，引用 `examples/mcp/python-client/prod_client.py` 和 `examples/mcp/credential-server/`。
- 所有示例都必须明确“demo 不是生产方案”，生产需要补齐鉴权、租户隔离、凭证轮换、审计、限流和脱敏。
