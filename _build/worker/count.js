// dj-count: counts how first nights end in "Would you sign it?" (T-89, Dec 22, 2026).
// POST / with one word (signed, fixed, overruled or held) adds one to that day's row and answers with the totals.
// POST / with "look" answers with the totals and adds nothing.
// GET / shows the totals and the last 60 days in plain text, for Josef.
// It keeps a day, a word and a number, and nothing about who sent it. An address is held in memory for up to a day, to
// slow down anyone pressing over and over; Cloudflare can restart a Worker and clear that, so look at the days for spikes. It needs one binding: a D1 database named DB. Opening its address once makes the table.
// Separate from intake.js and checkup.js on purpose. RUNBOOK section 9e.

const ORIGINS = [
  "https://dragomansjourney.com", "http://dragomansjourney.com",
  "https://www.dragomansjourney.com", "http://www.dragomansjourney.com"
];
const ENDS = {
  signed: "signed it",
  fixed: "said no over the account numbers, and it went live anyway",
  overruled: "said no without a reason, and it went live anyway",
  held: "stopped it"
};
// From one address. People at one office share an address, so these leave room for a team.
const PER_MINUTE = 10, PER_DAY = 30, DAY = 86400000;

const TABLE = "CREATE TABLE IF NOT EXISTS nights (day TEXT NOT NULL, ending TEXT NOT NULL, n INTEGER NOT NULL, PRIMARY KEY (day, ending))";
const ADD = "INSERT INTO nights (day, ending, n) VALUES (?, ?, 1) ON CONFLICT (day, ending) DO UPDATE SET n = n + 1";
const TOTALS = "SELECT ending, SUM(n) AS n FROM nights GROUP BY ending";
const DAYS = "SELECT day, ending, n FROM nights WHERE day IN (SELECT DISTINCT day FROM nights ORDER BY day DESC LIMIT 60) ORDER BY day DESC, ending";

const pacificDay = (now) => new Intl.DateTimeFormat("en-CA", { timeZone: "America/Los_Angeles", year: "numeric", month: "2-digit", day: "2-digit" }).format(now);

function totals(rows) {
  const out = { total: 0 };
  for (const end of Object.keys(ENDS)) out[end] = 0;
  for (const r of rows) if (r.ending in ENDS) { out[r.ending] = r.n; out.total += r.n; }
  return out;
}
function reply(origin, status, obj) {
  const h = { "Content-Type": "application/json", "Cache-Control": "no-store", "Vary": "Origin" };
  if (ORIGINS.includes(origin)) h["Access-Control-Allow-Origin"] = origin;
  return new Response(JSON.stringify(obj), { status, headers: h });
}
const recent = new Map();   // address -> { asks this minute, when the minute started, nights added today, when the day started }
function tooMany(ip, adds, now) {
  if (recent.size > 5000) for (const [k, v] of recent) if (now - v.day > DAY) recent.delete(k);
  const r = recent.get(ip) || { asks: 0, minute: now, nights: 0, day: now };
  if (now - r.minute > 60000) Object.assign(r, { asks: 0, minute: now });
  if (now - r.day > DAY) Object.assign(r, { nights: 0, day: now });
  recent.set(ip, r);
  if (r.asks >= PER_MINUTE || (adds && r.nights >= PER_DAY)) return true;
  r.asks++;
  if (adds) r.nights++;
  return false;
}
async function board(db) {
  await db.prepare(TABLE).run();
  const [all, days] = await db.batch([db.prepare(TOTALS), db.prepare(DAYS)]);
  const t = totals(all.results), lines = [`dj-count is running. Nights counted: ${t.total}`, ""];
  for (const [end, words] of Object.entries(ENDS)) lines.push(`${String(t[end]).padStart(6)}  ${words}`);
  let day = "";
  for (const r of days.results) {
    if (r.day !== day) lines.push("", day = r.day);
    lines.push(`${String(r.n).padStart(6)}  ${ENDS[r.ending] || r.ending}`);
  }
  return lines.join("\n") + "\n";
}

export default {
  async fetch(request, env) {
    const text = (s, status = 200) => new Response(s, { status, headers: { "Content-Type": "text/plain; charset=utf-8", "Cache-Control": "no-store" } });
    if (request.method === "GET") {
      if (!env.DB) return text("dj-count is running, but it has no database yet. Add a D1 binding named DB.\n", 503);
      try { return text(await board(env.DB)); } catch (e) { return text("dj-count is running, but its database didn't answer.\n", 503); }
    }
    const origin = request.headers.get("Origin") || "";
    if (request.method !== "POST") return reply(origin, 405, { ok: false, error: "method" });
    if (!ORIGINS.includes(origin)) return reply(origin, 403, { ok: false, error: "origin" });
    if (Number(request.headers.get("Content-Length")) > 20) return reply(origin, 400, { ok: false, error: "ending" });
    const end = await request.text();
    if (end !== "look" && !Object.hasOwn(ENDS, end)) return reply(origin, 400, { ok: false, error: "ending" });
    if (tooMany(request.headers.get("CF-Connecting-IP") || "unknown", end !== "look", Date.now())) return reply(origin, 429, { ok: false, error: "wait" });
    try {
      const add = end === "look" ? [] : [env.DB.prepare(ADD).bind(pacificDay(Date.now()), end)];
      const all = (await env.DB.batch([...add, env.DB.prepare(TOTALS)])).at(-1);
      return reply(origin, 200, { ok: true, ...totals(all.results) });
    } catch (e) {
      return reply(origin, 503, { ok: false, error: "count" });
    }
  }
};
