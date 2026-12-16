// Makes a new device key and prints:
//   1. the key, for firmware/include/config.h (DEVICE_KEY), and
//   2. the SQL that registers the unit with only the key's SHA-256 hash.
//
// Usage, from backend/:
//   deno task key waterhazard-dock-01 "Yacht Club jetty, Hussain Sagar" dock
//
// The key is shown once. Put it in config.h (git-ignored), never in a commit or chat.

import { sha256Hex } from "../supabase/functions/_shared/auth.ts";

const [id, site = "Bench test, T-Works", variant = "dock"] = Deno.args;
if (!id || !/^[a-z0-9][a-z0-9-]{2,63}$/.test(id)) {
  console.error('usage: deno task key <device-id> ["site name"] [dock|outfall|lake]');
  console.error("device id: lower case, digits and dashes, e.g. waterhazard-dock-01");
  Deno.exit(1);
}
if (!["dock", "outfall", "lake"].includes(variant)) {
  console.error("variant must be dock, outfall or lake");
  Deno.exit(1);
}

const bytes = crypto.getRandomValues(new Uint8Array(32));
const key = [...bytes].map((b) => b.toString(16).padStart(2, "0")).join("");
const hash = await sha256Hex(key);
const sqlText = (s: string) => `'${s.replaceAll("'", "''")}'`;

console.log(
  `\n1) In firmware/include/config.h:\n\n#define DEVICE_ID  "${id}"\n#define DEVICE_KEY "${key}"\n`,
);
console.log("2) In the Supabase SQL editor:\n");
console.log(
  `insert into devices (id, variant, site_name, key_hash)\nvalues (${sqlText(id)}, ${sqlText(variant)}, ${
    sqlText(site)
  }, '${hash}');\n`,
);
