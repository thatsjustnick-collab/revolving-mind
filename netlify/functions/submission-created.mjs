// Runs automatically every time someone submits a Netlify form on the site.
// Sends two branded emails through Resend (resend.com):
//   1. A lead alert to the Revolving Mind Media team
//   2. A confirmation to the person who filled out the form. It never repeats what they typed, because anyone can
//      enter someone else's address, and that would let strangers send messages from our domain.
// The website grader form sends the full report instead of the confirmation.
//
// Environment variables (set in Netlify > Project configuration > Environment variables):
//   RESEND_API_KEY   required. Your Resend API key.
//   NOTIFY_TO        optional. Who gets lead alerts. Comma-separate for more than one.
//                    Default: info@revolvingmindmedia.com
//   FROM_EMAIL       optional. Default: Revolving Mind Media <hello@revolvingmindmedia.com>
//   SEND_AUTOREPLY   optional. Set to "false" to stop the confirmation email to the sender.

import { grade } from "../lib/grade.mjs";

const SITE = "https://revolvingmindmedia.com";
const LOGO = `${SITE}/email-logo.png`;
const NETLIFY_FORMS = "https://app.netlify.com/projects/revolving-mind/forms";

const C = {
  navy: "#0A1530",
  navy2: "#16295A",
  orange: "#F26A21",
  ink: "#0A1530",
  body: "#3D4766",
  muted: "#6B7594",
  line: "#E3E7F0",
  page: "#EEF1F7",
  card: "#FFFFFF",
  soft: "#F6F8FC",
};
const FONT = "'Plus Jakarta Sans','Helvetica Neue',Helvetica,Arial,sans-serif";

const esc = (v) =>
  String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const nl2br = (v) => esc(v).replace(/\r?\n/g, "<br>");
// Only letters, so nobody can use the confirmation email to send a stranger a link or an ad in the name field.
const firstName = (n) => (String(n || "").trim().split(/\s+/)[0].match(/^[\p{L}\p{M}'\u2019-]{1,30}$/u) || ["there"])[0];
const oneLine = (v) => String(v || "").replace(/[\r\n\t]+/g, " ").trim().slice(0, 80);
const validEmail = (e) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(String(e || "").trim());

function received(iso) {
  const d = iso ? new Date(iso) : new Date();
  return d.toLocaleString("en-US", {
    timeZone: "America/Chicago", weekday: "short", month: "short", day: "numeric",
    year: "numeric", hour: "numeric", minute: "2-digit", timeZoneName: "short",
  });
}

// Shared frame: navy header with logo, orange rule, white card, quiet footer.
function frame({ preheader, inner, footer }) {
  return `<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light"><meta name="supported-color-schemes" content="light">
<title>Revolving Mind Media</title>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>
  @media (max-width:620px){ .px{padding-left:24px!important;padding-right:24px!important} .h1{font-size:26px!important} .stack td{display:block!important;width:100%!important} }
  a{color:${C.orange}}
</style>
</head>
<body style="margin:0;padding:0;background:${C.page};-webkit-text-size-adjust:100%;">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;color:${C.page};">${esc(preheader)}&#8199;&#65279;&#847;&#8199;&#65279;&#847;&#8199;&#65279;&#847;&#8199;&#65279;&#847;</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:${C.page};">
<tr><td align="center" style="padding:32px 12px;">
  <table role="presentation" width="600" cellpadding="0" cellspacing="0" style="width:100%;max-width:600px;">
    <tr><td style="background:${C.navy};border-radius:14px 14px 0 0;padding:26px 36px;" class="px">
      <a href="${SITE}" style="text-decoration:none;"><img src="${LOGO}" width="220" height="34" alt="Revolving Mind Media" style="display:block;border:0;width:220px;height:auto;"></a>
    </td></tr>
    <tr><td style="background:${C.orange};height:4px;line-height:4px;font-size:4px;">&nbsp;</td></tr>
    <tr><td style="background:${C.card};padding:40px 36px 36px;border-radius:0 0 14px 14px;font-family:${FONT};color:${C.body};" class="px">
      ${inner}
    </td></tr>
    <tr><td style="padding:24px 36px;font-family:${FONT};font-size:12px;line-height:1.6;color:${C.muted};text-align:center;" class="px">
      ${footer}
    </td></tr>
  </table>
</td></tr></table>
</body></html>`;
}

const eyebrow = (t) =>
  `<p style="margin:0 0 12px;font-size:12px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:${C.orange};">${esc(t)}</p>`;
const h1 = (html) =>
  `<h1 class="h1" style="margin:0 0 20px;font-family:${FONT};font-size:30px;line-height:1.18;font-weight:800;letter-spacing:-.02em;color:${C.ink};">${html}</h1>`;
const p = (html) => `<p style="margin:0 0 16px;font-size:16px;line-height:1.65;color:${C.body};">${html}</p>`;
const button = (href, label) => `
  <table role="presentation" cellpadding="0" cellspacing="0" style="margin:28px 0 8px;"><tr>
    <td style="background:${C.orange};border-radius:999px;">
      <a href="${href}" style="display:inline-block;padding:14px 26px;font-family:${FONT};font-size:15px;font-weight:700;color:#FFFFFF;text-decoration:none;border-radius:999px;">${esc(label)} &rarr;</a>
    </td></tr></table>`;
const quote = (text) => `
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:8px 0 0;"><tr>
    <td style="background:${C.soft};border-left:4px solid ${C.orange};border-radius:0 10px 10px 0;padding:18px 22px;font-size:15px;line-height:1.65;color:${C.ink};">${text}</td>
  </tr></table>`;
const label = (t) =>
  `<p style="margin:28px 0 8px;font-size:12px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:${C.muted};">${esc(t)}</p>`;

const TOPIC = {
  "Website": "a new website",
  "Monthly marketing": "monthly marketing",
  "Backend, portal, or app": "a backend, portal, or app build",
  "AI systems": "AI systems",
  "UX, brand, or print": "UX, brand, or print",
  "Not sure yet": "growing their business",
  "Athlete": "athlete marketing",
  "Investment": "an investment opportunity",
};

// 1. Lead alert for the team
export function buildLeadAlert(d, createdAt) {
  const name = esc(d.name || "Someone");
  const type = esc(d.inquiry_type || "General inquiry");
  const email = String(d.email || "").trim();
  const msg = String(d.message || "").trim();
  const row = (k, v) => `
    <tr>
      <td style="padding:12px 0;border-bottom:1px solid ${C.line};font-size:13px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:${C.muted};width:120px;vertical-align:top;">${k}</td>
      <td style="padding:12px 0;border-bottom:1px solid ${C.line};font-size:15px;color:${C.ink};vertical-align:top;">${v}</td>
    </tr>`;
  const subjectLine = `Re: Your ${d.inquiry_type || "inquiry"} with Revolving Mind Media`;
  const replyHref = validEmail(email) ? `mailto:${encodeURIComponent(email)}?subject=${encodeURIComponent(subjectLine)}` : SITE;

  const inner = `
    ${eyebrow("New website inquiry")}
    ${h1(`${name} wants to talk about <span style="color:${C.orange};">${esc(TOPIC[d.inquiry_type] || "working together")}</span>.`)}
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-top:2px solid ${C.ink};margin-top:8px;">
      ${row("Name", name)}
      ${row("Email", validEmail(email) ? `<a href="mailto:${esc(email)}" style="color:${C.orange};text-decoration:none;font-weight:600;">${esc(email)}</a>` : esc(email))}
      ${row("Inquiry", type)}
      ${d.company ? row("Company", esc(d.company)) : ""}
      ${d.package ? row("Package", esc(d.package)) : ""}
      ${d.preferred_day || d.preferred_time ? row("Call time", esc([d.preferred_day, d.preferred_time].filter(Boolean).join(", "))) : ""}
      ${row("Received", esc(received(createdAt)))}
    </table>
    ${label("Their message")}
    ${quote(msg ? nl2br(msg) : `<span style="color:${C.muted};">No message included.</span>`)}
    ${validEmail(email) ? button(replyHref, `Reply to ${firstName(d.name)}`) : ""}
    <p style="margin:18px 0 0;font-size:13px;color:${C.muted};">Hitting reply on this email also goes straight to ${name}. <a href="${NETLIFY_FORMS}" style="color:${C.orange};">See all submissions</a></p>`;

  return {
    subject: `New ${(oneLine(d.inquiry_type) || "website").toLowerCase()} inquiry from ${oneLine(d.name) || "your website"}`,
    html: frame({
      preheader: `${d.name || "Someone"} sent a ${d.inquiry_type || "website"} inquiry. ${msg.slice(0, 90)}`,
      inner,
      footer: `Sent from the contact form on <a href="${SITE}" style="color:${C.muted};">revolvingmindmedia.com</a>`,
    }),
    text: `New website inquiry\n\nName: ${d.name || ""}\nEmail: ${email}\nInquiry: ${d.inquiry_type || ""}\nCompany: ${d.company || ""}\nPackage: ${d.package || ""}\nCall time: ${[d.preferred_day, d.preferred_time].filter(Boolean).join(", ")}\nReceived: ${received(createdAt)}\n\nMessage:\n${msg || "(none)"}\n\nAll submissions: ${NETLIFY_FORMS}`,
  };
}

// 2. Confirmation for the person who filled out the form
export function buildAutoReply(d) {
  const first = esc(firstName(d.name));
  const type = String(d.inquiry_type || "");
  const lines = {
    "Website": "We'll look at your current site and goals and come back with the right package, a fixed price, and a launch date.",
    "Monthly marketing": "We'll review your search, ads, and social presence and recommend the monthly plan that fits where you want to grow.",
    "Backend, portal, or app": "Our development team will review what you need and map out the build, the timeline, and a fixed-price proposal.",
    "AI systems": "We'll look at where AI can save you time and win you more customers, from answering calls to booking appointments.",
    "UX, brand, or print": "Our design team will review your brand and experience and recommend where to start.",
    "Not sure yet": "We'll review what you shared and recommend the best place to start. No pressure.",
    "Athlete": "Our athlete team will review your goals and reach out to talk through your brand, your platform, and the partnerships that fit.",
    "Investment": "Our investment team will review what you shared and follow up to learn more about the business and where you want to take it.",
  };
  const next = lines[type] || "We'll review what you shared and come back with next steps.";
  const step = (n, title, text) => `
    <tr>
      <td style="width:40px;vertical-align:top;padding:0 0 18px;">
        <div style="width:28px;height:28px;line-height:28px;text-align:center;border:1.5px solid ${C.orange};border-radius:50%;font-size:13px;font-weight:700;color:${C.orange};">${n}</div>
      </td>
      <td style="vertical-align:top;padding:2px 0 18px;">
        <p style="margin:0 0 2px;font-size:15px;font-weight:700;color:${C.ink};">${title}</p>
        <p style="margin:0;font-size:14px;line-height:1.6;color:${C.body};">${text}</p>
      </td>
    </tr>`;

  const inner = `
    ${eyebrow("Message received")}
    ${h1(`Thanks, ${first}. <span style="color:${C.orange};">We're on it.</span>`)}
    ${p(`Your message just landed with the Revolving Mind Media team. A real person reads every inquiry, and you'll hear from us within one business day.`)}
    ${label("What happens next")}
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0">
      ${step(1, "We review your message", next)}
      ${step(2, "We reach out", "Expect a reply within one business day to set up a quick call.")}
      ${step(3, "We build the plan", "You get a clear recommendation, not a sales pitch.")}
    </table>
    ${button(SITE + "/pricing", "See our pricing")}
    <p style="margin:18px 0 0;font-size:14px;color:${C.muted};">Need to add something? Just reply to this email.</p>`;

  return {
    subject: "Thanks for reaching out to Revolving Mind Media",
    html: frame({
      preheader: `Thanks, ${firstName(d.name)}. We got your message and will reply within one business day.`,
      inner,
      footer: `<strong style="color:${C.ink};">Revolving Mind Media</strong><br>Boutique marketing agency &middot; Dallas, Texas<br><a href="${SITE}" style="color:${C.muted};">revolvingmindmedia.com</a><br><br>You're receiving this because you contacted us through our website.`,
    }),
    text: `Thanks, ${firstName(d.name)}. We got your message.\n\nA real person reads every inquiry, and you'll hear from us within one business day.\n\n${next}\n\nRevolving Mind Media\nDallas, Texas\n${SITE}`,
  };
}

// 3. Website grader report
export function buildReport(r) {
  const tone = (n) => (n >= 80 ? "#1B7F4B" : n >= 55 ? "#B45309" : "#B42318");
  const box = (n, t) => `<td align="center" style="padding:14px 6px;background:${C.soft};border-radius:10px;"><div style="font-size:26px;font-weight:800;color:${tone(n)};">${n}</div><div style="font-size:12px;color:${C.muted};">${t}</div></td>`;
  const word = { pass: "Good", part: "Could be better", fail: "Needs work" };
  const list = (cat, title) => `${label(title)}<table role="presentation" width="100%" cellpadding="0" cellspacing="0">${r.checks.filter((c) => c.cat === cat).map((c) => `
    <tr><td style="padding:12px 0;border-bottom:1px solid ${C.line};font-size:14px;line-height:1.55;color:${C.body};"><b style="color:${C.ink};">${esc(c.name)}: ${word[c.status]}</b><br>${esc(c.detail)}${c.fix ? `<br><span style="color:${C.ink};">Fix: ${esc(c.fix)}</span>` : ""}</td></tr>`).join("")}</table>`;
  const inner = `
    ${eyebrow("Your website report")}
    ${h1(`${esc(r.host)} scored <span style="color:${C.orange};">${r.overall} out of 100</span>.`)}
    <table role="presentation" width="100%" cellpadding="0" cellspacing="6"><tr>${box(r.cats.speed, "Speed signals")}${box(r.cats.seo, "Google search")}${box(r.cats.ai, "AI search")}</tr></table>
    ${r.top.length ? `${label("Start with these")}${quote(r.top.map((t, i) => `${i + 1}. ${esc(t)}`).join("<br>"))}` : ""}
    ${list("speed", "Speed signals")}${list("seo", "Google search")}${list("ai", "AI search readiness")}
    ${button(SITE + "/contact?type=Website", "Talk through your report")}
    <p style="margin:18px 0 0;font-size:13px;line-height:1.6;color:${C.muted};">This is an automated check of one page at one moment. It's general information, not a full audit, and a higher score doesn't guarantee rankings or results.</p>`;
  const lines = r.checks.map((c) => `${c.name}: ${word[c.status]}. ${c.detail}${c.fix ? " Fix: " + c.fix : ""}`).join("\n");
  return {
    subject: `Your website report: ${r.host} scored ${r.overall}/100`,
    html: frame({ preheader: `Speed ${r.cats.speed}, Google ${r.cats.seo}, AI search ${r.cats.ai}. Here's what to fix first.`, inner,
      footer: `<strong style="color:${C.ink};">Revolving Mind Media</strong><br>Boutique marketing agency &middot; Dallas, Texas<br><br>You're receiving this because you asked for a report at <a href="${SITE}/website-grader" style="color:${C.muted};">revolvingmindmedia.com/website-grader</a>.` }),
    text: `${r.host} scored ${r.overall}/100\nSpeed signals: ${r.cats.speed}\nGoogle search: ${r.cats.seo}\nAI search: ${r.cats.ai}\n\n${lines}\n\nTalk it through: ${SITE}/contact`,
  };
}

async function sendEmail(key, body) {
  const r = await fetch("https://api.resend.com/emails", {
    method: "POST",
    headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(`Resend ${r.status}: ${await r.text()}`);
  return r.json();
}

const env = (k) => (globalThis.Netlify?.env?.get?.(k) ?? process.env[k] ?? "").trim();

export default async (req) => {
  let payload;
  try {
    ({ payload } = await req.json());
  } catch {
    return new Response("Bad request", { status: 400 });
  }
  if (!payload || !["contact", "grader"].includes(payload.form_name)) return new Response("Ignored");

  const d = payload.data || {};
  if (d["bot-field"]) return new Response("Ignored");

  const key = env("RESEND_API_KEY");
  if (!key) {
    console.error("RESEND_API_KEY is not set. No emails sent.");
    return new Response("Missing API key", { status: 500 });
  }
  const from = env("FROM_EMAIL") || "Revolving Mind Media <hello@revolvingmindmedia.com>";
  const team = (env("NOTIFY_TO") || "info@revolvingmindmedia.com").split(",").map((s) => s.trim()).filter(Boolean);
  const sender = String(d.email || "").trim();

  if (payload.form_name === "grader") {
    // The site is graded again here, so the email only ever contains our own results.
    if (!validEmail(sender)) return new Response("Ignored");
    let r;
    try { r = await grade(d.website); } catch (e) { console.error(e); }
    const note = buildLeadAlert({ name: r ? r.host : "A visitor", email: sender, inquiry_type: "Website",
      message: r ? `Used the website grader on ${r.host}. Score: ${r.overall}/100 (speed ${r.cats.speed}, Google ${r.cats.seo}, AI search ${r.cats.ai}). Top fixes: ${r.top.join(", ") || "none"}.` : `Used the website grader on ${String(d.website || "").slice(0, 200)}, but the report could not be rebuilt. No report email was sent.` }, payload.created_at);
    const out = [sendEmail(key, { from, to: team, subject: `Website grader lead: ${r ? `${r.host} (${r.overall}/100)` : sender}`, html: note.html, text: note.text, reply_to: sender })];
    if (r) { const rep = buildReport(r); out.push(sendEmail(key, { from, to: [sender], subject: rep.subject, html: rep.html, text: rep.text, reply_to: team[0] })); }
    const done = await Promise.allSettled(out);
    done.forEach((x) => x.status === "rejected" && console.error(x.reason));
    return new Response("Sent");
  }

  const jobs = [];
  const alert = buildLeadAlert(d, payload.created_at);
  jobs.push(sendEmail(key, { from, to: team, subject: alert.subject, html: alert.html, text: alert.text, ...(validEmail(sender) ? { reply_to: sender } : {}) }));

  if (env("SEND_AUTOREPLY") !== "false" && validEmail(sender)) {
    const reply = buildAutoReply(d);
    jobs.push(sendEmail(key, { from, to: [sender], subject: reply.subject, html: reply.html, text: reply.text, reply_to: team[0] }));
  }

  const results = await Promise.allSettled(jobs);
  results.forEach((r) => r.status === "rejected" && console.error(r.reason));
  return new Response(results.every((r) => r.status === "fulfilled") ? "Sent" : "Partial failure", { status: 200 });
};
