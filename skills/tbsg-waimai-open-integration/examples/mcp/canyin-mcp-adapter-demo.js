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
      note: "这是 mock 数据。设置 MOCK_MODE=false 并配置真实凭证后才会调用淘宝闪购服务商平台 openMCP 网关。",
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
