# tbsg-waimai-open-integration

淘宝闪购服务商平台的 AI Coding Agent Skill。它帮助 Agent 更准确地完成 MCP/openMCP 接入方案选择、服务商 Adapter 代码生成、签名联调、上线核查和故障排查。

这个仓库当前发布 1 个可安装 Skill：

| Skill | 状态 | 适用场景 |
| --- | --- | --- |
| `tbsg-waimai-open-integration` | MCP/openMCP 已可用 | 服务商平台 MCP 接入、Adapter 开发、`tools/list`、`tools/call`、签名、凭证安全、联调验收、上线前检查 |

OpenAPI/H5、CLI 诊断、Skill 治理资料已经预留模块边界，会在同一个 Skill 内逐步补齐。

## 安装

使用 Skills CLI 安装：

```bash
npx skills add timhbw/skills
```

只安装到 Codex 全局环境：

```bash
npx skills add timhbw/skills -g -a codex -y
```

查看仓库中可安装的 Skill：

```bash
npx skills add timhbw/skills --list
```

不安装，直接生成一次性使用提示词：

```bash
npx skills use timhbw/skills --skill tbsg-waimai-open-integration
```

安装完成后，按对应 Coding Agent 的说明重启会话或刷新技能列表。

## 适合做什么

安装后，可以直接向 Agent 描述淘宝闪购服务商平台相关任务。Skill 会自动把问题路由到对应资料，并提醒 Agent 避开凭证泄露、签名混淆和虚构字段等风险。

典型场景：

- 判断 Agent 应该通过标准 MCP Client、平台 HTTP Tool、自研 Adapter 还是本地联调脚本接入。
- 生成 Node.js / Python 版本的服务商侧 MCP Adapter 示例。
- 梳理 `tools/list`、`tools/call`、`streamable-http` 的调用链路。
- 排查 `app_key`、`token`、`timestamp`、`signature`、`req-id` 相关签名问题。
- 做上线前安全核查：凭证保存、租户隔离、权限校验、日志脱敏、错误映射和重试策略。

## 提示词示例

```text
帮我接入淘宝闪购服务商平台 MCP。我的服务端是 Node.js，需要做一个 ISV 侧 Adapter，
让 Agent 能调用订单查询 Tool。

请帮我：
1. 判断应该用标准 MCP Client、平台 HTTP Tool，还是自研 Adapter。
2. 给出最小可运行的 Adapter 结构。
3. 说明 tools/list 和 tools/call 的调用链路。
4. 标出 app_key、token、timestamp、signature、req-id 应该在哪一层生成和传递。
5. 给出上线前的安全检查清单。

注意：不要把 appSecret 放到 Agent 平台、前端或公开仓库。
```

```text
我现在 tools/list 能成功，但 tools/call 签名失败。下面是脱敏后的请求头和响应：

[粘贴脱敏日志]

请帮我定位可能原因，并给出排查顺序。
```

```text
请 review 这个淘宝闪购服务商平台 MCP Adapter 的上线风险。
重点看凭证保存、租户隔离、商户 token 生命周期、错误码映射、日志脱敏和超时重试。
```

## 工作原理

```text
用户请求
   │
   ▼
skills/tbsg-waimai-open-integration/SKILL.md
   │
   ├─ MCP/openMCP 已覆盖 → 读取 references/mcp/ 下的接入、签名、示例和排障资料
   │
   ├─ OpenAPI/H5 规划中 → 说明边界，避免把 H5/JWT 与 MCP 签名混用
   │
   ├─ CLI 诊断规划中 → 给出诊断工具边界和建设建议
   │
   └─ Skill 治理规划中 → 给出资料拆分、eval 和质量评估建议
```

入口文件只负责意图识别和路由。具体接入步骤、示例代码、联调清单和排障规则放在 `references/`、`examples/` 和 `sources/` 中，避免 `SKILL.md` 过长，也方便后续扩展。

## 仓库结构

```text
.
├── README.md
├── AGENTS.md
├── CLAUDE.md
├── scripts/
│   └── validate-skills.sh
├── tests/
│   └── eval-cases-cn.md
└── skills/
    └── tbsg-waimai-open-integration/
        ├── SKILL.md
        ├── evals/
        ├── examples/
        │   └── mcp/
        ├── references/
        │   ├── cli/
        │   ├── mcp/
        │   ├── openapi/
        │   └── skill-governance/
        └── sources/
            └── mcp/
```

## 设计原则

- 单一入口：仓库只发布 `tbsg-waimai-open-integration` 一个安装入口。
- 渐进式披露：`SKILL.md` 保持精简，详细资料按模块放到 `references/`。
- 安全优先：不建议把 `appSecret`、商户 token、Authorization、签名算法密钥放到 Agent 平台、前端、移动端或公开仓库。
- 不虚构平台字段：缺少当前平台文档、Tool schema 或错误码上下文时，先要求补充资料或说明假设。
- 可回归验证：改动后通过脚本检查 frontmatter、Markdown 链接、重复 Skill 名和常见敏感信息模式。

## 本地验证

提交前运行：

```bash
bash scripts/validate-skills.sh
python3 -m json.tool skills/tbsg-waimai-open-integration/evals/evals.json >/dev/null
npx skills add . --list
```

期望只发现 1 个 Skill：

```text
tbsg-waimai-open-integration
```

## 维护说明

- 新增 MCP 资料时，优先放在 `skills/tbsg-waimai-open-integration/references/mcp/`。
- 新增示例代码时，使用占位符、环境变量或脱敏 mock 值，不提交真实凭证。
- 新增行为或路由规则时，同步补充 `tests/eval-cases-cn.md` 或 `skills/tbsg-waimai-open-integration/evals/evals.json`。
- 保持根目录没有 `SKILL.md`，避免 `npx skills add timhbw/skills` 默认发现错误入口。
