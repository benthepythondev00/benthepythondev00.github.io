// MIT License — sample extracted from benthepythondev00/mv3-stripe-license-lite
// Demonstrates MV3 install-key generation, Stripe Payment Link tagging, and direct license verification.

const KEY_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-";

export interface LiteVerifyResult {
  active: boolean;
  plan?: "monthly" | "lifetime";
  checkedAt: number;
}

export function createInstallKey(length = 32): string {
  const bytes = new Uint8Array(length);
  globalThis.crypto.getRandomValues(bytes);
  let out = "";
  for (let i = 0; i < length; i++) {
    out += KEY_ALPHABET[bytes[i] % KEY_ALPHABET.length];
  }
  return out;
}

export function buildStripePaymentLink(paymentLinkUrl: string, installKey: string): string {
  const url = new URL(paymentLinkUrl);
  url.searchParams.set("client_reference_id", installKey);
  return url.toString();
}

export async function checkInstallLicense(
  serverBaseUrl: string,
  productKey: string,
  installKey: string,
  fetchFn: typeof fetch = globalThis.fetch
): Promise<LiteVerifyResult> {
  const base = serverBaseUrl.replace(/\/+$/, "");
  const endpoint = `${base}/licenses/verify?product=${encodeURIComponent(
    productKey
  )}&key=${encodeURIComponent(installKey)}`;
  const res = await fetchFn(endpoint, { headers: { Accept: "application/json" } });
  if (!res.ok) {
    throw new Error(`License check failed with HTTP ${res.status}`);
  }
  const body = (await res.json()) as { active?: boolean; plan?: "monthly" | "lifetime" };
  return {
    active: Boolean(body.active),
    plan: body.plan,
    checkedAt: Date.now(),
  };
}
