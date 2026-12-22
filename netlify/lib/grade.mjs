// Website grader. Fetches a public web page and scores speed signals, SEO, and AI search readiness.
// It only reads what any visitor's browser would read. Private and internal addresses are refused.
import http from "node:http";
import https from "node:https";
import dns from "node:dns";
import net from "node:net";
import zlib from "node:zlib";

const UA = "Mozilla/5.0 (compatible; RevolvingMindGrader/1.0; +https://revolvingmindmedia.com/website-grader)";
const MAX_BYTES = 3_000_000;
const TOTAL_MS = 20_000;

const blocked = new net.BlockList();
for (const [a, p] of [["0.0.0.0", 8], ["10.0.0.0", 8], ["100.64.0.0", 10], ["127.0.0.0", 8], ["169.254.0.0", 16], ["172.16.0.0", 12],
  ["192.0.0.0", 24], ["192.0.2.0", 24], ["192.168.0.0", 16], ["198.18.0.0", 15], ["198.51.100.0", 24], ["203.0.113.0", 24], ["224.0.0.0", 4], ["240.0.0.0", 4]]) blocked.addSubnet(a, p, "ipv4");

export function publicAddress(ip) {
  const v = net.isIP(ip);
  if (v === 4) return !blocked.check(ip, "ipv4");
  // IPv6: only global unicast (2000::/3), minus ranges that can wrap or reach IPv4 and documentation space.
  if (v === 6) {
    const s = ip.toLowerCase();
    if (!/^[23][0-9a-f]{3}:/.test(s)) return false;
    return !(/^2002:/.test(s) || /^2001:0{0,4}:/.test(s) || /^2001:0?db8:/.test(s));
  }
  return false;
}

export class GradeError extends Error {}

export function cleanUrl(input) {
  let s = String(input || "").trim();
  if (!s || s.length > 300) throw new GradeError("Enter a website address, like yourbusiness.com.");
  if (!/^[a-z][a-z0-9+.-]*:\/\//i.test(s)) s = "https://" + s;
  let u;
  try { u = new URL(s); } catch { throw new GradeError("That doesn't look like a website address."); }
  if (!["http:", "https:"].includes(u.protocol) || u.username || u.password || u.port) throw new GradeError("Enter a regular website address, like yourbusiness.com.");
  const host = u.hostname.replace(/^\[|\]$/g, "");
  if (net.isIP(host) || !host.includes(".") || /\.(local|internal|localhost|test|example|invalid)$/i.test(host)) throw new GradeError("Enter a public website address, like yourbusiness.com.");
  u.hash = "";
  return u;
}

// The address check happens at connection time, so a name that changes its answer can't slip through.
function safeLookup(host, opts, cb) {
  dns.lookup(host, { all: true }, (err, list) => {
    if (err) return cb(err);
    if (!list.length || list.some((a) => !publicAddress(a.address))) return cb(new GradeError("That address isn't a public website."));
    if (opts && opts.all) return cb(null, list);
    cb(null, list[0].address, list[0].family);
  });
}

function getOnce(u, deadline, lookup) {
  return new Promise((resolve, reject) => {
    const left = deadline - Date.now();
    if (left <= 0) return reject(new GradeError("That website took too long to respond."));
    const t0 = Date.now();
    const req = (u.protocol === "https:" ? https : http).request(u, {
      method: "GET", lookup,
      headers: { "User-Agent": UA, Accept: "text/html,application/xhtml+xml,*/*;q=0.8", "Accept-Encoding": "gzip, br" },
    }, (res) => {
      const ttfb = Date.now() - t0;
      const enc = String(res.headers["content-encoding"] || "").toLowerCase();
      if (res.statusCode >= 300 && res.statusCode < 400 && res.headers.location) {
        res.destroy();
        return resolve({ status: res.statusCode, location: res.headers.location, ttfb });
      }
      let stream = res;
      if (enc === "gzip") stream = res.pipe(zlib.createGunzip());
      else if (enc === "br") stream = res.pipe(zlib.createBrotliDecompress());
      const parts = []; let size = 0;
      const done = () => resolve({ status: res.statusCode, headers: res.headers, enc, ttfb, body: Buffer.concat(parts).toString("utf8"), size });
      stream.on("data", (c) => { size += c.length; parts.push(c); if (size > MAX_BYTES) { res.destroy(); done(); } });
      stream.on("end", done);
      stream.on("error", (e) => (size ? done() : reject(e)));
      res.on("error", (e) => (size ? done() : reject(e)));
    });
    const timer = setTimeout(() => req.destroy(new GradeError("That website took too long to respond.")), left);
    req.on("close", () => clearTimeout(timer));
    req.on("error", reject);
    req.end();
  });
}

async function get(start, deadline, lookup) {
  let u = start;
  for (let i = 0; i < 6; i++) {
    const r = await getOnce(u, deadline, lookup);
    if (!r.location) return { ...r, url: u };
    u = cleanUrl(new URL(r.location, u).href);
  }
  throw new GradeError("That website redirects too many times.");
}

const attr = (tag, name) => {
  const m = tag.match(new RegExp(`\\s${name}\\s*=\\s*("([^"]*)"|'([^']*)'|([^\\s>]+))`, "i"));
  return m ? (m[2] ?? m[3] ?? m[4] ?? "").trim() : null;
};
const tags = (html, name) => html.match(new RegExp(`<${name}\\b[^>]*>`, "gi")) || [];
const meta = (html, key) => {
  for (const t of tags(html, "meta")) if ([attr(t, "name"), attr(t, "property")].some((v) => v && v.toLowerCase() === key)) return attr(t, "content") || "";
  return "";
};
const decode = (s) => s.replace(/&amp;/g, "&").replace(/&#39;|&apos;/g, "'").replace(/&quot;/g, '"').replace(/&nbsp;/g, " ").replace(/&lt;/g, "<").replace(/&gt;/g, ">");

export function robotsBlocks(txt, bot) {
  const groups = []; let cur = null, open = false;
  for (const raw of txt.split(/\r?\n/)) {
    const m = raw.replace(/#.*/, "").match(/^\s*([a-z-]+)\s*:\s*(.*?)\s*$/i);
    if (!m) continue;
    const k = m[1].toLowerCase(), v = m[2];
    if (k === "user-agent") { if (!open) { cur = { a: [], r: [] }; groups.push(cur); open = true; } cur.a.push(v.toLowerCase()); }
    else if (cur && (k === "disallow" || k === "allow")) { open = false; cur.r.push([k, v]); }
    else open = false;
  }
  let g = groups.filter((x) => x.a.includes(bot.toLowerCase()));
  if (!g.length) g = groups.filter((x) => x.a.includes("*"));
  const rules = g.flatMap((x) => x.r);
  return rules.some(([k, v]) => k === "disallow" && (v === "/" || v === "/*")) && !rules.some(([k, v]) => k === "allow" && (v === "/" || v === "/*"));
}

// Scores one page. Pure function, so it can be tested without a network.
export function score({ url, html, headers = {}, enc = "", ttfb = 0, size = 0, robots = "", sitemap = false, llms = false }) {
  const noScript = html.replace(/<(script|style|noscript|template)\b[\s\S]*?<\/\1>/gi, " ");
  const text = decode(noScript.replace(/<[^>]+>/g, " ")).replace(/\s+/g, " ").trim();
  const words = (text.match(/[\p{L}\p{N}']+/gu) || []).length;
  const title = decode((noScript.match(/<title[^>]*>([\s\S]*?)<\/title>/i) || [])[1] || "").trim();
  const desc = decode(meta(html, "description")).trim();
  const h1 = tags(noScript, "h1").length;
  const heads = (noScript.match(/<h[2-4]\b[^>]*>[\s\S]*?<\/h[2-4]>/gi) || []).map((h) => decode(h.replace(/<[^>]+>/g, "")).trim());
  const imgs = tags(noScript, "img");
  const alt = imgs.filter((t) => attr(t, "alt") !== null).length;
  const lazy = imgs.filter((t) => (attr(t, "loading") || "").toLowerCase() === "lazy").length;
  const scripts = tags(html, "script").filter((t) => attr(t, "src")).length;
  const ld = (html.match(/<script[^>]*application\/ld\+json[^>]*>[\s\S]*?<\/script>/gi) || []).join(" ");
  const types = [...ld.matchAll(/"@type"\s*:\s*(\[[^\]]*\]|"[^"]*")/g)].map((m) => m[1]).join(" ");
  const noindex = /noindex/i.test(meta(html, "robots")) || /noindex/i.test(String(headers["x-robots-tag"] || ""));
  const secure = url.protocol === "https:";
  const bots = ["GPTBot", "OAI-SearchBot", "ClaudeBot", "PerplexityBot", "Google-Extended"].filter((b) => robotsBlocks(robots, b));
  const questions = heads.filter((h) => h.endsWith("?")).length + (html.match(/<summary\b[^>]*>[^<]*\?/gi) || []).length;
  const kb = Math.round(size / 1024);
  const C = [];
  const add = (cat, name, weight, got, detail, fix) => C.push({ cat, name, weight, got: Math.max(0, Math.min(1, got)), detail, fix });

  add("speed", "Server response", 3, ttfb < 600 ? 1 : ttfb < 1500 ? 0.5 : 0, `The server answered in ${(ttfb / 1000).toFixed(1)} seconds.`, "Faster hosting or page caching gets the first response under 0.6 seconds.");
  add("speed", "Page weight", 2, kb < 150 ? 1 : kb < 500 ? 0.5 : 0, `The page code is ${kb} KB before images.`, "Trim unused code and page-builder extras so the page loads faster on phones.");
  add("speed", "Compression", 2, enc || kb < 10 ? 1 : 0, enc ? "The page is compressed when it's sent." : "The page is sent without compression.", "Turn on gzip or Brotli compression with your host.");
  add("speed", "Scripts", 2, scripts <= 12 ? 1 : scripts <= 25 ? 0.5 : 0, `The page loads ${scripts} script file${scripts === 1 ? "" : "s"}.`, "Remove plugins and trackers you no longer use.");
  add("speed", "Image loading", 1, imgs.length <= 4 || lazy >= imgs.length / 3 ? 1 : 0, `${lazy} of ${imgs.length} images wait to load until they're needed.`, "Lazy-load images below the first screen.");

  add("seo", "Secure connection", 2, secure ? 1 : 0, secure ? "The site uses HTTPS." : "The site isn't using HTTPS.", "Install an SSL certificate so browsers stop showing a warning.");
  add("seo", "Visible to Google", 3, noindex ? 0 : 1, noindex ? "The page tells search engines not to list it." : "Search engines are allowed to list the page.", "Remove the noindex setting so the page can appear in search.");
  add("seo", "Page title", 3, title.length >= 20 && title.length <= 65 ? 1 : title ? 0.5 : 0, title ? `The title is ${title.length} characters.` : "The page has no title.", "Write a title of 20 to 65 characters with your service and city.");
  add("seo", "Search description", 2, desc.length >= 70 && desc.length <= 165 ? 1 : desc ? 0.5 : 0, desc ? `The description is ${desc.length} characters.` : "The page has no search description.", "Add a 70 to 165 character summary that gives people a reason to click.");
  add("seo", "Main heading", 2, h1 === 1 ? 1 : h1 > 1 ? 0.5 : 0, `The page has ${h1} main heading${h1 === 1 ? "" : "s"}.`, "Use exactly one main heading that says what you do.");
  add("seo", "Works on phones", 3, meta(html, "viewport") ? 1 : 0, meta(html, "viewport") ? "The page is set up for phone screens." : "The page isn't set up for phone screens.", "Add mobile settings and a layout that adapts to small screens.");
  add("seo", "Image descriptions", 1, imgs.length ? alt / imgs.length : 1, imgs.length ? `${alt} of ${imgs.length} images have a description.` : "There are no images to describe.", "Add alt text so search engines and screen readers understand each image.");
  add("seo", "Sitemap", 2, sitemap ? 1 : 0, sitemap ? "A sitemap was found." : "No sitemap was found.", "Publish a sitemap and submit it in Google Search Console.");
  add("seo", "Share preview", 1, meta(html, "og:image") ? 1 : 0, meta(html, "og:image") ? "Links to the page show an image when shared." : "Links to the page have no share image.", "Add a branded share image for texts and social posts.");

  const biz = /LocalBusiness|Organization|ProfessionalService|Store|Restaurant|Dentist|Physician|Attorney|LegalService|HomeAndConstructionBusiness|MedicalBusiness/i.test(types);
  add("ai", "AI assistants allowed", 3, bots.length ? 0 : 1, bots.length ? `The site blocks ${bots.join(", ")}.` : "The site doesn't block the main AI assistants.", "Update robots.txt so AI assistants can read the site.");
  add("ai", "Business details for machines", 3, biz ? 1 : types ? 0.5 : 0, biz ? "The page labels your business details for search and AI." : types ? "The page has some labeled data, but not your business details." : "The page has no labeled business data.", "Add LocalBusiness schema with your name, services, and location.");
  add("ai", "Readable text", 3, words >= 300 ? 1 : words >= 120 ? 0.5 : 0, `About ${words} words can be read without running scripts.`, "Put clear text about your services on the page itself, not only in images or scripts.");
  add("ai", "Questions answered", 2, questions >= 3 ? 1 : questions ? 0.5 : 0, questions ? `${questions} heading${questions === 1 ? " is" : "s are"} written as a question.` : "No headings are written as customer questions.", "Add a short FAQ that answers what customers ask most.");
  add("ai", "Clear structure", 2, heads.length >= 4 ? 1 : heads.length ? 0.5 : 0, `The page has ${heads.length} section heading${heads.length === 1 ? "" : "s"}.`, "Break the page into short sections with descriptive headings.");
  add("ai", "AI guide file", 0.5, llms ? 1 : 0, llms ? "An llms.txt file was found." : "There's no llms.txt file. It's optional and still new.", "Consider an llms.txt file that summarizes your business for AI tools.");

  const cat = (c) => { const x = C.filter((i) => i.cat === c); return Math.round(100 * x.reduce((s, i) => s + i.got * i.weight, 0) / x.reduce((s, i) => s + i.weight, 0)); };
  const cats = { speed: cat("speed"), seo: cat("seo"), ai: cat("ai") };
  const overall = Math.round((cats.speed + cats.seo + cats.ai) / 3);
  const checks = C.map(({ cat, name, weight, got, detail, fix }) => ({ cat, name, status: got >= 0.95 ? "pass" : got > 0 ? "part" : "fail", impact: +(weight * (1 - got)).toFixed(2), detail, fix: got >= 0.95 ? "" : fix }));
  return { host: url.hostname.replace(/^www\./, ""), overall, cats, checks, top: checks.filter((c) => c.fix && c.impact >= 0.5).sort((a, b) => b.impact - a.impact).slice(0, 3).map((c) => c.name) };
}

export async function grade(input, { lookup = safeLookup } = {}) {
  const start = cleanUrl(input);
  const deadline = Date.now() + TOTAL_MS;
  let page;
  try { page = await get(start, deadline, lookup); }
  catch (e) {
    if (e instanceof GradeError) throw e;
    if (start.protocol === "https:" && !/^https:/i.test(String(input).trim())) {
      const h = new URL(start); h.protocol = "http:";
      try { page = await get(h, deadline, lookup); } catch (e2) { throw e2 instanceof GradeError ? e2 : new GradeError("We couldn't reach that website. Check the address and try again."); }
    } else throw new GradeError("We couldn't reach that website. Check the address and try again.");
  }
  if (page.status >= 400) throw new GradeError(`That website answered with an error (${page.status}). It may be blocking automated checks.`);
  if (!/html/i.test(String(page.headers["content-type"] || "")) && !/<html/i.test(page.body)) throw new GradeError("That address isn't a web page.");
  const side = (path) => get(new URL(path, page.url), Math.min(deadline, Date.now() + 5000), lookup).then((r) => (r.status === 200 ? r.body : "")).catch(() => "");
  const isText = (t) => t && !/<html|<!doctype/i.test(t.slice(0, 500));
  const [robotsRaw, llmsRaw] = await Promise.all([side("/robots.txt"), side("/llms.txt")]);
  const robots = isText(robotsRaw) ? robotsRaw : "";
  let sitemap = /^\s*sitemap\s*:/im.test(robots);
  if (!sitemap) sitemap = /<(urlset|sitemapindex)/i.test(await side("/sitemap.xml"));
  return score({ url: page.url, html: page.body, headers: page.headers, enc: page.enc, ttfb: page.ttfb, size: page.size, robots, sitemap, llms: !!isText(llmsRaw) });
}
