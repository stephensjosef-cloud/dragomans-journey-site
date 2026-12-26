// dj-intake: receives the site's forms and emails them to Josef.
// Cloudflare Worker with a "Send email" binding named SEB.
// T-103 (SEC-1, Dec 25, 2026): a bot check and a rate limit. Both are switched on in Cloudflare, not here, and the
// Worker runs without them. RUNBOOK section 9f. Opening the Worker's address says which ones are on.
//   TURNSTILE_SITEKEY (text) and TURNSTILE_SECRET (secret): Cloudflare Turnstile. With both set, nothing is emailed
//     without a passed check. A page sends the form as before, is told "check" with the sitekey, asks Turnstile, and
//     sends again with the token as "check".
//   DB (a D1 database): keeps the counts. Without it they are held in memory, which Cloudflare can clear at any time.
import { EmailMessage } from "cloudflare:email";

const TO = "stephens.josef@gmail.com";
const FROM = "intake@dragomansjourney.com";
const ORIGINS = [
  "https://dragomansjourney.com", "http://dragomansjourney.com",
  "https://www.dragomansjourney.com", "http://www.dragomansjourney.com",
  "https://stephensjosef-cloud.github.io", "http://localhost:8765"
];
const FORMS = {
  blueprint: { subject: "Blueprint request", need: ["name", "email"], fields: [
    ["name", "Name"], ["email", "Email"], ["phone", "Phone"], ["org", "Business or program"],
    ["run", "What they run"], ["pile", "Their pile"], ["never", "The part that never gets done"],
    ["yes", "Who says yes"], ["when", "When"], ["days", "Good days for Day 1"], ["heard", "How they found the site"]] },
  briefing: { subject: "Briefing request", need: ["name", "email"], fields: [
    ["name", "Name"], ["email", "Email"], ["role", "Role"], ["org", "Institution"], ["ask", "Asking for"],
    ["family", "Program family"], ["size", "Estate size"], ["stage", "Where the migration stands"],
    ["unsure", "What they're least sure about"], ["phone", "Phone"]] },
  dropin: { subject: "Drop-in list", need: ["email"], fields: [["name", "Name"], ["email", "Email"], ["org", "Business or program"]] },
  call: { subject: "Call request", need: ["name", "email"], fields: [
    ["name", "Name"], ["email", "Email"], ["phone", "Phone"], ["org", "Business or program"],
    ["topic", "About"], ["days", "Good times"], ["note", "Anything to know first"]] },
  list: { subject: "List", need: ["email", "list"], fields: [["list", "List"], ["email", "Email"], ["name", "Name"]] }
};
// The join lists on the Studio pages (T-10), and the February spots list (T-03).
const LISTS = ["birdleague", "deepcuts", "album", "spots-feb"];

// T-103: emails sent, by clock hour and by day (UTC). A room of people on one Wi-Fi shares an address, so one address
// gets enough for a workshop. ALL_DAY is the most the site can put in Josef's inbox in a day, whoever sends it.
const HOUR = 3600000, DAY = 24 * HOUR;
const ONE_HOUR = 20, ONE_DAY = 40, NETWORK_DAY = 60, ALL_DAY = 150;   // NETWORK_DAY: one whole IPv6 network, which can hold thousands of addresses
const BIGGEST = 200000;   // letters in one request; every box full is well under it
const TABLE = "CREATE TABLE IF NOT EXISTS sends (who TEXT NOT NULL, span TEXT NOT NULL, n INTEGER NOT NULL, ends INTEGER NOT NULL, PRIMARY KEY (who, span))";
const CLEAR = "DELETE FROM sends WHERE ends < ?";
const ADD = "INSERT INTO sends (who, span, n, ends) VALUES (?, ?, 1, ?) ON CONFLICT (who, span) DO UPDATE SET n = n + 1 RETURNING n";
const VERIFY = "https://challenges.cloudflare.com/turnstile/v0/siteverify";
const HOSTS = ["dragomansjourney.com", "www.dragomansjourney.com"];

function cors(origin) {
  const h = { "Access-Control-Allow-Methods": "POST, OPTIONS", "Access-Control-Allow-Headers": "Content-Type", "Vary": "Origin" };
  if (ORIGINS.includes(origin)) h["Access-Control-Allow-Origin"] = origin;
  return h;
}
function reply(origin, status, obj) {
  return new Response(JSON.stringify(obj), { status, headers: { ...cors(origin), "Content-Type": "application/json" } });
}
function b64(s) {
  const bytes = new TextEncoder().encode(s);
  let bin = "";
  for (const b of bytes) bin += String.fromCharCode(b);
  return btoa(bin);
}
const checkOn = (env) => Boolean(env.TURNSTILE_SITEKEY && env.TURNSTILE_SECRET);
async function siteverify(env, token, once) {
  const r = await fetch(VERIFY, { method: "POST", headers: { "Content-Type": "application/json" }, signal: AbortSignal.timeout(6000),
    body: JSON.stringify({ secret: env.TURNSTILE_SECRET, response: token, idempotency_key: once }) });
  return (await r.json()) || {};
}
// "yes", "no", or "down" when Cloudflare can't say: no answer after two tries, or a secret it doesn't know. A visitor
// can't cause "down", so that send goes through, inside the rate limit, with a line that tells Josef.
async function person(env, token) {
  if (typeof token !== "string" || !/^[\w.-]{1,2048}$/.test(token)) return "no";
  const once = crypto.randomUUID();   // the same on both tries, so an answer lost on the way back isn't a used-up token
  for (let tries = 0; tries < 2; tries++) {
    let a;
    try { a = await siteverify(env, token, once); } catch (e) { continue; }
    if (a.success) return HOSTS.includes(a.hostname) ? "yes" : "no";
    const why = a["error-codes"] || [];
    if (why.includes("invalid-input-secret") || why.includes("missing-input-secret")) return "down";
    if (!why.includes("internal-error")) return "no";
  }
  return "down";
}

// Who is sending: the address, or the first half of an IPv6 one (a home gets the whole second half) and, for that kind,
// the network it is in. Kept only as scrambled codes and cleared by the first send after the day is over.
async function sender(request, env) {
  let ip = request.headers.get("CF-Connecting-IP") || "unknown", network = "";
  if (ip.includes(":")) {
    const [front, back] = ip.split("::"), a = front.split(":"), b = back ? back.split(":") : [];
    if (ip.includes("::")) while (a.length + b.length < 8) a.push("0");
    const all = a.concat(b).map((x) => (x || "0").replace(/^0+(?=.)/, "").toLowerCase());
    ip = all.slice(0, 4).join(":");
    network = "network " + all.slice(0, 3).join(":");
  }
  const code = async (x) => [...new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode((env.TURNSTILE_SECRET || "dj-intake") + " " + x)))]
    .slice(0, 12).map((y) => y.toString(16).padStart(2, "0")).join("");
  return [await code(ip), network && await code(network)];
}
const memory = new Map();   // the counts when there is no database: "who span" -> { n, ends }
// Adds one to each [who, span, ends] and answers with the new counts.
async function add(env, now, rows) {
  if (env.DB) {
    try {
      const all = await env.DB.batch([env.DB.prepare(TABLE), env.DB.prepare(CLEAR).bind(now), ...rows.map((r) => env.DB.prepare(ADD).bind(...r))]);
      return all.slice(2).map((r) => r.results[0].n);
    } catch (e) { /* the database didn't answer: count in memory */ }
  }
  for (const [k, v] of memory) if (v.ends < now) memory.delete(k);
  return rows.map(([who, span, ends]) => {
    const r = memory.get(who + " " + span) || { n: 0, ends };
    r.n++;
    memory.set(who + " " + span, r);
    return r.n;
  });
}
async function tooMany(request, env) {
  const now = Date.now(), [who, network] = await sender(request, env), at = new Date(now).toISOString();
  const day = at.slice(0, 10), dayEnds = (Math.floor(now / DAY) + 1) * DAY;
  const [hour, own] = await add(env, now, [[who, at.slice(0, 13), (Math.floor(now / HOUR) + 1) * HOUR], [who, day, dayEnds]]);
  if (hour > ONE_HOUR || own > ONE_DAY) return true;   // stopped here, so one sender can't use up everyone's
  if (network && (await add(env, now, [[network, day, dayEnds]]))[0] > NETWORK_DAY) return true;
  const [all] = await add(env, now, [["everyone", day, dayEnds]]);
  return all > ALL_DAY;
}
// What the Worker's own address says, for Josef. Anyone can read it; it says on or off, never a key.
async function status(env) {
  let check = "off", limit = "on, but only in memory: there is no database named DB";
  if (checkOn(env)) {
    try {
      const why = (await siteverify(env, "status"))["error-codes"] || [];
      check = why.some((w) => w.endsWith("-input-secret")) ? "NOT WORKING: Cloudflare doesn't know this TURNSTILE_SECRET, so forms go through unchecked" : "on";
    } catch (e) { check = "on, but Cloudflare's check didn't answer just now"; }
  } else if (env.TURNSTILE_SITEKEY || env.TURNSTILE_SECRET) check = "off: it needs both TURNSTILE_SITEKEY and TURNSTILE_SECRET";
  if (env.DB) {
    try { await env.DB.prepare(TABLE).run(); limit = "on"; } catch (e) { limit = "on, but only in memory: the database didn't answer"; }
  }
  return "dj-intake is running\nBot check: " + check + "\nRate limit: " + limit + "\n";
}
const oneLine = (s) => String(s || "").replace(/[\r\n]+/g, " ").trim();

export default {
  async fetch(request, env) {
    const origin = request.headers.get("Origin") || "";
    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: cors(origin) });
    if (request.method !== "POST") return new Response(await status(env), { headers: { ...cors(origin), "Content-Type": "text/plain; charset=utf-8", "Cache-Control": "no-store" } });
    if (!ORIGINS.includes(origin)) return reply(origin, 403, { ok: false, error: "origin" });

    let data;
    try {
      const text = await request.text();
      if (text.length > BIGGEST) return reply(origin, 413, { ok: false, error: "size" });
      data = JSON.parse(text);
    } catch (e) { return reply(origin, 400, { ok: false, error: "json" }); }
    const form = data && typeof data.form === "string" && Object.hasOwn(FORMS, data.form) && FORMS[data.form];
    if (!form) return reply(origin, 400, { ok: false, error: "form" });
    // Bots: honeypot filled, or the form sent faster than a person could type.
    if (data.website || (typeof data.ms !== "object" && Number(data.ms) < 2500)) return reply(origin, 200, { ok: true });

    const f = data.fields || {};
    const val = (k) => (typeof f[k] === "string" || typeof f[k] === "number" ? String(f[k]) : "").slice(0, 2000).trim();
    for (const k of form.need) if (!val(k)) return reply(origin, 400, { ok: false, error: "missing " + k });
    const email = oneLine(val("email"));
    if (!/^[^\s@<>\x22]+@[^\s@<>\x22]+\.[^\s@<>\x22]+$/.test(email)) return reply(origin, 400, { ok: false, error: "email" });
    if (data.form === "list" && !LISTS.includes(val("list"))) return reply(origin, 400, { ok: false, error: "list" });

    let note = "";
    if (checkOn(env)) {
      const is = await person(env, data.check);
      if (is === "no") return reply(origin, 403, { ok: false, error: "check", sitekey: env.TURNSTILE_SITEKEY });
      if (is === "down") note = "The bot check couldn't run on this one. Open the dj-intake address to see why.\n";
    }
    if (await tooMany(request, env)) return reply(origin, 429, { ok: false, error: "wait" });

    const lines = form.fields.filter(([k]) => val(k)).map(([k, label]) => label + ":\n" + val(k) + "\n");
    const who = oneLine(val("org") || val("name") || email);
    // A list signup's subject is "List: <list> · <email>", so the lists can be counted in the inbox.
    const subject = data.form === "list" ? "List: " + val("list") + " · " + email : form.subject + ": " + who;
    const body = lines.join("\n") + "\nSent from dragomansjourney.com, " + new Date().toUTCString() + "\nReply to this email to answer them directly.\n" + note;
    const wrapped = b64(body).replace(/.{76}/g, "$&\r\n");
    const raw = [
      "From: Dragoman's Journey site <" + FROM + ">",
      "To: " + TO,
      "Reply-To: " + email,
      "Subject: =?UTF-8?B?" + b64(oneLine(subject).slice(0, 180)) + "?=",
      "Message-ID: <" + crypto.randomUUID() + "@dragomansjourney.com>",
      "Date: " + new Date().toUTCString(),
      "MIME-Version: 1.0",
      "Content-Type: text/plain; charset=utf-8",
      "Content-Transfer-Encoding: base64",
      "",
      wrapped
    ].join("\r\n");

    try {
      await env.SEB.send(new EmailMessage(FROM, TO, raw));
    } catch (e) {
      return reply(origin, 502, { ok: false, error: "send" });
    }
    return reply(origin, 200, { ok: true });
  }
};
