# 11-动态资料与Schema核验

本文件定义何时必须回到最新资料、`tools/list` 或原始文档核验，避免把过期字段、示例代码或历史错误码当成当前事实。

## 核验目标

Skill 中稳定保存的是接入方法、边界、排障顺序和安全规则；会变化的信息需要动态核验：

- 正式 Tool 清单。
- Tool 参数 schema、必填字段、枚举值和返回结构。
- 平台支持的接入方式、Header 要求、错误码含义。
- Agent 平台配置界面或能力变化。
- 原始接入指南的新版本。

## 必须核验的场景

| 场景 | 核验方式 |
| --- | --- |
| 用户要求正式 Tool 参数或字段 | 以当前环境 `tools/list` 返回的 schema 为准 |
| 用户给出真实错误码或网关响应 | 对照响应体、req-id、日志和 `06-错误映射与排障.md`，必要时回源 |
| 用户问“最新文档/现在是否支持” | 查最新平台文档或让用户提供当前文档片段 |
| 用户要求完整原文或逐条核对 | 读取 `sources/mcp/淘宝闪购服务商平台_MCP_接入指南_V0.1.full.md` |
| 用户问 Skill 是否覆盖某段原文/代码资产 | 读取 `sources/mcp/COVERAGE.md` 和 `examples/mcp/CODE-SOURCES.md` |
| 用户要求生成生产代码 | 先确认当前 Tool schema、请求头、签名规则和目标平台限制 |

## 推荐核验顺序

1. 先看本地 `references/mcp/` 是否已有稳定规则。
2. 再看 `sources/mcp/` 和 `examples/mcp/` 做原文或代码来源追溯。
3. 如果用户有当前环境，建议通过 Adapter 或调试脚本调用 `tools/list` 获取最新 Tool schema。
4. 如果仓库未来提供更新脚本，先运行 `scripts/update-sources.sh` 或同类脚本刷新资料。
5. 仍无法确认时，明确说明未知，不要编造字段。

## `tools/list` schema 使用规则

当用户提供或允许调用 `tools/list` 结果时：

- 以 `name` 作为 Tool 唯一标识，不要把展示名当作调用名。
- 以 `inputSchema` 或等价字段作为参数来源。
- 生成 `tools/call` 请求时，`params.name` 必须与 Tool 名一致。
- 签名使用的 `toolName` 必须与 `params.name` 一致。
- 签名使用的 `argumentsJson` 必须与实际 `params.arguments` 语义一致。

## 动态资料记录

如果更新了资料，建议同时更新：

- `sources/mcp/BUILD-NOTES.md`：记录来源、时间、处理方式和脱敏动作。
- `sources/mcp/COVERAGE.md`：记录新资料覆盖到哪个 reference/example。
- `evals/evals.json` 或 `tests/eval-cases-cn.md`：新增一条能防止回归的用例。

## 回答模板

当信息可能变化时，用这个模板收束：

```markdown
我能确定的是：
- [稳定规则]

需要以当前环境核验的是：
- [Tool schema / 字段 / 错误码 / 平台能力]

建议你现在取一次：
- `tools/list` 返回的 `[toolName]` schema
- 失败请求的 `req-id`、HTTP 状态、JSON-RPC error

拿到后我再按当前 schema 给 `tools/call` 请求体和签名检查。
```

## 红线

- 不要在没有当前 schema 的情况下承诺某字段必然存在。
- 不要把示例 Tool 参数当成所有环境通用的正式参数。
- 不要用历史文档覆盖用户当前环境的 `tools/list` 结果。
- 不要为了完整回答而补造错误码解释。
