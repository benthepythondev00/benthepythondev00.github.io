import { CATALOG } from "./catalog.mjs";
import { corsHeaders, failure, handleAsk, jsonResponse } from "./core.mjs";

export const config = { path: "/ask" };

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
        name: "Factory Bundles NLWeb endpoint",
        protocol: "NLWeb v0.55",
        method: "POST",
        example: { query: { text: "freight broker carrier onboarding under $100" } },
        mcp: `${originOf(request)}/mcp`
      }),
      {
        status: 405,
        headers: { "Content-Type": "application/json; charset=utf-8", Allow: "POST, OPTIONS", ...corsHeaders() }
      }
    );
  }
  if (method !== "POST") {
    return new Response(JSON.stringify(failure("INVALID_QUERY", "Use POST with an NLWeb JSON body.")), {
      status: 405,
      headers: { "Content-Type": "application/json; charset=utf-8", Allow: "POST, OPTIONS", ...corsHeaders() }
    });
  }

  let body;
  try {
    const text = await request.text();
    body = text ? JSON.parse(text) : null;
  } catch {
    const response = jsonResponse(400, failure("INVALID_QUERY", "Request body is not valid JSON."));
    return new Response(response.body, { status: response.status, headers: response.headers });
  }
  const response = handleAsk(CATALOG, body, originOf(request));
  return new Response(response.body, { status: response.status, headers: response.headers });
}
