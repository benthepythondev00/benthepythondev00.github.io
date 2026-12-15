import { CATALOG } from "./catalog.mjs";
import { corsHeaders, handleMcp } from "./core.mjs";

export const config = { path: "/mcp" };

function originOf(request) {
  try {
    return new URL(request.url).origin;
  } catch {
    return CATALOG.origin;
  }
}

function isWebRequest(value) {
  return Boolean(value && typeof value === "object" && typeof value.method === "string"
    && typeof value.url === "string" && typeof value.text === "function");
}

function eventToRequest(event) {
  const headers = new Headers(event.headers || {});
  const host = headers.get("host") || "factory-bundles-nlweb.netlify.app";
  const proto = headers.get("x-forwarded-proto") || "https";
  const url = event.rawUrl || `${proto}://${host}${event.path || "/mcp"}`;
  const method = String(event.httpMethod || event.method || "GET").toUpperCase();
  let body;
  if (event.body && method !== "GET" && method !== "HEAD") {
    body = event.isBase64Encoded ? Buffer.from(event.body, "base64") : event.body;
  }
  return new Request(url, { method, headers, body });
}

async function responseFromLambda(response) {
  const headers = {};
  response.headers.forEach((value, key) => { headers[key] = value; });
  return { statusCode: response.status, headers, body: await response.text(), isBase64Encoded: false };
}

async function handleRequest(request) {
  const method = String(request.method || "GET").toUpperCase();
  if (method === "OPTIONS") {
    return new Response(null, { status: 204, headers: corsHeaders() });
  }
  if (method === "GET" || method === "HEAD") {
    return new Response(
      JSON.stringify({
        name: "Factory Bundles Schema.org MCP server",
        transport: "streamable-http",
        method: "POST",
        protocolVersions: ["2025-03-26", "2025-06-18", "2024-11-05"]
      }),
      {
        status: 405,
        headers: { "Content-Type": "application/json; charset=utf-8", Allow: "POST, OPTIONS", ...corsHeaders() }
      }
    );
  }
  if (method !== "POST") {
    return new Response(
      JSON.stringify({ jsonrpc: "2.0", id: null, error: { code: -32600, message: "Use POST with a JSON-RPC 2.0 request." } }),
      {
        status: 405,
        headers: { "Content-Type": "application/json; charset=utf-8", Allow: "POST, OPTIONS", ...corsHeaders() }
      }
    );
  }

  let body;
  try {
    const text = await request.text();
    if (!text) throw new Error("empty body");
    body = JSON.parse(text);
  } catch {
    const payload = { jsonrpc: "2.0", id: null, error: { code: -32700, message: "Parse error: body must be valid JSON" } };
    return new Response(JSON.stringify(payload), {
      status: 400,
      headers: { "Content-Type": "application/json; charset=utf-8", ...corsHeaders() }
    });
  }
  const response = handleMcp(CATALOG, body, originOf(request));
  return new Response(response.body, { status: response.status, headers: response.headers });
}

export async function handler(eventOrRequest, context) {
  void context;
  if (isWebRequest(eventOrRequest)) return handleRequest(eventOrRequest);
  const response = await handleRequest(eventToRequest(eventOrRequest || {}));
  return responseFromLambda(response);
}

export default handler;
