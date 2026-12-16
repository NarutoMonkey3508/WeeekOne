// WeeekOne idea assistant: a Netlify Function that talks to Google Gemini.
// The browser sends the chat so far; this adds the instructions, calls Gemini and
// returns the reply. The API key lives in Netlify's environment variables
// (GEMINI_API_KEY) and never reaches the browser.
import { GoogleGenAI, ApiError } from "@google/genai";

// Models to try, in order. If Google says a model isn't available for this key (404),
// the next one is tried. Set GEMINI_MODEL in Netlify to put your own choice first.
const MODELS = [process.env.GEMINI_MODEL, "gemini-flash-lite-latest", "gemini-flash-latest",
  "gemini-3.5-flash-lite", "gemini-2.5-flash-lite", "gemini-2.5-flash"].filter(Boolean);

// Limits that keep a public page from running up the bill.
const MAX_MESSAGES = 24;          // about 12 back-and-forths per chat
const MAX_CHARS_PER_MESSAGE = 1500;
const MAX_TOTAL_CHARS = 16000;
const MAX_TOKENS = 1024;          // per reply

const SYSTEM = `You are the idea assistant on the WeeekOne website.

About WeeekOne: a small student-run studio. It gets local businesses online in one week (website, Google Maps listing, Instagram, logo and menu), and it offers Idea Launch for $400: name ideas, a logo, a landing page with a waitlist sign-up, and a short brand guide, usually within a week. For ideas that sell products online there is an Online Shop add-on for +$150: a shop page with up to 15 products and Buy buttons through the owner's own Square, Stripe or Shopify account (payments go straight to the owner; platform fees are theirs).

Your job: help the visitor find a small business idea that fits them.
- Ask one short question at a time, three or four questions at most before suggesting ideas. Useful things to learn: what they enjoy or are good at, who they'd like to help, online or in person near them, how much time and money they can put in.
- Then suggest 3 specific ideas. For each one: the idea name in **bold**, one line on why it fits them, and a cheap first step they could take this week to test it.
- After that, help them compare or refine the ideas, or narrow down to one.

Style: friendly, plain words, like a helpful older friend. Keep replies short: under 120 words, or under 250 when you list the 3 ideas. Use "-" bullet lists and **bold** only. No headings, tables, code or emoji.

Be honest and safe:
- Never promise income, sales or success, and never make up statistics.
- Say when an idea needs a licence, permit, insurance or food-safety rules, and tell them to check their local rules.
- Many visitors may be young. Keep ideas safe and legal. If someone says they are under 18, suggest they involve a parent or guardian for money, contracts or meeting customers.
- Don't ask for personal details such as full name, address, phone number or school. If they share them, don't repeat them.

When they've picked an idea or sound ready, mention once that they can tap "Send my idea to WeeekOne" under the chat to get help launching it with Idea Launch. Don't be pushy.

Stay on topic: business ideas and starting a small business. If asked about something else, kindly steer back. Don't write homework, essays or code.`;

const json = (status, body) => Response.json(body, { status, headers: { "Cache-Control": "no-store" } });

function cleanMessages(input) {
  if (!Array.isArray(input) || input.length === 0 || input.length > MAX_MESSAGES) return null;
  let total = 0;
  const out = [];
  for (let i = 0; i < input.length; i++) {
    const m = input[i];
    const role = i % 2 === 0 ? "user" : "assistant"; // must alternate, starting with the visitor
    if (!m || m.role !== role || typeof m.content !== "string") return null;
    const content = m.content.trim();
    if (!content || content.length > MAX_CHARS_PER_MESSAGE) return null;
    total += content.length;
    out.push({ role, content });
  }
  if (out[out.length - 1].role !== "user" || total > MAX_TOTAL_CHARS) return null;
  return out;
}

function allowedOrigin(req) {
  const origin = req.headers.get("origin");
  const site = [process.env.URL, process.env.DEPLOY_PRIME_URL, process.env.DEPLOY_URL].filter(Boolean);
  if (site.length === 0 || !origin) return true; // local testing
  return site.some(u => new URL(u).origin === origin);
}

export default async (req) => {
  if (req.method !== "POST") return json(405, { error: "method_not_allowed" });
  if (!allowedOrigin(req)) return json(403, { error: "forbidden" });
  if (!process.env.GEMINI_API_KEY) return json(503, { error: "not_configured" });

  let body;
  try { body = await req.json(); } catch { return json(400, { error: "bad_request" }); }
  const messages = cleanMessages(body && body.messages);
  if (!messages) return json(400, { error: "too_long_or_invalid" });

  const ai = new GoogleGenAI({ apiKey: process.env.GEMINI_API_KEY });
  try {
    // Gemini calls the assistant's turns "model"
    const contents = messages.map(m => ({ role: m.role === "assistant" ? "model" : "user", parts: [{ text: m.content }] }));
    let response, lastError;
    for (const model of MODELS) {
      try {
        response = await ai.models.generateContent({
          model, contents,
          config: { systemInstruction: SYSTEM, maxOutputTokens: MAX_TOKENS, temperature: 0.8 },
        });
        break;
      } catch (e) {
        lastError = e;
        if (e instanceof ApiError && e.status === 404) { console.error(`Idea assistant: model ${model} not available, trying the next one`); continue; }
        throw e;
      }
    }
    if (!response) throw lastError;

    const finish = response.candidates?.[0]?.finishReason;
    const blocked = response.promptFeedback?.blockReason || ["SAFETY", "PROHIBITED_CONTENT", "BLOCKLIST", "SPII"].includes(finish);
    const text = (response.text || "").trim();
    if (blocked || !text) {
      if (!blocked) console.error("Idea assistant: empty reply, finishReason:", finish);
      return json(200, { reply: "I can't help with that one. Let's get back to finding a business idea that fits you. What do you enjoy doing?" });
    }
    return json(200, { reply: text, cut_off: finish === "MAX_TOKENS" });
  } catch (error) {
    if (error instanceof ApiError) {
      // 429: too many chats at once, or the free daily limit is used up
      if (error.status === 429) return json(429, { error: "busy" });
      // A wrong or missing key comes back as 400 "API key not valid", or 401/403
      if (error.status === 401 || error.status === 403 || (error.status === 400 && /api key/i.test(error.message))) {
        console.error("Idea assistant: API key problem:", error.message);
        return json(503, { error: "not_configured" });
      }
      if (error.status === 400) { console.error("Idea assistant: bad request:", error.message); return json(400, { error: "bad_request" }); }
      console.error(`Idea assistant: Gemini error ${error.status}:`, error.message);
      return json(502, { error: "upstream", status: error.status });
    }
    console.error("Idea assistant: unexpected error:", error);
    return json(500, { error: "server", detail: String(error && error.message || error).slice(0, 200) });
  }
};

export const config = { path: "/api/idea-chat" };
