import { EmailMessage } from "cloudflare:email";

const ORIGINS = new Set(["https://saistars.com", "https://www.saistars.com"]);
const KINDS = new Set([
  "SBIR/STTR or grant partnership", "Research institution collaboration", "Industry R&D project",
  "Letter of support or pilot customer", "Academic project or mentorship", "Other",
]);
const EMAIL_RE = /^[^\s@<>"]{1,64}@[^\s@<>"]{1,255}\.[A-Za-z]{2,}$/;

const json = (status, body) =>
  new Response(JSON.stringify(body), { status, headers: { "content-type": "application/json", "cache-control": "no-store" } });

const clean = (v, max) => String(v ?? "").replace(/\r/g, "").trim().slice(0, max);
const b64 = (s) => btoa(String.fromCharCode(...new TextEncoder().encode(s)));
const encWord = (s) => `=?UTF-8?B?${b64(s)}?=`;
const wrap76 = (s) => s.replace(/.{1,76}/g, "$&\r\n");

function mime({ fromName, from, to, replyTo, subject, text }) {
  const id = `${crypto.randomUUID()}@saistars.com`;
  return [
    `From: ${encWord(fromName)} <${from}>`,
    `To: <${to}>`,
    `Reply-To: <${replyTo}>`,
    `Subject: ${encWord(subject)}`,
    `Message-ID: <${id}>`,
    `Date: ${new Date().toUTCString()}`,
    "MIME-Version: 1.0",
    "Content-Type: text/plain; charset=UTF-8",
    "Content-Transfer-Encoding: base64",
    "",
    wrap76(b64(text)),
  ].join("\r\n");
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname !== "/api/contact") return json(404, { ok: false, error: "not_found" });
    if (request.method !== "POST") return json(405, { ok: false, error: "method_not_allowed" });

    const origin = request.headers.get("origin");
    if (origin && !ORIGINS.has(origin)) return json(403, { ok: false, error: "forbidden_origin" });

    let d;
    try { d = await request.json(); } catch { return json(400, { ok: false, error: "bad_json" }); }

    // Spam checks: hidden honeypot field must stay empty; form must be open at least 3 seconds.
    if (clean(d.website, 200)) return json(200, { ok: true });
    if (Number(d.elapsed) < 3000) return json(429, { ok: false, error: "too_fast" });

    const name = clean(d.name, 200), email = clean(d.email, 254), org = clean(d.org, 200);
    const kind = KINDS.has(d.kind) ? d.kind : "Other";
    const msg = clean(d.msg, 5000);
    if (!name || !msg || !EMAIL_RE.test(email) || /[\n,;]/.test(email))
      return json(400, { ok: false, error: "invalid_fields" });

    const text = `New message from the saistars.com contact form\n\nName: ${name}\nEmail: ${email}\nOrganization: ${org || "-"}\nProject type: ${kind}\n\n${msg}\n`;
    try {
      const raw = mime({ fromName: env.FROM_NAME, from: env.FROM_ADDRESS, to: env.TO_ADDRESS, replyTo: email, subject: `SaiStar inquiry: ${kind} (${name})`, text });
      await env.SEND.send(new EmailMessage(env.FROM_ADDRESS, env.TO_ADDRESS, raw));
    } catch (e) {
      console.error("send failed", e && e.message);
      return json(502, { ok: false, error: "send_failed" });
    }
    return json(200, { ok: true });
  },
};
