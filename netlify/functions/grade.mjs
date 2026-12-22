// POST /api/grade  {"url": "yourbusiness.com"}  ->  website grader result
import { grade, GradeError } from "../lib/grade.mjs";

const json = (body, status = 200) => new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json", "Cache-Control": "no-store" } });

export default async (req) => {
  if (req.method !== "POST") return json({ error: "Use POST." }, 405);
  let url;
  try { ({ url } = await req.json()); } catch { return json({ error: "Enter a website address." }, 400); }
  try { return json(await grade(url)); }
  catch (e) {
    if (e instanceof GradeError) return json({ error: e.message }, 422);
    console.error(e);
    return json({ error: "Something went wrong on our side. Try again in a minute." }, 500);
  }
};

export const config = { path: "/api/grade", rateLimit: { windowLimit: 8, windowSize: 60, aggregateBy: ["ip", "domain"] } };
