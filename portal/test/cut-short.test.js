// GitHub's request for a pull request, cut short after each of its queries, and
// the same delivery again (webhook and onPull in src/github.js): nothing is
// lost, and nothing is written, moved, paid or told twice.
import { describe, it, expect, beforeEach, afterEach, vi } from "vitest";
import { env } from "cloudflare:workers";
import worker from "../src/index.js";
import { wipe, person, request, ending } from "./helpers.js";
import { newIsolate } from "../src/reads.js";

const SECRET = "hooksecret", RID = "111111111111111111", MERGED = new Date(Date.now() - 60000).toISOString();
const run = (sql, ...b) => env.DB.prepare(sql).bind(...b).run();
const all = async (sql, ...b) => (await env.DB.prepare(sql).bind(...b).all()).results;
let dms;
beforeEach(async () => {
  await wipe(); dms = [];
  vi.spyOn(console, "error").mockImplementation(() => {});
  vi.spyOn(globalThis, "fetch").mockImplementation(async (url, init = {}) => {
    const u = String(url);
    if (u.includes("/compare/")) return Response.json({ status: "ahead" });
    if (u.includes("/releases?")) return Response.json([{ tag_name: "v1.1.3", prerelease: false, draft: false, published_at: new Date().toISOString() }]);
    if (u.endsWith("/users/@me/channels")) return Response.json({ id: "dm" });
    if (u.endsWith("/channels/dm/messages")) { dms.push(JSON.parse(init.body).content); return Response.json({ id: "m" }); }
    throw new Error("unexpected fetch " + u);
  });
});
afterEach(() => { vi.restoreAllMocks(); newIsolate(); });

async function send(pull_request, action, id, DB = env.DB) {
  const body = JSON.stringify({ action, pull_request }), enc = new TextEncoder(), waits = [];
  const k = await crypto.subtle.importKey("raw", enc.encode(SECRET), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const sig = "sha256=" + [...new Uint8Array(await crypto.subtle.sign("HMAC", k, enc.encode(body)))].map(b => b.toString(16).padStart(2, "0")).join("");
  const r = await worker.fetch(new Request("https://zyperos.com/board/hooks/github", { method: "POST", body, headers: { "X-GitHub-Event": "pull_request", "X-GitHub-Delivery": id, "X-Hub-Signature-256": sig } }),
    { ...env, DB, ORIGIN: "https://zyperos.com", GITHUB_WEBHOOK_SECRET: SECRET, GITHUB_TOKEN: "t", DISCORD_TOKEN: "bot" }, { waitUntil: p => waits.push(p.catch(() => {})) }).catch(() => null);
  await Promise.all(waits);
  return r;
}
const pr = (number, body, o = {}) => ({ number, body, draft: false, merged: false, state: "open", merge_commit_sha: null, merged_at: null, user: { id: 7, login: "dev" }, ...o });
const merged = (number, body) => pr(number, body, { merged: true, state: "closed", merge_commit_sha: "abc" + number, merged_at: MERGED });

const state = async () => ({
  items: await all("SELECT id, status, released_in FROM requests ORDER BY id"),
  links: await all("SELECT number, request_id, rel, state, merge_sha, manual FROM prs ORDER BY number, request_id"),
  lines: await all("SELECT request_id, text, step FROM events WHERE text != 'Set by the test' ORDER BY request_id, text"),
  updates: await all("SELECT person_id, request_id, text FROM updates ORDER BY person_id, request_id, text"),
  bones: await all("SELECT person_id, kind, ref, amount, status FROM bones ORDER BY person_id, kind, ref"),
  toys: await all("SELECT person_id, toy FROM toys ORDER BY person_id, toy"),
  shouts: await all("SELECT kind, ref FROM shouts ORDER BY kind, ref"),
  ranks: await all("SELECT id, rank_role FROM people ORDER BY id"),
});
// The items: one of the site, an idea, and one of the firmware, whose release is out
async function scene() {
  const rep = await person("rep"), dev = await person("dev");
  await run("INSERT INTO identities (provider, provider_id, person_id) VALUES ('discord', ?, ?), ('github', '7', ?)", RID, rep, dev);
  const site = await request({ status: "progress", kind: "idea", person_id: rep, title: "An idea" }), fw = await request({ status: "progress", kind: "bug", person_id: rep });
  await run("UPDATE requests SET area = 'site' WHERE id = ?", site);
  await run("INSERT INTO follows (request_id, person_id) VALUES (?, ?), (?, ?)", site, rep, fw, rep);
  return { rep, dev, site, fw };
}
// Each cut, then the same delivery again: the state is that of a request that went through
async function eachCut(before, event, least) {
  const go = async (id, DB) => { const s = await scene(); await before(s); dms = []; await send(...event(s), id, DB); return s; };
  await go("whole");
  const whole = await state(), told = dms.length;
  let cuts = 0;
  for (let at = 1; at < 200; at++) {
    await wipe(); newIsolate();
    const d = ending(at), s = await go("one", d.DB);
    if (!d.over()) break;
    cuts++;
    const r = await send(...event(s), "one");
    expect(r.status, `after ${at} queries`).toBe(200);
    expect(await state(), `after ${at} queries`).toEqual(whole);
    expect(dms.length, `messages after ${at} queries`).toBeLessThanOrEqual(told);
    // And once more, now seen: nothing
    expect(await (await send(...event(s), "one")).json()).toEqual({ ok: true, seen: true });
    expect(await state()).toEqual(whole);
  }
  expect(cuts).toBeGreaterThan(least);
  return whole;
}

describe("a pull request's event that is cut short", () => {
  it("a merge: its link, one line in the history, the move and the bones, each once", async () => {
    const whole = await eachCut(() => {}, s => [merged(5, `Fixes zyperos.com/board/${s.site}\nFixes zyperos.com/board/${s.fw}`), "closed"], 25);
    expect(whole.items.map(i => i.status)).toEqual(["released", "released"]);
    expect(whole.lines.filter(l => l.text === "#5 merged")).toHaveLength(2);
    expect(whole.lines.filter(l => l.text === "Pull request #5 fixes it")).toHaveLength(2);
    expect(whole.links.map(l => l.state)).toEqual(["merged", "merged"]);
    expect(whole.bones.map(b => b.kind).sort()).toEqual(["bug_fixed", "idea_shipped", "pr_merged", "pr_released"]);
    expect(whole.toys.map(t => t.toy).sort()).toEqual(["frisbee", "tag"]);
    expect(whole.updates).toHaveLength(2);
  }, 120000);
  it("closed without a merge: one line, its links gone, and the item it held back moves", async () => {
    const held = s => send(pr(6, `Fixes zyperos.com/board/${s.site}\nPart of zyperos.com/board/${s.fw}`), "opened", "six").then(() => send(merged(5, `Fixes zyperos.com/board/${s.site}`), "closed", "five"));
    const whole = await eachCut(held, s => [pr(6, `Fixes zyperos.com/board/${s.site}`, { state: "closed" }), "closed"], 10);
    expect(whole.items.map(i => i.status)).toEqual(["released", "progress"]);
    expect(whole.links.map(l => l.number)).toEqual([5]);
    expect(whole.lines.filter(l => l.text === "Pull request #6 was closed")).toHaveLength(2);
  }, 120000);
  it("opened, then edited to another item: a line for each new link, the old link gone", async () => {
    await eachCut(() => {}, s => [pr(7, `Part of zyperos.com/board/${s.fw}`), "opened"], 4);
    await wipe();
    const whole = await eachCut(s => send(pr(7, `Part of zyperos.com/board/${s.fw}`), "opened", "first"), s => [pr(7, `Fixes zyperos.com/board/${s.site}`), "edited"], 4);
    expect(whole.links).toMatchObject([{ number: 7, rel: "fixes", state: "open" }]);
    expect(whole.lines.map(l => l.text)).toEqual(["Pull request #7 fixes it", "Pull request #7 is part of it"]);
  }, 120000);
  it("an event from before the merge that is sent again later changes nothing", async () => {
    const s = await scene();
    await send(merged(5, `Fixes zyperos.com/board/${s.site}`), "closed", "a");
    const before = await state();
    await send(pr(5, `Part of zyperos.com/board/${s.fw}`), "opened", "b");
    expect(await state()).toEqual(before);
  });
});
