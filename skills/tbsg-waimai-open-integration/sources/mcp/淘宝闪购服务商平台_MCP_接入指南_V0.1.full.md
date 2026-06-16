# 【外部】淘宝闪购服务商平台 MCP 接入指南 V0.1

## 一、文档说明

本文档面向需要通过 AI能力 MCP 接入餐饮开放平台的服务商应用开发者和商家应用开发者，说明 MCP Tool 的接入准备、鉴权方式、智能体接入、工具调用和联调验收流程。

本文档以订单服务 MCP Tool 为例，帮助开发者完成以下目标：

*   获取 MCP Tool 列表，确认当前可调用能力。
    
*   理解餐饮开放平台 MCP 与标准 MCP 的差异：下游使用 `streamable-http` 传输，平台调用需要额外生成 `signature`。
    
*   在 SaaS 服务端建设 ISV MCP Adapter/Proxy，将常见智能体平台的标准 MCP 或 HTTP Tool 调用转换为淘宝闪购服务商平台 MCP 调用。
    
*   按平台要求在 SaaS 服务端组装 `app_key`、`token`、`timestamp`、`req-id`、`signature` 等请求头。
    
*   以订单查询 Tool 为例完成连接、调用、联调验收和问题排查。
    

## 二、适用对象

| **对象** | **说明** |
| --- | --- |
| 服务商应用开发者 | 需要为已授权商户接入订单查询、订单处理或相关 Agent 能力的服务商 |
| 商家应用开发者 | 具备研发能力，需要为自有店铺接入 AI能力 MCP 的商家 |

## 三、接入前准备

### 3.1 应用与授权准备

| **准备项** | **说明** | **验收标准** |
| --- | --- | --- |
| 开发者中心入驻 | SaaS/ISV 已完成开发者中心入驻，并创建服务商应用、平台工具或商家应用 | 能在开发者中心查看应用信息 |
| 应用凭证 | 已获取应用凭证，`Key/Secret` 表示 | 能在 SaaS 服务端安全读取应用凭证 |
| 接口权限 | 已申请订单服务及相关 Tool/API 权限 | 目标 Tool 在 `tools/list` 返回结果中可见，或权限审核状态已确认 |
| 商户授权 | 服务商应用需引导商户完成授权；商家应用需完成门店授权管理 | 可获取有效 access\_token，并能查询授权门店或调用订单 Tool |
| openMCP 网关地址 | 已获取目标服务 openMCP 网关地址 | 订单服务示例：`https://ppe-open.shop.ele.me/OpenMcp/openapi/order/query/mcp/stream`**(闪购内网环境，需要将您的 IP 加白后方可访问)** |
| 凭证管理方案 | 已确认 Key、Secret、access\_token 的存储和分发方式 | 生产环境不在客户端代码中硬编码敏感凭证 |
| 联调订单数据 | 已准备可用于联调的订单号或测试门店 | 可调用订单查询 Tool 并返回业务结果 |

### 3.2 智能体接入形态准备

餐饮开放平台 MCP 支持 JSON-RPC Tool 调用，但调用 `tools/call` 时需要按平台规则生成 `signature`。多数通用智能体客户端或工作流平台只支持标准 MCP 配置、HTTP Tool 配置或平台内置鉴权方式，通常不能直接安全地生成开放平台所需签名。

因此，生产接入建议由 SaaS/ISV 在自己的服务端建设一层 MCP Adapter/Proxy。它不是额外独立产品，而是 SaaS 服务端中的适配能力：对上服务 Agent，对下调用开放平台 openMCP 网关。

```mermaid
sequenceDiagram
    participant SAAS as SaaS/ISV
    participant platform as 开发者中心
    participant agent as Agent/CLAW
    participant saas_server as SaaS服务端/ISV Adapter
    participant auth as 授权网关
    participant mcpServer as openMCP网关
    participant business as 业务系统

    SAAS->>platform: 入驻并获取应用凭证(apiKey/appSecret)
    SAAS->>auth: 发起商户授权并获取授权token
    auth->>SAAS: 返回商户授权token

    agent->>saas_server: 发起业务请求
    saas_server->>saas_server: 识别租户/商户/门店，组装MCP请求并生成sha256签名
    saas_server->>mcpServer: 调用openMCP网关(JSON-RPC + 签名Header)
    mcpServer->>mcpServer: 验签/鉴权/限流/脱敏/计费/审计
    mcpServer->>business: 请求业务系统
    business->>mcpServer: 返回业务结果
    mcpServer->>mcpServer: 标准化并处理返回结果
    mcpServer->>saas_server: 返回MCP调用结果
    saas_server->>agent: 返回Agent可理解的结果

```

常见接入形态如下：

| 接入形态 | 适用平台示例 | 推荐方式 | 说明 |
| --- | --- | --- | --- |
| 标准 MCP Client 类 | Claude Code、Codex、OpenCode、Qoder、QoderWork、OpenClaw 等 | 智能体连接 SaaS 服务端 Adapter 暴露的标准 MCP Server | Adapter 在 SaaS 服务端完成餐饮开放平台签名和 openMCP 调用 |
| 平台型 Agent/工作流 | coze.cn、Hermes、悟空等 | 平台配置 HTTP Tool，调用 SaaS 服务端 Adapter 暴露的 HTTP API | 适合平台不支持自定义 MCP Header 或不能执行自定义签名逻辑的场景 |
| ISV 自研 Agent | ISV 自研智能体、客服 Agent、运营 Agent | 调用 Adapter SDK、标准 MCP Server 或 HTTP API | 可按内部工程规范封装权限、审计、限流和错误映射 |
| 内部联调脚本 | Python 示例脚本、临时调试工具 | 仅用于验证签名、streamable-http 响应解析和 Tool 行为 | 不作为正式生产接入方案，不应向外部分发真实凭证 |

> 说明：不同智能体平台对 MCP、HTTP Tool、自定义 Header、流式响应的支持能力会变化。正式接入前，应以对应平台的当前文档为准；本文档只定义 SaaS 服务端 Adapter 与餐饮开放平台 openMCP 侧的稳定接入要求。

## 四、整体接入流程

整体接入建议按“先平台准备、再服务端适配、最后接入智能体和联调”的顺序推进：

```mermaid
flowchart TD
    A[开发者中心入驻<br/>创建应用并申请权限] --> B[商户授权<br/>获取授权 token]
    B --> C[建设 SaaS 服务端 Adapter<br/>对上承接 Agent / 对下调用 openMCP]
    C --> D[配置凭证与租户映射<br/>应用凭证 / token / 商户 / 门店]
    D --> E[实现下游 openMCP 调用<br/>streamable-http + JSON-RPC + signature]
    E --> F[接入智能体平台<br/>标准 MCP 或 HTTP Tool]
    F --> G[联调验收<br/>工具发现 / 订单查询 / 错误场景]

```

对应步骤说明如下：

| 步骤 | 操作 | 说明 | 验收标准 |
| --- | --- | --- | --- |
| 1 | 完成开发者中心入驻 | 创建应用、申请订单服务权限、获取应用凭证 | 能获取 `Key`、`Secret` 等应用凭证 |
| 2 | 完成商户授权 | 通过授权网关引导商户授权，获取授权 access\_token | SaaS 服务端可获取有效 access\_token，并能识别授权商户/门店范围 |
| 3 | 建设 SaaS 服务端 Adapter | Adapter 对上暴露标准 MCP Server 或 HTTP Tool API，对下调用餐饮开放平台 openMCP 网关 | 智能体不直接接触 Secret、access\_token 和签名算法 |
| 4 | 配置凭证与租户映射 | Adapter 服务端保存应用凭证、token，并维护租户、商户、门店映射 | 敏感凭证只存在于 SaaS 受控服务端，且不会越权查询 |
| 5 | 实现下游 openMCP 调用 | Adapter 通过 `streamable-http` 发送 JSON-RPC 请求、生成 `signature`、解析响应 | `tools/list` 和 `tools/call` 均可通过 Adapter 调用 |
| 6 | 接入智能体平台 | MCP Client 类平台连接 Adapter 的标准 MCP Server；平台型 Agent 调用 Adapter HTTP Tool API | Claude Code、Codex、coze.cn 等平台可通过 Adapter 间接调用订单 Tool |
| 7 | 完成联调验收 | 覆盖连接、工具发现、订单查询、签名失败、token 失效、权限不足、参数错误等场景 | 输出联调记录、脱敏日志和待确认问题 |

## 五、MCP 调用协议

本章节描述的是 **SaaS 服务端/ISV Adapter 到餐饮开放平台 openMCP 网关** 的下游调用协议。智能体平台到 SaaS 服务端 Adapter 的上游协议可以是标准 MCP，也可以是平台 HTTP Tool，具体取决于 ISV 的 Adapter 设计和目标平台能力。

### 5.1 openMCP 网关地址

订单服务 openMCP 网关示例：

```bash
https://ppe-open.shop.ele.me/OpenMcp/openapi/order/query/mcp/stream

```
> 待确认：该地址为**闪购内网环境，需要将您的 IP 加白后方可访问**

### 5.2 JSON-RPC 方法

| 方法 | 用途 | 请求体示例 |
| --- | --- | --- |
| `tools/list` | 获取当前可用 Tool 列表 | `{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}` |
| `tools/call` | 调用指定 Tool | `{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"eleme.order.getOrder","arguments":{"orderId":"xxx"}}}` |

### 5.3 streamable-http 传输与响应处理

openMCP 网关使用 MCP `streamable-http` 传输。Adapter 通过 HTTP POST 向网关发送 JSON-RPC 请求，响应可能是普通 `application/json`，也可能在流式场景下使用 `text/event-stream` 承载 JSON-RPC 消息。

建议 Adapter 采用以下处理方式：

1.  使用 HTTP POST 请求 openMCP 网关。
    
2.  设置 `Content-Type: application/json`。
    
3.  设置 `Accept: application/json, text/event-stream`，兼容 `streamable-http` 的 JSON 响应和流式响应。
    
4.  如果响应为 `application/json`，直接按 JSON-RPC 消息解析。
    
5.  如果响应为 `text/event-stream`，逐行读取 `data:` 内容并解析其中的 JSON-RPC 消息。
    
6.  以 JSON-RPC `result` 或 `error` 作为下游调用结果，并映射为上游平台可理解的返回。
    

### 5.4 平台侧处理链路

SaaS 服务端 Adapter 调用 openMCP 网关后，平台侧由 openMCP 承接对外协议、治理能力和业务系统访问。ISV 不需要感知或直接调用平台内部网关实现细节，只需要理解 openMCP 与业务系统的职责边界：

| 平台节点 | 主要职责 | ISV 需要关注什么 |
| --- | --- | --- |
| openMCP 网关 | 承接 MCP/JSON-RPC 调用，完成验签、平台侧鉴权、限流、请求转换、脱敏、计费、审计和日志留存等平台治理能力 | SaaS 服务端需要正确生成签名、携带 token 和请求头；返回结果可能已经过平台治理处理 |
| 业务系统 | 执行订单、店铺、商品等具体业务能力 | 返回结果取决于商户授权、门店范围、业务数据和接口权限 |

## 六、鉴权与签名

本章节描述的是 SaaS 服务端/ISV Adapter 调用餐饮开放平台 openMCP 网关时的鉴权与签名要求。上游智能体平台不应直接持有 `Secret`，也不应自行拼接开放平台签名。

### 6.1 请求头说明

SaaS 服务端/ISV Adapter 调用 Tool 时需要组装以下请求头：

| 请求头 | 是否必填 | 说明 |
| --- | --- | --- |
| `x-env-agent-id` | 否 | 服务商接入的agentid |
| `x-env-agent-type` | 否 | 服务商接入的agent类型 |
| `x-env-agent-version` | 否 | 服务商接入的agent版本 |
| `x-env-device-id` | 否 | 服务商接入的设备id |
| `x-env-device-type` | 否 | 服务商接入的设备类型 |
| `Content-Type` | 是 | 固定为 `application/json` |
| `Accept` | 是 | 建议使用 `application/json, text/event-stream`，兼容 streamable-http 响应 |
| `User-Agent` | 是 | 固定值：`openmcp` |
| `app_key` | 是 | 开放平台应用 appKey |
| `token` | 是 | 商户授权或应用授权后获得的访问 token |
| `timestamp` | 是 | 毫秒级时间戳 |
| `req-id` | 是 | 请求唯一标识，示例格式：`UUID4\|时间戳`，示例： E7755A09F6194692AC95CF0A6ADA6E0E\|1780650760000 |
| `signature` | 调用 Tool 时必填 | 按签名算法生成 |

获取 Tool 列表时，只需要携带 `app_key`、`Content-Type`、`Accept`、`User-Agent`。

### 6.2 签名算法

签名原文按以下顺序拼接：

```text
appKey + toolName + timestamp + token + argumentsJson + appSecret

```

再对拼接结果做 SHA-256：

```text
signature = sha256(appKey + toolName + timestamp + token + argumentsJson + appSecret)

```

参数说明：

| 参数 | 说明 |
| --- | --- |
| `appKey` | 开放平台应用 appKey |
| `toolName` | MCP Tool 名称，例如 `eleme.order.getOrder` |
| `timestamp` | 毫秒级时间戳 |
| `token` | 当前授权 token |
| `argumentsJson` | Tool 参数的紧凑 JSON 字符串，不能包含多余空格 |
| `appSecret` | 开放平台应用 appSecret |

`argumentsJson` 示例：

```json
{"orderId":"xxx"}

```

生成时建议使用紧凑 JSON。以下 Python 片段仅用于说明序列化要求，ISV 可使用任意后端语言实现相同逻辑：

```python
json.dumps(arguments, ensure_ascii=False, separators=(",", ":"))

```

### 6.3 安全要求

*   不要在前端、客户端安装包、公开仓库中硬编码 `Secret`、`access_token`。
    
*   生产环境建议由 SaaS 服务端/ISV Adapter 统一保存敏感凭证，不向智能体平台、浏览器前端或移动端分发 `appSecret`。
    
*   Adapter 的上游接口必须有鉴权能力，例如通过平台应用鉴权、租户身份、内部服务鉴权或 `Authorization` 校验调用方。
    
*   token 即将过期或调用返回 `UNAUTHORIZED` 时，需要触发刷新或重新授权流程。
    

## 七、智能体接入方式

### 7.1 通过标准 MCP Client 接入

适用于 Claude Code、Codex、OpenCode、Qoder、QoderWork、OpenClaw 等支持 MCP Client 配置的智能体或开发工具。

推荐接入方式：

| 配置项 | 配置到哪里 | 说明 |
| --- | --- | --- |
| MCP Server 地址 | 智能体平台或本地 MCP Client 配置 | 指向 SaaS 服务端 Adapter 暴露的标准 MCP Server，而不是直接指向餐饮开放平台 openMCP 网关 |
| Tool 名称与描述 | SaaS 服务端 Adapter 返回给 MCP Client | 可保留 `eleme.order.getOrder` 等下游 Tool 名称，也可包装成更贴近业务语义的 Tool |
| 调用参数 schema | SaaS 服务端 Adapter 返回给 MCP Client | Adapter 负责把上游参数映射为下游 Tool 的 `arguments` |
| 鉴权信息 | SaaS 服务端 Adapter 上游鉴权配置 | 用于识别 ISV 自己的租户、开发者或 Agent，不向 MCP Client 暴露 `appSecret` |

标准 MCP Client 调用链路：

```text
MCP Client -> SaaS服务端/ISV Adapter -> openMCP网关 -> 业务系统

```

Adapter 需要完成：

1.  响应 MCP Client 的 `tools/list`，返回可用工具、描述和参数 schema。
    
2.  接收 MCP Client 的 `tools/call`。
    
3.  校验上游调用方身份、租户和业务权限。
    
4.  将上游 Tool 调用转换为餐饮开放平台 JSON-RPC `tools/call`。
    
5.  在 SaaS 服务端生成 `signature` 并调用 openMCP 网关。
    
6.  将 streamable-http/JSON-RPC 响应转换为 MCP Client 可理解的返回结果。
    

### 7.2 通过平台 HTTP Tool 接入

适用于 coze.cn、Hermes、悟空等平台型 Agent 或工作流平台，也适用于当前不支持标准 MCP、自定义 Header 或自定义签名逻辑的平台。

推荐接入方式：

```text
平台 Agent / 工作流 -> SaaS服务端 Adapter HTTP API -> openMCP网关 -> 业务系统

```

ISV 可在 Adapter 上暴露业务化 HTTP API，例如：

| HTTP API | 用途 | 下游 Tool |
| --- | --- | --- |
| `POST /tools/orders/get` | 查询订单详情 | `eleme.order.getOrder` |
| `POST /tools/users/current` | 查询授权主体 | `eleme.user.getUser` |
| `GET /tools` | 返回可用工具清单 | JSON-RPC `tools/list` |

平台 HTTP Tool 的请求示例：

```json
{
  "orderId": "xxx"
}

```

Adapter 收到后再转换为下游 MCP 调用：

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "eleme.order.getOrder",
    "arguments": {
      "orderId": "xxx"
    }
  }
}

```

### 7.3 自研 Agent 接入

ISV 自研 Agent 可以根据内部工程体系选择以下方式：

| 方式 | 适用场景 | 说明 |
| --- | --- | --- |
| 标准 MCP Server | 已有 MCP Client 或多智能体框架 | Adapter 统一暴露 MCP Server，便于工具发现和调用 |
| HTTP API | 已有 API 网关、工作流引擎或客服系统 | Adapter 暴露业务化接口，隐藏下游 MCP 细节 |
| 内部 SDK | 多个服务需要复用调用能力 | SDK 封装上游鉴权、参数校验、错误映射和调用日志 |

无论采用哪种方式，`appSecret`、token、签名生成和下游网关调用都应留在 SaaS/ISV 受控服务端。

### 7.4 Python Demo 定位

Python Demo 可用于验证以下事项：

| 示例能力 | 用途 | 是否作为生产接入方案 |
| --- | --- | --- |
| 本地/PPE 调试脚本 | 快速验证网关地址、Tool 名称、参数和签名算法 | 否 |
| 动态凭证示例 | 参考服务端获取凭证、缓存凭证和发起 MCP 请求的方式 | 否 |
| streamable-http 响应解析逻辑 | 参考如何处理 `application/json` 或 `text/event-stream` 中的 JSON-RPC 消息 | 可参考实现，不限制语言 |
| 签名算法样例 | 对照 `argumentsJson`、timestamp、toolName、token 的拼接方式 | 可参考实现，不限制语言 |

正式接入时，ISV 应使用适合自身生产体系的语言和框架实现 Adapter，例如 Java、Go、Node.js、Python 或其他后端技术栈。Python 不是开放平台 MCP 的指定生产客户端。

## 八、SaaS 服务端/ISV MCP Adapter 设计

本文档中的 Adapter 指 SaaS 服务端中的一层适配能力，不是要求 ISV 额外部署一个独立产品。它对上承接 Agent/CLAW、标准 MCP Client 或平台 HTTP Tool 调用，对下调用餐饮开放平台 openMCP 网关。

### 8.1 核心职责

| 职责 | 说明 | 验收标准 |
| --- | --- | --- |
| 上游接入 | 对智能体平台暴露标准 MCP Server、HTTP Tool API 或内部 SDK | 目标智能体可完成连接、工具发现和工具调用 |
| 租户映射 | 识别上游调用方、SaaS 租户、商户、门店和授权范围 | 不会越权查询未授权商户或门店数据 |
| 凭证管理 | 在 SaaS 服务端保存 appKey/appSecret、token，并支持刷新、轮换和租户隔离 | 敏感凭证不出现在智能体配置、前端代码和公开日志中 |
| 签名生成 | 按平台算法生成 `signature` | 签名失败时能定位 toolName、timestamp、argumentsJson 等脱敏信息 |
| 协议转换 | 将上游标准 MCP/HTTP 调用转换为发往 openMCP 网关的 JSON-RPC `tools/list`、`tools/call` | Tool 名称、参数和返回结果映射准确 |
| 响应解析 | 处理 openMCP 网关的 streamable-http 响应 | 能提取 JSON-RPC result 或 error |
| 错误映射 | 将下游鉴权失败、权限不足、参数错误、签名失败转换为上游可理解错误 | Agent 能向 ISV 开发者给出可操作排查建议 |
| SaaS 侧审计日志 | 记录上游请求 ID、下游 `req-id`、Tool 名称、参数摘要、租户、耗时、错误码 | 可用于联调验收和生产问题排查 |
| 上游安全控制 | 上游鉴权、限流、敏感字段脱敏、访问范围控制 | Agent 或用户不能绕过 SaaS 权限体系直接访问平台能力 |

平台侧的验签、平台鉴权、限流、请求转发、脱敏、计费、审计等能力由 openMCP 网关承担。Adapter 需要正确生成请求并保留排障上下文，但不替代平台网关治理能力。

### 8.2 推荐模块

| 模块 | 说明 |
| --- | --- |
| MCP/HTTP 接入层 | 适配 Claude Code、Codex、coze.cn 等不同上游平台 |
| Tool Registry | 管理可暴露给智能体的 Tool 名称、描述、参数 schema 和权限范围 |
| Tenant Mapping | 管理 SaaS 租户、商户、门店、授权 token 和平台凭证之间的映射关系 |
| Credential Store | 管理 Key、Secret、access\_token、过期时间和刷新策略 |
| Signature Service | 统一生成 `signature`，保证序列化和拼接规则一致 |
| openMCP Client | 封装下游 streamable-http、JSON-RPC、Header、响应解析、超时和重试 |
| Error Mapper | 将下游错误转换为面向 Agent 和 ISV 开发者的错误说明 |
| Audit Logger | 记录脱敏调用日志、联调证据和排障上下文 |

### 8.3 凭证服务 Demo 说明

当前提供的凭证服务 Demo（credential-server） 可作为“服务端保存凭证并提供受保护访问”的参考实现，但它不是完整 Adapter。完整生产 Adapter 还需要包含上游 MCP/HTTP 接入、Tenant Mapping、Tool Registry、协议转换、签名生成、streamable-http 响应解析、错误映射、审计日志和权限控制。

如果 ISV 已有内部密钥管理系统、API 网关、配置中心或租户权限系统，应优先复用现有体系，不需要照搬示例服务结构。

### 8.4 新手 ISV 最小实现路径

如果 ISV 第一次接 MCP，不建议一开始就同时做多平台、多租户、多 Tool 和复杂权限。可以按以下顺序逐步实现：

```mermaid
flowchart LR
    A[第 1 步<br/>跑通 mock Adapter] --> B[第 2 步<br/>接真实 openMCP 网关]
    B --> C[第 3 步<br/>接一个智能体平台]
    C --> D[第 4 步<br/>补安全能力]
    D --> E[第 5 步<br/>扩展生产能力]

```

每一步的建议如下：

| 阶段 | 先做什么 | 做到什么程度算完成 |
| --- | --- | --- |
| 第 1 步：跑通 mock Adapter | 在本地启动一个 Adapter，先返回模拟 Tool 列表和模拟订单数据 | `GET /tools` 和 `POST /tools/orders/get` 能返回 JSON |
| 第 2 步：接真实下游网关 | 在 Adapter 中配置 openMCP 网关地址、appKey/appSecret、token | Adapter 能调用下游 `tools/list` 和 `eleme.order.getOrder` |
| 第 3 步：接一个智能体平台 | 先选一种上游形态，例如 HTTP Tool 或标准 MCP Client | 智能体能通过 Adapter 查询订单 |
| 第 4 步：补安全能力 | 增加上游鉴权、日志脱敏、错误映射、token 更新机制 | appSecret/token 不出现在智能体配置、前端和日志中 |
| 第 5 步：扩展生产能力 | 支持多租户、多商户、多 Tool、限流、审计和监控 | 能支撑真实 ISV 生产流量和问题排查 |

最小 Adapter 至少包含 4 个函数：

| 函数 | 作用 |
| --- | --- |
| `compactJson(arguments)` | 把 Tool 参数转成紧凑 JSON，保证签名原文稳定 |
| `createSignature(...)` | 按开放平台规则生成 `signature` |
| `callCanyinMcp(toolName, arguments)` | 组装 Header、JSON-RPC 请求体并调用下游 openMCP 网关 |
| `parseMcpJsonRpcResponse(responseText)` | 从 streamable-http 响应中提取 JSON-RPC result 或 error |

### 8.5 核心代码片段

以下代码片段使用 Node.js 表达核心逻辑，方便 ISV 理解。生产实现不限语言，Java、Go、Node.js、Python 等后端技术栈都可以。

#### 8.5.1 生成紧凑 JSON

签名中的 `argumentsJson` 必须和实际请求体中的 Tool 参数一致。建议统一由一个函数生成，避免签名时一套 JSON、发请求时另一套 JSON。

```js
function compactJson(value) {
  return JSON.stringify(value || {});
}

const argumentsJson = compactJson({ orderId: "xxx" });
// 输出：{"orderId":"xxx"}

```

#### 8.5.2 生成 signature

```js
const crypto = require("node:crypto");

function sha256Hex(text) {
  return crypto.createHash("sha256").update(text, "utf8").digest("hex");
}

function createSignature({ appKey, appSecret, token, toolName, timestamp, argumentsJson }) {
  const raw = `${appKey}${toolName}${timestamp}${token}${argumentsJson}${appSecret}`;
  return sha256Hex(raw);
}

```

签名原文顺序不能调整：

```text
appKey + toolName + timestamp + token + argumentsJson + appSecret

```

#### 8.5.3 调用下游 openMCP 网关

```js
async function callCanyinMcp({ gatewayUrl, appKey, appSecret, token, toolName, args }) {
  const timestamp = String(Date.now());
  const argumentsJson = JSON.stringify(args || {});
  const signature = createSignature({
    appKey,
    appSecret,
    token,
    toolName,
    timestamp,
    argumentsJson,
  });

  const body = {
    jsonrpc: "2.0",
    id: Date.now(),
    method: "tools/call",
    params: {
      name: toolName,
      arguments: args || {},
    },
  };

  const response = await fetch(gatewayUrl, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json, text/event-stream",
      "User-Agent": "openmcp",
      app_key: appKey,
      token,
      timestamp,
      "req-id": `${crypto.randomUUID()}|${timestamp}`,
      signature,
    },
    body: JSON.stringify(body),
  });

  return parseMcpJsonRpcResponse(await response.text());
}

```

#### 8.5.4 解析 streamable-http 响应

```js
function parseMcpJsonRpcResponse(text) {
  const trimmed = text.trim();
  if (!trimmed) return {};

  try {
    return JSON.parse(trimmed);
  } catch {
    // Not a plain JSON response; continue with event-stream parsing.
  }

  const messages = [];
  for (const line of trimmed.split(/\r?\n/)) {
    if (!line.startsWith("data:")) continue;
    const data = line.slice("data:".length).trim();
    if (!data || data === "[DONE]") continue;
    messages.push(JSON.parse(data));
  }
  return messages.length > 0 ? messages[messages.length - 1] : { raw: text };
}
```

#### 8.5.5 暴露 HTTP Tool 给平台型 Agent

coze.cn、Hermes、悟空等平台如果支持 HTTP Tool，可以只调用 SaaS 服务端 Adapter 的 HTTP API。平台不需要知道 appSecret、token 和签名算法。

```js
// POST /tools/orders/get
async function handleGetOrder(req, res) {
  const body = await readJsonBody(req);
  const result = await callCanyinMcp({
    gatewayUrl: process.env.TBSG_GATEWAY_URL,
    appKey: process.env.TBSG_APP_KEY,
    appSecret: process.env.TBSG_APP_SECRET,
    token: process.env.TBSG_TOKEN,
    toolName: "eleme.order.getOrder",
    args: { orderId: body.orderId },
  });
  writeJson(res, 200, result);
}

```

### 8.6 完整可运行 Demo

下面是一份完整可运行的最小 SaaS 服务端 Adapter Demo。它只有一个文件，使用 Node.js 内置模块，不需要安装第三方依赖。

这个 Demo 包含：

*   `GET /health`：健康检查。
    
*   `GET /tools`：返回可用 Tool 列表。
    
*   `POST /tools/orders/get`：平台 HTTP Tool 查询订单示例。
    
*   `GET /tools/users/current`：查询授权主体示例。
    
*   `POST /mcp`：简化的 JSON-RPC MCP 风格入口，支持 `tools/list` 和 `tools/call`。
    
*   mock 模式：不需要真实凭证，可直接运行。
    
*   真实网关模式：配置环境变量后，Adapter 会调用餐饮开放平台 openMCP 网关。
    

#### 8.6.1 完整代码

```js
#!/usr/bin/env node

const http = require("node:http");
const crypto = require("node:crypto");

const PORT = Number(process.env.PORT || 8787);
const MOCK_MODE = process.env.MOCK_MODE !== "false";

// ─── 日志工具 ───────────────────────────────────────────────────────────────
function log(level, msg, extra) {
  const ts = new Date().toISOString();
  const line = `[${ts}] [${level}] ${msg}`;
  if (extra !== undefined) {
    console.log(line, typeof extra === "object" ? JSON.stringify(extra) : extra);
  } else {
    console.log(line);
  }
}
const logInfo = (msg, extra) => log("INFO ", msg, extra);
const logWarn = (msg, extra) => log("WARN ", msg, extra);
const logError = (msg, extra) => log("ERROR", msg, extra);
// ────────────────────────────────────────────────────────────────────────────

const config = {
  gatewayUrl: process.env.TBSG_GATEWAY_URL || "",
  appKey: process.env.TBSG_APP_KEY || "",
  appSecret: process.env.TBSG_APP_SECRET || "",
  token: process.env.TBSG_TOKEN || "",
};

const toolSchemas = [
  {
    name: "eleme.order.getOrder",
    description: "根据订单 ID 获取订单信息",
    inputSchema: {
      type: "object",
      properties: {
        orderId: { type: "string", description: "订单 ID" },
      },
      required: ["orderId"],
    },
  },
  {
    name: "eleme.user.getUser",
    description: "获取当前授权主体信息",
    inputSchema: {
      type: "object",
      properties: {},
    },
  },
];

function compactJson(value) {
  return JSON.stringify(value || {});
}

function sha256Hex(text) {
  return crypto.createHash("sha256").update(text, "utf8").digest("hex");
}

function createSignature({ appKey, appSecret, token, toolName, timestamp, argumentsJson }) {
  const raw = `${appKey}${toolName}${timestamp}${token}${argumentsJson}${appSecret}`;
  return sha256Hex(raw);
}

function createReqId(timestamp) {
  // 网关要求 req-id 格式为「无连字符大写 UUID hex | timestamp」
  const uuidHex = crypto.randomUUID().replace(/-/g, "").toUpperCase();
  return `${uuidHex}|${timestamp}`;
}

function requireRealGatewayConfig() {
  const envByKey = {
    gatewayUrl: "TBSG_GATEWAY_URL",
    appKey: "TBSG_APP_KEY",
    appSecret: "TBSG_APP_SECRET",
    token: "TBSG_TOKEN",
  };
  const missing = Object.entries(config)
    .filter(([, value]) => !value)
    .map(([key]) => envByKey[key]);
  if (missing.length > 0) {
    throw Object.assign(new Error(`real gateway mode missing env: ${missing.join(", ")}`), {
      statusCode: 500,
    });
  }
}

async function readJsonBody(req) {
  const chunks = [];
  for await (const chunk of req) chunks.push(chunk);
  const text = Buffer.concat(chunks).toString("utf8").trim();
  if (!text) return {};
  try {
    return JSON.parse(text);
  } catch (error) {
    throw Object.assign(new Error(`invalid JSON body: ${error.message}`), {
      statusCode: 400,
    });
  }
}

function writeJson(res, statusCode, body) {
  const text = JSON.stringify(body, null, 2);
  res.writeHead(statusCode, {
    "Content-Type": "application/json; charset=utf-8",
    "Content-Length": Buffer.byteLength(text),
  });
  res.end(text);
}

function parseMcpJsonRpcResponse(text) {
  const trimmed = text.trim();
  if (!trimmed) return {};

  try {
    return JSON.parse(trimmed);
  } catch {
    // Not a plain JSON response; continue with event-stream parsing.
  }

  const messages = [];
  for (const line of trimmed.split(/\r?\n/)) {
    if (!line.startsWith("data:")) continue;
    const data = line.slice("data:".length).trim();
    if (!data || data === "[DONE]") continue;
    try {
      messages.push(JSON.parse(data));
    } catch {
      messages.push({ raw: data });
    }
  }
  if (messages.length > 0) return messages[messages.length - 1];
  return { raw: text };
}

function mockToolCall(toolName, args) {
  if (toolName === "eleme.order.getOrder") {
    if (!args.orderId) {
      throw Object.assign(new Error("missing required argument: orderId"), {
        statusCode: 400,
      });
    }
    return {
      orderId: args.orderId,
      status: "MOCK_CONFIRMED",
      shopName: "示例门店",
      totalAmount: 12800,
      currency: "CNY",
      note: "这是 mock 数据。设置 MOCK_MODE=false 并配置真实凭证后才会调用餐饮开放平台 openMCP 网关。",
    };
  }
  if (toolName === "eleme.user.getUser") {
    return {
      userId: "mock-user",
      authorizedShops: [{ shopId: "mock-shop-1", shopName: "示例门店" }],
      note: "这是 mock 数据。",
    };
  }
  throw Object.assign(new Error(`unknown tool: ${toolName}`), {
    statusCode: 404,
  });
}

async function listTools() {
  if (MOCK_MODE) {
    logInfo("listTools: mock mode, returning local schemas");
    return { mock: true, tools: toolSchemas };
  }

  requireRealGatewayConfig();
  logInfo("listTools: fetching from gateway", { url: config.gatewayUrl });

  let response;
  try {
    response = await fetch(config.gatewayUrl, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json, text/event-stream",
        "User-Agent": "openmcp",
        app_key: config.appKey,
      },
      body: JSON.stringify({
        jsonrpc: "2.0",
        id: Date.now(),
        method: "tools/list",
        params: {},
      }),
    });
  } catch (fetchErr) {
    logError("listTools: fetch threw exception", {
      message: fetchErr.message,
      cause: fetchErr.cause ? String(fetchErr.cause) : undefined,
      stack: fetchErr.stack,
    });
    throw Object.assign(new Error(`fetch failed: ${fetchErr.message}`), {
      statusCode: 502,
    });
  }

  logInfo("listTools: gateway responded", { status: response.status });
  const parsed = parseMcpJsonRpcResponse(await response.text());
  if (!response.ok) {
    logWarn("listTools: gateway non-2xx", { status: response.status, parsed });
    throw Object.assign(new Error(`gateway HTTP ${response.status}`), {
      statusCode: 502,
      details: parsed,
    });
  }
  return parsed;
}

async function callCanyinMcp(toolName, args) {
  if (MOCK_MODE) {
    return {
      mock: true,
      toolName,
      result: mockToolCall(toolName, args || {}),
    };
  }

  requireRealGatewayConfig();
  logInfo(`callCanyinMcp: calling tool "${toolName}"`, { url: config.gatewayUrl, args });

  const timestamp = String(Date.now());
  const argumentsJson = compactJson(args);
  const signature = createSignature({
    appKey: config.appKey,
    appSecret: config.appSecret,
    token: config.token,
    toolName,
    timestamp,
    argumentsJson,
  });

  let response;
  try {
    response = await fetch(config.gatewayUrl, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json, text/event-stream",
        "User-Agent": "openmcp",
        app_key: config.appKey,
        token: config.token,
        timestamp,
        "req-id": createReqId(timestamp),
        signature,
      },
      body: JSON.stringify({
        jsonrpc: "2.0",
        id: Date.now(),
        method: "tools/call",
        params: {
          name: toolName,
          arguments: args || {},
        },
      }),
    });
  } catch (fetchErr) {
    logError(`callCanyinMcp: fetch threw exception for tool "${toolName}"`, {
      message: fetchErr.message,
      cause: fetchErr.cause ? String(fetchErr.cause) : undefined,
      stack: fetchErr.stack,
    });
    throw Object.assign(new Error(`fetch failed: ${fetchErr.message}`), {
      statusCode: 502,
    });
  }

  logInfo(`callCanyinMcp: gateway responded for tool "${toolName}"`, { status: response.status });
  const parsed = parseMcpJsonRpcResponse(await response.text());
  if (!response.ok) {
    logWarn(`callCanyinMcp: gateway non-2xx for tool "${toolName}"`, { status: response.status, parsed });
    throw Object.assign(new Error(`gateway HTTP ${response.status}`), {
      statusCode: 502,
      details: parsed,
    });
  }
  return parsed;
}

async function handleMcpJsonRpc(body) {
  if (body.method === "tools/list") {
    const listed = await listTools();
    return {
      jsonrpc: "2.0",
      id: body.id ?? null,
      result: MOCK_MODE ? { tools: toolSchemas } : listed.result || listed,
    };
  }

  if (body.method === "tools/call") {
    const toolName = body.params && body.params.name;
    const args = (body.params && body.params.arguments) || {};
    if (!toolName) {
      return {
        jsonrpc: "2.0",
        id: body.id ?? null,
        error: { code: -32602, message: "missing params.name" },
      };
    }
    return {
      jsonrpc: "2.0",
      id: body.id ?? null,
      result: await callCanyinMcp(toolName, args),
    };
  }

  return {
    jsonrpc: "2.0",
    id: body.id ?? null,
    error: { code: -32601, message: `method not found: ${body.method}` },
  };
}

function toPublicError(error) {
  return {
    error: {
      message: error.message,
      details: error.details || undefined,
    },
  };
}

const server = http.createServer(async (req, res) => {
  logInfo(`${req.method} ${req.url}`);
  try {
    const url = new URL(req.url, `http://${req.headers.host}`);

    if (req.method === "GET" && url.pathname === "/health") {
      return writeJson(res, 200, {
        ok: true,
        mockMode: MOCK_MODE,
        service: "canyin-mcp-adapter-demo",
      });
    }

    if (req.method === "GET" && url.pathname === "/tools") {
      return writeJson(res, 200, await listTools());
    }

    if (req.method === "POST" && url.pathname === "/tools/orders/get") {
      const body = await readJsonBody(req);
      const result = await callCanyinMcp("eleme.order.getOrder", {
        orderId: body.orderId,
      });
      return writeJson(res, 200, result);
    }

    if (req.method === "GET" && url.pathname === "/tools/users/current") {
      const result = await callCanyinMcp("eleme.user.getUser", {});
      return writeJson(res, 200, result);
    }

    if (req.method === "POST" && url.pathname === "/mcp") {
      const body = await readJsonBody(req);
      return writeJson(res, 200, await handleMcpJsonRpc(body));
    }

    return writeJson(res, 404, { error: { message: "not found" } });
  } catch (error) {
    logError(`request error: ${error.message}`, {
      statusCode: error.statusCode,
      cause: error.cause ? String(error.cause) : undefined,
      stack: error.stack,
    });
    return writeJson(res, error.statusCode || 500, toPublicError(error));
  }
});

server.listen(PORT, "127.0.0.1", () => {
  logInfo(`canyin MCP adapter demo listening on http://127.0.0.1:${PORT}`);
  logInfo(`mock mode: ${MOCK_MODE}`);
  logInfo("startup config", {
    gatewayUrl: config.gatewayUrl || "(not set)",
    appKey: config.appKey || "(not set)",
    appSecret: config.appSecret ? "(set)" : "(not set)",
    token: config.token ? "(set)" : "(not set)",
  });
});
```

#### 8.6.2 本地 mock 模式运行

mock 模式适合 ISV 先理解 Adapter 的上游接口形态，不需要真实 appKey、appSecret、token。

```bash
node canyin-mcp-adapter-demo.js

```

启动后访问：

```bash
curl http://127.0.0.1:8787/health

```

预期返回：

```json
{
  "ok": true,
  "mockMode": true,
  "service": "canyin-mcp-adapter-demo"
}

```

获取工具列表：

```bash
curl http://127.0.0.1:8787/tools

```

通过 HTTP Tool 查询订单：

```bash
curl -X POST http://127.0.0.1:8787/tools/orders/get \
  -H 'Content-Type: application/json' \
  -d '{"orderId":"demo-order-1"}'

```

通过 JSON-RPC 风格入口获取工具列表：

```bash
curl -X POST http://127.0.0.1:8787/mcp \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}'

```

通过 JSON-RPC 风格入口调用订单 Tool：

```bash
curl -X POST http://127.0.0.1:8787/mcp \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"eleme.order.getOrder","arguments":{"orderId":"demo-order-1"}}}'

```

#### 8.6.3 真实网关模式运行

真实网关模式会调用餐饮开放平台 openMCP 网关。请只在 SaaS/ISV 受控服务端配置真实凭证，不要把真实值提交到仓库或配置到智能体平台。

```bash
MOCK_MODE=false \
TBSG_GATEWAY_URL='https://open.shop.ele.me/OpenMcp/openapi/order/query/mcp/stream' \
TBSG_APP_KEY='<your-app-key>' \
TBSG_APP_SECRET='<your-app-secret>' \
TBSG_TOKEN='<your-access-token>' \
node canyin-mcp-adapter-demo.js

```

真实模式下仍然通过 Adapter 上游接口调用 eleme.order.getOrder：

```bash
curl -X POST http://127.0.0.1:8787/tools/orders/get \
  -H 'Content-Type: application/json' \
  -d '{"orderId":"<your-order-id>"}'

```

通过 Adapter 上游接口调用 eleme.user.getUser：

```bash
❯ curl  http://127.0.0.1:8787/tools/users/current

{
  "jsonrpc": "2.0",
  "id": 1781578088828,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "{\"id\":\"4D85CFF613334E****2FD52BA0C99D68|1781578088827\",\"result\":{\"userId\":3665****338348,\"userName\":\"manager71\",\"authorizedShops\":[{\"id\":15****264,\"name\":\"张**炒\",\"leaf\":true}]},\"error\":null}"
      }
    ],
    "isError": false
  }
}%
```

#### 8.6.4 Demo 到生产的改造点

Demo 只用于帮助 ISV 理解最小链路。进入生产前至少需要补齐以下能力：

| 能力 | Demo 状态 | 生产建议 |
| --- | --- | --- |
| 上游鉴权 | 未内置 | 增加 API Token、OAuth、内部网关鉴权或平台签名 |
| 凭证存储 | 使用环境变量 | 接入 KMS、配置中心、密钥管理系统或数据库加密存储 |
| 多租户 | 未内置 | 按 ISV 租户、商户、门店维护 appKey/token 映射 |
| token 刷新 | 未内置 | 接入开放平台授权流程，处理过期、解除授权和重新授权 |
| 错误映射 | 仅做最小返回 | 把签名失败、无权限、参数错误、token 失效映射为标准错误 |
| 监控审计 | 仅控制台日志 | 记录上游请求 ID、下游 `req-id`、Tool、参数摘要、耗时、错误码 |
| 限流熔断 | 未内置 | 增加调用频率控制、超时、重试和降级策略 |
| 数据脱敏 | 仅示例级别 | 对订单号、手机号、地址、用户信息、token 做脱敏和访问控制 |

## 九、订单服务 Tool 调用示例

### 9.1 工具发现

智能体平台应先通过 SaaS 服务端 Adapter 获取可用工具清单，而不是直接访问餐饮开放平台 openMCP 网关。

标准 MCP Client 的调用形态：

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/list",
  "params": {}
}

```

平台 HTTP Tool 的调用形态可由 ISV 自定义，例如：

```http
GET /tools

```

Adapter 再向餐饮开放平台 openMCP 网关发起下游 `tools/list` 请求。当前素材中可验证的订单服务 Tool 示例包括：

| Tool | 说明 |
| --- | --- |
| `eleme.order.getOrder` | 根据订单 ID 获取订单信息 |
| `eleme.user.getUser` | 获取授权用户信息 |

> 待确认：正式发布时的完整订单服务 Tool 清单、参数 schema 和权限边界。

### 9.2 查询订单详情

智能体用户的自然语言请求示例：

```text
帮我查询订单 xxx 的详情。

```

标准 MCP Client 到 Adapter 的 Tool 调用示例：

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "tools/call",
  "params": {
    "name": "eleme.order.getOrder",
    "arguments": {
      "orderId": "xxx"
    }
  }
}

```

平台 HTTP Tool 到 Adapter 的请求示例：

```http
POST /tools/orders/get

```
```json
{
  "orderId": "xxx"
}

```

Adapter 需要在服务端完成以下转换：

| 转换项 | Adapter 行为 |
| --- | --- |
| Tool 映射 | 将上游订单查询请求映射为下游 `eleme.order.getOrder` |
| 参数映射 | 将 `orderId` 写入下游 `arguments` |
| 权限校验 | 校验调用方、租户、商户授权和订单查询权限 |
| 签名生成 | 使用 `appKey + toolName + timestamp + token + argumentsJson + appSecret` 生成 `signature` |
| 下游调用 | 向餐饮开放平台 openMCP 网关发送 JSON-RPC `tools/call` |
| 返回处理 | 解析 streamable-http 响应，向上游返回订单结果或标准化错误 |

下游 MCP 请求体示例：

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "tools/call",
  "params": {
    "name": "eleme.order.getOrder",
    "arguments": {
      "orderId": "xxx"
    }
  }
}

```

调用前请确认：

*   当前 token 对应商户已授权该应用。
    
*   订单号归属于已授权商户或门店。
    
*   应用已具备订单查询相关权限。
    
*   `argumentsJson` 生成方式与签名算法一致。
    
*   Adapter 日志中可关联上游请求 ID 与下游 `req-id`。
    

### 9.3 获取授权主体信息

`eleme.user.getUser` 可用于确认当前 token 对应的授权主体和门店范围。实际返回字段以 Tool schema 和网关返回为准。

智能体或平台 HTTP Tool 不需要知道 token 内容，只需要调用 Adapter 暴露的工具，例如：

| 上游调用方式 | 示例 |
| --- | --- |
| 标准 MCP | 调用 `eleme.user.getUser`，参数 `{}` |
| HTTP Tool | 调用 `GET /tools/users/current` 或 ISV 自定义等价接口 |

## 十、联调验收

### 10.1 联调用例

| 用例 | 操作 | 期望结果 |
| --- | --- | --- |
| MCP Client 连接 Adapter | 在 Claude Code、Codex、OpenCode、Qoder 等 MCP Client 中配置 SaaS 服务端 Adapter | 客户端可连接 Adapter，未暴露餐饮开放平台 appSecret |
| 平台 HTTP Tool 调用 Adapter | 在 coze.cn、Hermes、悟空等平台配置 Adapter HTTP API | 平台可调用 Adapter 并获得结构化返回 |
| 获取 Tool 列表 | 通过 Adapter 调用 `tools/list` | 返回可用 Tool 列表、描述和参数 schema |
| 查询有效订单 | 通过 Adapter 调用 `eleme.order.getOrder`，传入有效订单号 | 返回订单信息，日志记录上游请求 ID 与下游 `req-id` |
| 租户映射正确 | 使用不同 SaaS 租户、商户、门店上下文发起调用 | Adapter 能选择正确 token 和授权范围，不发生越权 |
| openMCP 验签/限流 | 使用正确签名调用，再构造错误签名或高频调用 | 正确签名可通过；错误签名或超限请求返回明确错误 |
| 平台侧治理返回 | 调用订单查询后检查返回结果和日志 | openMCP 网关返回结果可被 Adapter 正确透出或标准化处理 |
| 查询无权限订单 | 使用不属于授权门店的订单号调用 | 返回明确错误，不应返回订单数据 |
| token 失效 | 使用过期 token 调用 Tool | Adapter 返回鉴权失败或重新授权提示，不暴露 token 明文 |
| 签名错误 | 构造签名参数不一致的下游调用 | 返回签名校验失败；Adapter 日志仅输出脱敏排查信息 |
| 参数错误 | 缺少 `orderId` 或传入非法格式 | Adapter 返回参数校验错误，并说明缺少字段 |
| streamable-http 响应解析 | 下游网关返回 JSON-RPC 响应 | Adapter 能提取 JSON-RPC result 或 error |
| 错误映射 | 下游返回权限、参数、鉴权、签名类错误 | 上游 Agent 能获得可读、可排查的错误说明 |

### 10.2 验收材料

联调完成后，建议保留以下材料：

Adapter 的上游接入方式说明：标准 MCP Server、HTTP Tool API 或内部 SDK。

openMCP 网关地址和环境说明。

`tools/list` 返回的 Tool 清单截图或日志。

成功调用 `eleme.order.getOrder` 的上游请求、下游请求参数摘要和脱敏响应。

失败场景的错误信息、上游请求 ID、下游 `req-id`、timestamp 和排查结论。

Adapter 租户映射、凭证管理、签名生成、streamable-http 解析、错误映射的实现说明。

如平台侧可提供，保留 openMCP 网关链路日志或 `req-id` 关联信息。

## 十一、常见问题

### Q1：为什么不建议让智能体直接连接餐饮开放平台 MCP？

餐饮开放平台 MCP 调用 `tools/call` 时需要生成 `signature`，签名依赖 appSecret、token、toolName、timestamp 和 `argumentsJson`。如果让智能体客户端或平台工作流直接处理这些信息，会带来以下问题：

*   appSecret 或 token 可能暴露在本地配置、平台配置、日志或前端包中。
    
*   不同智能体平台未必支持自定义 Header、签名算法或下游 streamable-http 解析。
    
*   多租户、商户授权、权限校验、审计日志难以统一治理。
    
*   签名失败、token 过期、权限不足等错误难以标准化排查。
    

因此建议 SaaS/ISV 在服务端建设 Adapter，由 Adapter 对上提供标准 MCP 或 HTTP Tool，对下完成餐饮开放平台签名和 openMCP 调用。

### Q2：Claude Code、Codex、OpenCode、Qoder 等 MCP Client 怎么接？

这类工具如果支持配置 MCP Server，应配置到 SaaS 服务端 Adapter 暴露的标准 MCP Server。Adapter 再负责：

*   返回 `tools/list` 所需的工具名称、描述和参数 schema。
    
*   接收 `tools/call` 并映射到餐饮开放平台 Tool。
    
*   服务端生成 `signature` 并调用 openMCP 网关。
    
*   解析 streamable-http 响应并返回给 MCP Client。
    

不要把餐饮开放平台 appSecret、token 或签名逻辑直接放进本地 MCP Client 配置。

### Q3：coze.cn、Hermes、悟空这类平台不支持自定义 MCP 签名怎么办？

如果平台支持 HTTP Tool 或 API Tool，建议在平台内配置 SaaS 服务端 Adapter 暴露的 HTTP API，例如 `POST /tools/orders/get`。平台只传业务参数，Adapter 负责签名、调用和错误映射。

如果平台只支持标准 MCP，则接入 Adapter 的标准 MCP Server。如果平台暂不支持 MCP，也不支持 HTTP Tool，需要先确认该平台是否有插件、Webhook、函数节点或服务调用能力；无法确认时升级人工。

### Q4：调用 Tool 时为什么签名失败？

常见原因包括：

*   `argumentsJson` 不是紧凑 JSON，存在空格或字段顺序差异。
    
*   签名使用的参数与实际请求体不一致。
    
*   timestamp 使用的不是毫秒级时间戳。
    
*   token 或 appSecret 与当前环境不匹配。
    
*   调用的 toolName 与签名中的 toolName 不一致。
    

Adapter 日志可以输出脱敏后的 toolName、timestamp、`argumentsJson` 摘要和 `req-id`，但不得输出完整 appSecret 或 token。

### Q5：为什么 `tools/list` 能成功，但 `tools/call` 失败？

`tools/list` 和 `tools/call` 的鉴权要求不同。当前示例中 `tools/list` 只携带 `app_key`，调用 Tool 时还需要 token、timestamp、`req-id` 和 `signature`。若 `tools/call` 失败，优先检查 token、签名、参数、商户授权和接口权限。

### Q6：订单查询返回无权限或空结果怎么办？

请检查：

*   商户是否已授权当前应用。
    
*   token 是否仍在有效期内。
    
*   订单是否属于已授权门店。
    
*   应用是否已申请订单查询权限。
    
*   订单号是否正确，是否属于当前环境。
    
*   Adapter 是否把上游租户正确映射到对应 appKey、token 和门店范围。
    

### Q7：streamable-http 响应没有结果怎么办？

请检查：

*   openMCP 网关地址是否正确。
    
*   HTTP 请求是否为 POST。
    
*   `Accept` 是否包含 `application/json, text/event-stream`。
    
*   Adapter 是否能同时处理普通 JSON 响应和 `text/event-stream` 中的 `data:` 消息。
    
*   网关是否返回 JSON-RPC `error`。
    
*   Adapter 是否把流式响应转换成上游平台可接收的返回格式。
    

### Q8：Python 示例还能用来做什么？

Python 示例可用于内部验证签名算法、下游 openMCP 网关调用、streamable-http 响应解析和 Tool 行为。正式接入时，ISV 应以 SaaS 服务端 Adapter 为生产形态，使用自身技术栈实现，不应把 Python 示例当作指定生产客户端或直接分发给外部客户。

## 十二、注意事项

*   本文档示例中的 `<your-app-key>`、`<your-app-secret>`、`<your-access-token>`、`<your-api-token>` 均为占位符，接入时请替换为真实值并妥善保管。
    
*   生产环境不要在智能体平台配置、本地 MCP Client 配置、前端代码、移动端包或公开仓库中硬编码 appSecret 和 token。
    
*   Adapter 日志不建议打印完整 appSecret、token、Authorization 或订单敏感字段，避免泄露敏感信息。
    
*   Adapter 需要维护上游调用方、ISV 租户、商户授权、门店范围和下游 token 的映射关系，避免越权查询。
    
*   当 token 过期、权限变更或商户解除授权时，需要重新获取或更新凭证。
    
*   订单服务的完整 Tool 清单以 `tools/list` 返回为准，不要只依赖本文档示例。
    
*   联调时请对订单号、手机号、地址、用户信息等敏感数据进行脱敏。