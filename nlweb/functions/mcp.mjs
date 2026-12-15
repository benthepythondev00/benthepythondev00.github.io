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

export default async function handler(request) {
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
