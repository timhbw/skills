# 原始 MCP 接入指南覆盖矩阵

本文件用于保证 `sources/淘宝闪购服务商平台_MCP_接入指南_V0.1.full.md` 的内容在 Skill 中 100% 可追溯利用。Agent 回答时优先使用 `SKILL.md` 和 `references/` 快速定位；遇到细节争议、用户要求“按原文”、或需要完整代码时，回到 `sources/` 和 `examples/`。

## 原文全文

| 文件 | 用途 |
| --- | --- |
| `sources/淘宝闪购服务商平台_MCP_接入指南_V0.1.full.md` | 原始文档全文，作为最终事实来源 |

## 章节映射

| 原文章节 | Skill 落点 |
| --- | --- |
| 一、文档说明 | `README.md`、`SKILL.md`、`sources/` |
| 二、适用对象 | `README.md`、`references/01-接入模式选择.md` |
| 三、接入前准备 / 3.1 应用与授权准备 | `references/01-接入模式选择.md`、`references/05-联调验收清单.md`、`sources/` |
| 三、3.2 智能体接入形态准备 | `references/01-接入模式选择.md`、`references/04-智能体平台接入.md` |
| 四、整体接入流程 | `SKILL.md` 标准交互流程、`references/01-接入模式选择.md` |
| 五、MCP 调用协议 / 5.1 openMCP 网关地址 | `references/02-openMCP协议与签名.md`、`sources/` |
| 五、5.2 JSON-RPC 方法 | `references/02-openMCP协议与签名.md` |
| 五、5.3 streamable-http 传输与响应处理 | `references/02-openMCP协议与签名.md`、`examples/canyin-mcp-adapter-demo.js`、`examples/python-client/*.py` |
| 五、5.4 平台侧处理链路 | `references/02-openMCP协议与签名.md`、`sources/` |
| 六、鉴权与签名 / 6.1 请求头说明 | `references/02-openMCP协议与签名.md` |
| 六、6.2 签名算法 | `references/02-openMCP协议与签名.md`、`references/03-Adapter最小实现.md`、`examples/` |
| 六、6.3 安全要求 | `SKILL.md` 作业准则和安全红线、`references/05-联调验收清单.md` |
| 七、智能体接入方式 / 7.1 标准 MCP Client | `references/04-智能体平台接入.md` |
| 七、7.2 平台 HTTP Tool | `references/04-智能体平台接入.md`、`examples/canyin-mcp-adapter-demo.js` |
| 七、7.3 自研 Agent | `references/04-智能体平台接入.md` |
| 七、7.4 Python Demo 定位 | `references/03-Adapter最小实现.md`、`examples/python-client/`、`examples/CODE-SOURCES.md` |
| 八、SaaS 服务端/ISV MCP Adapter 设计 / 8.1 核心职责 | `references/03-Adapter最小实现.md` |
| 八、8.2 推荐模块 | `references/03-Adapter最小实现.md`、`sources/` |
| 八、8.3 凭证服务 Demo 说明 | `examples/credential-server/`、`examples/CODE-SOURCES.md` |
| 八、8.4 新手 ISV 最小实现路径 | `references/03-Adapter最小实现.md` |
| 八、8.5 核心代码片段 | `references/03-Adapter最小实现.md`、`examples/canyin-mcp-adapter-demo.js`、`examples/python-client/` |
| 八、8.6 完整可运行 Demo | `examples/canyin-mcp-adapter-demo.js`、`examples/README.md` |
| 九、订单服务 Tool 调用示例 / 9.1 工具发现 | `references/04-智能体平台接入.md`、`examples/` |
| 九、9.2 查询订单详情 | `references/04-智能体平台接入.md`、`examples/canyin-mcp-adapter-demo.js` |
| 九、9.3 获取授权主体信息 | `references/04-智能体平台接入.md`、`examples/` |
| 十、联调验收 / 10.1 联调用例 | `references/05-联调验收清单.md` |
| 十、10.2 验收材料 | `references/05-联调验收清单.md` |
| 十一、常见问题 Q1-Q8 | `references/06-错误映射与排障.md`、`references/01-接入模式选择.md`、`references/04-智能体平台接入.md` |
| 十二、注意事项 | `SKILL.md` 安全红线、`references/05-联调验收清单.md`、`examples/CODE-SOURCES.md` |

## order-mcp 代码映射

| 原文件 | Skill 落点 | 说明 |
| --- | --- | --- |
| `order-mcp/README.md` | `examples/README.md`、`examples/CODE-SOURCES.md` | 抽取客户端定位、CLI 用法、签名算法、凭证服务说明 |
| `order-mcp/canyin-mcp-adapter-demo.js` | `examples/canyin-mcp-adapter-demo.js` | Node 单文件 Adapter demo |
| `order-mcp/local_client.py` | `examples/python-client/local_client_sanitized.py` | 脱敏改造，移除硬编码凭证 |
| `order-mcp/local_client_order_bathquery.py` | `examples/python-client/local_client_sanitized.py` | 合并批量查询网关形态，保留环境变量方式 |
| `order-mcp/prod_client.py` | `examples/python-client/prod_client.py` | 生产动态凭证客户端 |
| `order-mcp/credential-server/server.py` | `examples/credential-server/server.py` | 脱敏改造，移除明文日志 |
| `order-mcp/credential-server/.env.example` | `examples/credential-server/.env.example` | 替换真实样例为占位符 |
| `order-mcp/credential-server/deploy.md` | `examples/credential-server/deploy.md` | 替换个人域名和 token，补充生产安全提醒 |
| `order-mcp/requirements.txt` | `examples/python-client/requirements.txt` | 仅保留 Python 客户端实际依赖 |
| `order-mcp/credential-server/requirements.txt` | `examples/credential-server/requirements.txt` | 凭证服务依赖 |

## 使用策略

- 回答普通接入问题：读 `SKILL.md` + 对应 `references/`。
- 回答“原文怎么写”“完整文档里有没有”：读 `sources/淘宝闪购服务商平台_MCP_接入指南_V0.1.full.md`。
- 回答“给我 demo / 代码 / 可运行示例”：读 `examples/README.md`、`examples/CODE-SOURCES.md` 和目标代码文件。
- 回答“这个内容是否覆盖原始文档”：读本文件。
