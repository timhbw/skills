# 10-Quickstart接入状态机

本文件用于首次接入、生成 demo、生产上线准备等场景。目标是先把关键前置条件收齐，再进入代码、配置或验收，避免在凭证、授权、平台形态未确认时直接给出不可用方案。

## 适用场景

进入状态机的场景：

- 用户说“从零接入”“第一次接 MCP”“帮我接到 Coze/Claude Code/Codex/自研 Agent”。
- 用户要“完整 demo”“可运行 Adapter”“上线接入方案”。
- 用户要生产联调或验收材料，但缺少应用、权限、商户授权或目标平台信息。

不进入状态机的场景：

- 单点知识问答，例如 `tools/list` 和 `tools/call` 区别。
- 明确排障问题，例如签名失败、token 失效、权限不足。
- 原文核对、覆盖审计、文档摘录。

## 语言与输出

默认中文。除非用户明确要求英文，否则保持中文。

## 状态总览

| 状态 | 目标 | 允许动作 | 进入下一步条件 |
| --- | --- | --- | --- |
| `intent` | 判断用户是接入、代码、联调、上线还是排障 | 结合 `00-如何理解用户问题.md` 做分类 | 确定任务类型 |
| `platform_shape` | 确认上游接入形态 | 询问或推断 MCP Client / 平台 HTTP Tool / 自研 Agent / 本地联调脚本 | 接入形态明确 |
| `readiness` | 确认开放平台前置条件 | 检查应用、Tool/API 权限、商户授权、token、环境 | 必要前置条件已知 |
| `adapter_boundary` | 确认 Adapter 对上/对下边界 | 明确 Agent 只连 Adapter，Adapter 持有服务端凭证并调用 openMCP | 边界明确 |
| `implementation_scope` | 确认输出粒度 | 选择方案说明 / 核心代码 / 完整 demo / 验收清单 / 上线 review | 输出目标明确 |
| `complete` | 输出结构化接入 spec 并继续 | 读取对应 reference 继续处理 | spec 已形成 |

## 状态 1：intent

先判断用户意图，不要把所有问题都导向 quickstart。

| 用户信号 | 任务类型 |
| --- | --- |
| “怎么接”“从零开始”“接入 Coze/Claude Code/Codex/Agent” | 首次接入 |
| “写 demo”“Adapter 怎么实现”“给我 Node/Python 示例” | 代码落地 |
| “联调要测什么”“验收材料” | 联调验收 |
| “上线前 review”“安全隐患” | 上线核查 |
| “签名失败”“tools/call 报错”“token 失效” | 排障，不走完整 quickstart |

## 状态 2：platform_shape

如果用户没有明确接入形态，只问一个问题：

```text
你现在要接的是哪类上游？
A. 标准 MCP Client（Claude Code / Codex / OpenCode 等）
B. 平台 HTTP Tool（Coze / 工作流 / Hermes / 悟空等）
C. ISV 自研 Agent 或业务系统
D. 本地联调脚本，只想先验证 openMCP 网关
```

默认推断规则：

- 出现 Claude Code、Codex、OpenCode、Qoder：按 A。
- 出现 Coze、工作流、HTTP Tool、Hermes、悟空：按 B。
- 出现“我们自己的 Agent / 客服系统 / 运营系统”：按 C。
- 出现“本地脚本 / curl / 先跑通 / 验证签名”：按 D。

## 状态 3：readiness

只有接入、代码、联调、上线类任务需要确认。排障时直接索要错误证据即可。

```text
继续前确认开放平台前置条件：
- 服务商应用：是否已有 app_key / appSecret
- Tool/API 权限：是否已申请订单查询等目标能力
- 商户授权：是否已有对应商户或门店的有效 token
- 环境：联调 / 预发 / 生产

如果还没准备好，我可以先按 mock 或占位符给 Adapter 结构，但不能把它描述成生产可用。
```

如果用户已经明确“还没有凭证”：

- 可以继续给架构、流程和 mock demo。
- 不要生成需要真实凭证才能直接运行的生产请求。
- 明确列出后续补齐项。

## 状态 4：adapter_boundary

接入方案必须先稳定边界：

```text
推荐边界：
上游 Agent / 平台工具 → SaaS/ISV Adapter → 淘宝闪购 openMCP 网关

Adapter 负责：
- 上游调用方鉴权
- SaaS 租户、商户、门店、token 映射
- 下游 appSecret/token 保管
- signature 生成和请求头补齐
- 错误映射、审计日志、脱敏
```

不要推荐生产环境由 Agent、前端、本地 MCP Client 直接持有 `appSecret`、商户 token 或签名算法。

## 状态 5：implementation_scope

根据用户目标选择输出粒度：

| 用户目标 | 输出 |
| --- | --- |
| 方案评审 | 推荐路径、边界、风险、验收点 |
| 生成 demo | 先读 `09-示例代码使用规范.md`，再引用 `examples/mcp/` |
| 配置平台 | 读 `04-智能体平台接入.md`，按目标平台给配置步骤 |
| 联调验收 | 读 `05-联调验收清单.md` |
| 上线 review | 读 `08-接入质量评估.md` |

## 完成后输出结构化 spec

当用户信息足够时，先输出一段结构化 spec，再继续给方案或代码：

```yaml
task_type: 首次接入 | 代码落地 | 联调验收 | 上线核查
upstream_shape: MCP Client | HTTP Tool | 自研 Agent | 本地联调脚本
target_platform: Claude Code | Codex | Coze | Hermes | 悟空 | 自研 | unknown
downstream: 淘宝闪购 openMCP 网关
adapter_required: true
readiness:
  app: ready | missing | unknown
  tool_permission: ready | missing | unknown
  merchant_token: ready | missing | unknown
  environment: 联调 | 预发 | 生产 | unknown
output_scope: 方案 | 核心代码 | 完整 demo | 验收清单 | 上线 review
```

不要为了输出 spec 反复追问已能合理推断的信息。未知项保留 `unknown`，同时说明它会影响哪一步。

## 与其他 reference 的关系

- `01-接入模式选择.md`：确定上游形态和推荐路径。
- `03-Adapter最小实现.md`：生成 Adapter 代码。
- `04-智能体平台接入.md`：配置 Agent 或平台工具。
- `05-联调验收清单.md`：进入验收。
- `08-接入质量评估.md`：进入上线 review。
- `11-动态资料与Schema核验.md`：遇到 Tool schema、字段、错误码、平台能力变化时先核验。
