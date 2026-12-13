// dj-visits: stores what visitors do on dragomansjourney.com in D1 (T-73, TRACK-1, Dec 12, 2026).
// Cloudflare Worker with a D1 binding named DB (table: visits.schema.sql). The site's /visits.js sends it.
// It never writes the IP address, the user agent or any header: the user agent only picks a browser and
// system word, then is dropped. visits.deployed.js is the same code on one line, for pasting; change both.
const ORIGINS = ["https://dragomansjourney.com", "http://dragomansjourney.com",
  "https://www.dragomansjourney.com", "http://www.dragomansjourney.com"];
const TYPES = ["view", "scroll", "section", "leave", "click", "tool_start", "tool_result", "tool_action", "tool_error",
  "form_start", "form_field", "form_send", "js_error", "goal"];
const COLS = ["ts", "visitor", "visit", "visit_no", "seq", "page", "type", "name", "value", "ref", "utm", "landing",
  "returning", "band", "browser", "os", "country", "region", "extras"];
const ID = /^[0-9a-f]{16}$/;
const PAGE = /^[a-z0-9-]+\.html$/;
const WORD = /^[a-z0-9:._-]{1,64}$/;
const HOST = /^[a-z0-9.-]{1,100}$/;
const UTM = /^[a-z0-9_-]{0,40}$/;
const DAY = /^\d{4}-\d{2}-\d{2}$/;
const BOTS = /bot|crawl|spider|headless|preview|slurp|lighthouse/i;
const ROWS = 5;

function answer(origin, status) {
  const h = { "Vary": "Origin" };
  if (ORIGINS.includes(origin)) h["Access-Control-Allow-Origin"] = origin;
  return new Response(null, { status: status, headers: h });
}
const int = (n, max) => (Number.isInteger(n) && n >= 0 && n <= max ? n : null);
function word(v) {
  if (typeof v === "number" && Number.isFinite(v)) v = String(Math.round(v));
  return typeof v === "string" && WORD.test(v) ? v : null;
}
const ref = (v) => (typeof v === "string" && HOST.test(v) ? v : null);
const page = (v) => (typeof v === "string" && PAGE.test(v) ? v : null);
function utm(u) {
  if (!Array.isArray(u) || u.length !== 5 || !u.every((x) => typeof x === "string" && UTM.test(x))) return null;
  return u.join("") ? u.join("|") : null;
}
function browser(ua) {
  if (/SamsungBrowser/.test(ua)) return "samsung";
  if (/Edg(e|A|iOS)?\//.test(ua)) return "edge";
  if (/Firefox\/|FxiOS/.test(ua)) return "firefox";
  if (/Chrome\/|CriOS/.test(ua)) return "chrome";
  if (/Safari\//.test(ua)) return "safari";
  return "other";
}
function system(ua) {
  if (/iPhone|iPad|iPod/.test(ua)) return "ios";
  if (/Android/.test(ua)) return "android";
  if (/Windows/.test(ua)) return "windows";
  if (/Macintosh|Mac OS X/.test(ua)) return "mac";
  if (/Linux|X11|CrOS/.test(ua)) return "linux";
  return "other";
}
// One event, as a row in COLS order, or null when its type or page isn't one the site sends.
function row(e, head, ts, where) {
  if (!e || typeof e !== "object" || !TYPES.includes(e.t) || !page(e.p)) return null;
  const touch = e.t === "view" || e.t === "goal";
  let extras = null;
  if (e.t === "goal" && e.f && typeof e.f === "object") {
    const f = { r: e.f.r === "" ? "" : ref(e.f.r), u: utm(e.f.u), l: page(e.f.l), d: typeof e.f.d === "string" && DAY.test(e.f.d) ? e.f.d : null };
    extras = JSON.stringify(f);
  }
  return [ts, head.v, head.s, head.n, int(e.q, 100000), e.p, e.t, word(e.k), word(e.x),
    touch ? ref(e.r) : null, touch ? utm(e.u) : null, touch ? page(e.l) : null,
    e.t === "view" ? int(e.w, 1) : null, e.t === "view" && ["phone", "tablet", "desktop"].includes(e.b) ? e.b : null,
    where.browser, where.os, where.country, where.region, extras];
}

export default {
  async fetch(request, env) {
    const origin = request.headers.get("Origin") || "";
    if (request.method !== "POST") return answer(origin, 405);
    if (!ORIGINS.includes(origin)) return answer(origin, 403);
    const size = Number(request.headers.get("Content-Length") || 0);
    if (size > 8192) return answer(origin, 413);
    const buf = await request.arrayBuffer();
    if (buf.byteLength > 8192) return answer(origin, 413);
    const ua = request.headers.get("User-Agent") || "";
    if (BOTS.test(ua)) return answer(origin, 204);
    let data;
    try { data = JSON.parse(new TextDecoder().decode(buf)); } catch (e) { return answer(origin, 400); }
    if (!data || typeof data !== "object" || !ID.test(data.v) || !ID.test(data.s) || !Array.isArray(data.e)) return answer(origin, 400);
    const head = { v: data.v, s: data.s, n: int(data.n, 100000) };
    const cf = request.cf || {};
    const where = {
      browser: browser(ua), os: system(ua),
      country: typeof cf.country === "string" && /^[A-Z]{2}$/.test(cf.country) ? cf.country : null,
      region: typeof cf.regionCode === "string" && /^[A-Z0-9]{1,3}$/.test(cf.regionCode) ? cf.regionCode : null
    };
    const ts = Date.now();
    const rows = data.e.slice(0, 50).map((e) => row(e, head, ts, where)).filter(Boolean);
    if (!rows.length) return answer(origin, 204);
    const stmts = [];
    for (let i = 0; i < rows.length; i += ROWS) {
      const part = rows.slice(i, i + ROWS);
      const sql = "INSERT INTO events (" + COLS.join(", ") + ") VALUES " + part.map(() => "(" + COLS.map(() => "?").join(", ") + ")").join(", ");
      stmts.push(env.DB.prepare(sql).bind(...part.flat()));
    }
    // The Terms page says visit records are deleted after 13 months: each write also deletes any older row.
    const cut = new Date(ts);
    cut.setUTCMonth(cut.getUTCMonth() - 13);
    stmts.push(env.DB.prepare("DELETE FROM events WHERE ts < ?").bind(cut.getTime()));
    try { await env.DB.batch(stmts); } catch (e) { return answer(origin, 500); }
    return answer(origin, 204);
  }
};
