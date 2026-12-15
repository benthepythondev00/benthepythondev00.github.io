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

function isWebRequest(value) {
  return Boolean(value && typeof value === "object" && typeof value.method === "string"
    && typeof value.url === "string" && typeof value.text === "function");
}

function eventToRequest(event) {
  const headers = new Headers(event.headers || {});
  const host = headers.get("host") || "factory-bundles-nlweb.netlify.app";
  const proto = headers.get("x-forwarded-proto") || "https";
  const url = event.rawUrl || `${proto}://${host}${event.path || "/ask"}`;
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

export async function handler(eventOrRequest, context) {
  void context;
  if (isWebRequest(eventOrRequest)) return handleRequest(eventOrRequest);
  const response = await handleRequest(eventToRequest(eventOrRequest || {}));
  return responseFromLambda(response);
}

export default handler;
