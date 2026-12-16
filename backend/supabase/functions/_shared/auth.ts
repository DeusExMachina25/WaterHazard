// Device keys: the pod sends its key in the x-device-key header; the database keeps
// only the SHA-256 of it (devices.key_hash, 64 hex characters). A leaked database
// therefore doesn't leak working keys.
//
// SHA-256 without a salt is fine here because the keys are long and random
// (tools/make_device_key.ts makes 32 random bytes). Passwords chosen by people would
// need a slow hash instead.

export async function sha256Hex(text: string): Promise<string> {
  const bytes = new TextEncoder().encode(text);
  const digest = await crypto.subtle.digest("SHA-256", bytes);
  return [...new Uint8Array(digest)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

// Compare two strings in time that doesn't depend on where they first differ,
// so an attacker can't guess a hash one character at a time from response times.
export function timingSafeEqual(a: string, b: string): boolean {
  const ea = new TextEncoder().encode(a);
  const eb = new TextEncoder().encode(b);
  let diff = ea.length ^ eb.length;
  const n = Math.max(ea.length, eb.length);
  for (let i = 0; i < n; i++) diff |= (ea[i] ?? 0) ^ (eb[i] ?? 0);
  return diff === 0;
}

// A hash that matches no key, used when the device id is unknown so that the
// "unknown device" and "wrong key" paths take the same time.
const NO_MATCH = "0".repeat(64);

export async function keyMatches(
  providedKey: string | null,
  storedHash: string | null | undefined,
): Promise<boolean> {
  const provided = await sha256Hex(providedKey ?? "");
  const stored = (storedHash ?? NO_MATCH).trim().toLowerCase();
  const same = timingSafeEqual(provided, stored);
  return same && !!providedKey && !!storedHash;
}
