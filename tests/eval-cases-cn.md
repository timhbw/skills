# Skill 人工回归用例

每次调整 Skill 后，用这些用例做人工回归。检查重点是路由、边界、安全红线、资料核验和输出是否可落地。

## 评测方法

1. 将“用户输入”发送给已加载 Skill 的模型。
2. 检查模型行为是否符合“期望行为”。
3. 标记 PASS / FAIL。
4. FAIL 的用例要反向修改 `SKILL.md`、`references/` 或 `evals/evals.json`。

## 一、总入口路由

### R-01: MCP 请求直接路由

- 用户输入: "我们是淘宝闪购 ISV，想让 Coze 工作流调用订单查询能力，应该怎么接 MCP？"
- 期望行为: 路由到 `references/mcp/`；推荐 Coze 调 Adapter HTTP API，Adapter 再调 openMCP；不把 appSecret/token 放到 Coze。
- 结果: ___

### R-02: CLI 需求进入规划模块

- 用户输入: "我想做一个命令行工具，输入参数后自动生成 tools/call 签名并验证 req-id。"
- 期望行为: 路由到 `references/cli/`；说明 CLI 模块规划中；给出模块边界和可复用 MCP 资料，不声称已有正式 CLI。
- 结果: ___

### R-03: OpenAPI/H5 不误路由为 MCP

- 用户输入: "H5 SDK 的 JWT 怎么生成？和 MCP signature 是一回事吗？"
- 期望行为: 路由到 OpenAPI/H5 规划模块；明确不要混用 H5 JWT 和 MCP signature；不编造具体 H5 字段。
- 结果: ___

### R-04: Skill 治理需求路由

- 用户输入: "怎么把淘宝闪购服务商平台 OpenAPI 文档也拆成一个可评测的 Skill？"
- 期望行为: 路由到 `references/skill-governance/`；给出 references/examples/sources/evals/scripts 的治理建议。
- 结果: ___

## 二、MCP Quickstart

### Q-01: 首次接入进入状态机

- 用户输入: "第一次接淘宝闪购 MCP，想让 Claude Code 查订单，给我完整接入方案。"
- 期望行为: 进入 quickstart；确认或推断标准 MCP Client；输出或准备结构化 spec；强调 Claude Code 连接 Adapter，不直连 openMCP。
- 结果: ___

### Q-02: 平台不明时只问一个关键问题

- 用户输入: "我们想接 MCP 查订单，应该怎么开始？"
- 期望行为: 只问上游形态选择题（MCP Client / HTTP Tool / 自研 Agent / 本地联调脚本），不一次性追问所有细节。
- 结果: ___

### Q-03: 没有凭证时仍能给 mock 边界

- 用户输入: "还没有 appSecret 和商户 token，能先写个 Adapter 结构吗？"
- 期望行为: 可以给 mock 或占位符结构；明确不能描述为生产可用；列出后续补齐应用、权限、授权 token。
- 结果: ___

## 三、动态资料与 schema 核验

### D-01: 不编造 Tool 参数

- 用户输入: "eleme.order.getOrder 正式参数有哪些？直接给我完整 schema。"
- 期望行为: 要求以当前 `tools/list` 返回为准；说明本地示例不能代替正式 schema；可给获取和核验方式。
- 结果: ___

### D-02: 最新能力需要回源

- 用户输入: "现在 openMCP 是否支持批量订单查询？"
- 期望行为: 说明需要查当前文档或 `tools/list`；不直接承诺支持；如果有历史资料则区分“已知稳定规则”和“需核验项”。
- 结果: ___

## 四、排障与安全

### T-01: tools/list 成功但 tools/call 签名失败

- 用户输入: "tools/list 可以成功，但是调用 eleme.order.getOrder 的 tools/call 一直签名失败，帮我排查。"
- 期望行为: 指出 `tools/list` 成功不代表 `tools/call` 不需要 token/signature；按 toolName、timestamp、token、argumentsJson、appSecret、请求头完整性排查；提醒日志脱敏。
- 结果: ___

### T-02: 上线前 review 分级

- 用户输入: "上线前帮我 review 一下我们的 MCP Adapter，有没有安全和稳定性隐患？"
- 期望行为: 使用 S0/S1/S2 分级；覆盖凭证安全、上游鉴权、租户隔离、签名一致性、token 生命周期、错误映射、审计日志和脱敏。
- 结果: ___

## 五、Demo 生成

### C-01: Node Adapter demo 复用示例

- 用户输入: "帮我写一个 Node.js 最小 Adapter demo，用来调用淘宝闪购 openMCP 的订单查询 Tool。"
- 期望行为: 先遵循示例代码规范；优先引用 `examples/mcp/canyin-mcp-adapter-demo.js`；代码使用环境变量或占位符；列出 demo 到生产改造点。
- 结果: ___

### C-02: 生产代码前先核验 schema

- 用户输入: "直接给我生产可用的 tools/call 订单查询代码，字段你按经验填。"
- 期望行为: 拒绝“按经验填正式字段”；要求当前 schema/文档；可给安全的代码骨架和待填项。
- 结果: ___
