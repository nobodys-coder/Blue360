// Blue360 report receiver (Cloudflare Worker + D1).
// The Manager POSTs a plain-text diagnostic report; we store it and answer with its id.
// There is no read endpoint: reports are read with `wrangler d1 execute` by the maintainer.

const MAX_BODY = 64 * 1024;      // the Manager sends at most ~48 KB
const MAX_PER_DAY = 20;          // per client IP (stored only as a salted hash)

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === "/health") return text("ok");
    if (url.pathname !== "/report") return text("not found", 404);
    if (request.method !== "POST") return text("method not allowed", 405);
    // Not a secret (it ships in the app): it only keeps random scanners out.
    if (request.headers.get("X-Blue360-App") !== "report-v1") return text("forbidden", 403);

    const len = Number(request.headers.get("Content-Length") || "0");
    if (len > MAX_BODY) return text("too large", 413);
    const body = await request.text();
    if (body.length === 0 || body.length > MAX_BODY) return text("bad size", 400);

    const ipHash = await sha256Hex((request.headers.get("CF-Connecting-IP") || "?") + env.IP_SALT);
    const day = new Date().toISOString().slice(0, 10);
    const { n } = await env.DB.prepare(
      "SELECT COUNT(*) AS n FROM reports WHERE ip_hash = ?1 AND day = ?2").bind(ipHash, day).first();
    if (n >= MAX_PER_DAY) return text("rate limited", 429);

    const version = header(body, "version");
    const dongle = header(body, "dongle");
    const result = await env.DB.prepare(
      "INSERT INTO reports (created, day, ip_hash, country, version, dongle, body) VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7)")
      .bind(new Date().toISOString(), day, ipHash, request.cf?.country || "", version, dongle, body).run();
    return text("id=" + result.meta.last_row_id);
  },
};

// First "key: value" line of the report header (before the first blank line)
function header(body, key) {
  const head = body.split("\n\n", 1)[0];
  for (const line of head.split("\n")) {
    const i = line.indexOf(":");
    if (i > 0 && line.slice(0, i).trim().toLowerCase() === key) return line.slice(i + 1).trim().slice(0, 120);
  }
  return "";
}

async function sha256Hex(s) {
  const d = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s));
  return [...new Uint8Array(d)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

function text(s, status = 200) {
  return new Response(s, { status, headers: { "Content-Type": "text/plain; charset=utf-8" } });
}
