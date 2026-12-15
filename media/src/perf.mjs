// Measures what the theme's CSS costs the browser: style recalculation and layout time over a fixed workload
// (typing in the composer, hovering sidebar rows, opening pickers, scrolling the thread), on a DEMO instance.
// Compares stock T3 (no theme CSS), the CSS in out/important-full.css (if present) and the built theme.
//
//   T3_DEMO_HOME=D:\t3-demo\.home T3_DEMO_URL=http://127.0.0.1:3791 node perf.mjs [rounds]
import { chromium } from "playwright-core";
import { execFileSync } from "node:child_process";
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import os from "node:os";

const HERE = dirname(fileURLToPath(import.meta.url));
const URL = process.env.T3_DEMO_URL ?? "http://127.0.0.1:3791";
const HOME = process.env.T3_DEMO_HOME ?? "D:\\t3-demo\\.home";
const ROUNDS = Number(process.argv[2] ?? 3);

function chromePath() {
  if (process.env.CHROME_PATH) return process.env.CHROME_PATH;
  const root = join(os.homedir(), "AppData", "Local", "ms-playwright");
  const dirs = existsSync(root) ? readdirSync(root).filter((d) => /^chromium-\d+$/.test(d)).sort().reverse() : [];
  for (const d of dirs) for (const sub of ["chrome-win64", "chrome-win"]) {
    const p = join(root, d, sub, "chrome.exe");
    if (existsSync(p)) return p;
  }
  return undefined;
}
function pairUrl() {
  const cli = process.platform === "win32" ? "t3.cmd" : "t3";
  const out = execFileSync(cli, ["pair", "--base-dir", HOME, "--ttl", "10m", "--label", "perf"], {
    encoding: "utf8", shell: process.platform === "win32", env: { ...process.env, T3CODE_HOME: HOME },
  });
  const m = out.match(/Pairing URL:\s*(\S+)/);
  if (!m) throw new Error("could not pair");
  return m[1];
}

const variants = { stock: "" };
const fullPath = join(HERE, "out", "important-full.css");
if (existsSync(fullPath)) variants.full = readFileSync(fullPath, "utf8");
variants.built = JSON.parse(readFileSync(join(HERE, "..", "..", "bolalabs.json"), "utf8")).css;
for (const extra of process.argv.slice(3)) variants[extra.replace(/^.*[\\/]|\.css$/g, "")] = readFileSync(extra, "utf8");

const browser = await chromium.launch({ executablePath: chromePath() });
const page = await (await browser.newContext({ viewport: { width: 1440, height: 900 }, colorScheme: "dark" })).newPage();
const cdp = await page.context().newCDPSession(page);
await cdp.send("Performance.enable");
await page.goto(pairUrl());
await page.waitForTimeout(3000);
await page.goto(URL + "/");
await page.waitForTimeout(2500);
const shelf = page.locator("[data-testid=sidebar-settled-shelf-toggle][aria-expanded=false]");
if (await shelf.count()) { await shelf.first().click(); await page.waitForTimeout(500); }
await page.locator("[data-thread-item]").last().click();
await page.waitForTimeout(2500);

const setCss = (css) => page.evaluate((css) => {
  const s = document.adoptedStyleSheets.find((x) => x.cssRules.length && [...x.cssRules].some((r) => r.cssText.includes("data-project-scope-clear")))
    ?? window.__perfSheet;
  window.__perfSheet = s;
  s.replaceSync(css);
}, css);
const metrics = async () => Object.fromEntries((await cdp.send("Performance.getMetrics")).metrics.map((m) => [m.name, m.value]));

async function workload() {
  const composer = page.locator("[data-chat-composer-surface] [contenteditable=true], [data-chat-composer-surface] textarea").first();
  await composer.click();
  await page.keyboard.type("Refactor the parser so nested rules keep their order and add tests for it. ".repeat(3));
  await page.keyboard.press("Control+A"); await page.keyboard.press("Backspace");
  const rows = page.locator("[data-thread-item]");
  const n = Math.min(await rows.count(), 8);
  for (let r = 0; r < 2; r++) for (let i = 0; i < n; i++) await rows.nth(i).hover();
  for (let r = 0; r < 2; r++) {
    await page.locator("[data-chat-provider-model-picker]").click(); await page.waitForTimeout(250);
    await page.keyboard.press("Escape"); await page.waitForTimeout(150);
  }
  const timeline = page.locator("[data-chat-composer-form]").first();
  await timeline.hover({ position: { x: 200, y: 5 } }).catch(() => {});
  for (let i = 0; i < 6; i++) { await page.mouse.wheel(0, i % 2 ? 1500 : -1500); await page.waitForTimeout(60); }
  await page.mouse.move(700, 450);
}

// PERF_PICKER=1: median model-picker recalc time for each variant (stock, built, and extra css files on the command line).
if (process.env.PERF_PICKER) {
  const once = async (css) => {
    await setCss(css); await page.waitForTimeout(150);
    const a = await metrics();
    await page.locator("[data-chat-provider-model-picker]").click(); await page.waitForTimeout(250);
    await page.keyboard.press("Escape"); await page.waitForTimeout(150);
    const b = await metrics();
    return (b.RecalcStyleDuration - a.RecalcStyleDuration) * 1000;
  };
  const res = Object.fromEntries(Object.keys(variants).map((k) => [k, []]));
  for (let r = 0; r < 7; r++) for (const [k, css] of Object.entries(variants)) res[k].push(await once(css));
  for (const [k, xs] of Object.entries(res)) { xs.sort((a, b) => a - b); console.log(k.padEnd(14), xs[3].toFixed(1).padStart(7), "ms  (min", xs[0].toFixed(1) + ")"); }
  await setCss(variants.built); await browser.close(); process.exit(0);
}
// PERF_PARTS=1: time each part of the workload, stock against the built theme.
if (process.env.PERF_PARTS) {
  const composer = page.locator("[data-chat-composer-surface] [contenteditable=true], [data-chat-composer-surface] textarea").first();
  const rows = page.locator("[data-thread-item]");
  const parts = {
    typing: async () => { await composer.click(); await page.keyboard.type("x".repeat(80)); await page.keyboard.press("Control+A"); await page.keyboard.press("Backspace"); },
    hoverRows: async () => { const n = Math.min(await rows.count(), 8); for (let i = 0; i < n; i++) await rows.nth(i).hover(); await page.mouse.move(700, 450); },
    modelPicker: async () => { await page.locator("[data-chat-provider-model-picker]").click(); await page.waitForTimeout(250); await page.keyboard.press("Escape"); await page.waitForTimeout(150); },
    scroll: async () => { await page.mouse.move(800, 400); for (let i = 0; i < 6; i++) { await page.mouse.wheel(0, i % 2 ? 1500 : -1500); await page.waitForTimeout(60); } },
    idle2s: async () => { await page.waitForTimeout(2000); },
  };
  for (const [name, fn] of Object.entries(parts)) {
    const out = [];
    for (const v of ["stock", "built"]) {
      await setCss(variants[v]); await page.waitForTimeout(300);
      let st = 0, n = 0;
      for (let r = 0; r < 3; r++) { const a = await metrics(); await fn(); const b = await metrics(); st += (b.RecalcStyleDuration - a.RecalcStyleDuration) * 1000; n += b.RecalcStyleCount - a.RecalcStyleCount; }
      out.push(`${v} ${(st / 3).toFixed(1)} ms / ${(n / 3).toFixed(0)} recalcs`);
    }
    console.log(name.padEnd(12), out.join("   "));
  }
  await setCss(variants.built); await browser.close(); process.exit(0);
}
// PERF_ABLATE=1: drop one top-level rule at a time from the built CSS and time typing, to find the costly rules.
if (process.env.PERF_ABLATE) {
  const css = variants.built, tops = [];
  for (let i = 0, d = 0, q = null, start = 0; i < css.length; i++) {
    const ch = css[i];
    if (q) { if (ch === "\\") i++; else if (ch === q) q = null; continue; }
    if (ch === '"' || ch === "'") q = ch;
    else if (ch === "{") d++;
    else if (ch === "}" && --d === 0) { tops.push([start, i + 1]); start = i + 1; }
  }
  const composer = page.locator("[data-chat-composer-surface] [contenteditable=true], [data-chat-composer-surface] textarea").first();
  const typing = async (text) => { // opens and closes the model picker, the costliest part of the workload
    await setCss(text); await page.waitForTimeout(150);
    const a = await metrics();
    await page.locator("[data-chat-provider-model-picker]").click(); await page.waitForTimeout(250);
    await page.keyboard.press("Escape"); await page.waitForTimeout(150);
    const b = await metrics();
    return (b.RecalcStyleDuration - a.RecalcStyleDuration) * 1000;
  };
  const med = (xs) => xs.sort((x, y) => x - y)[xs.length >> 1];
  const base = med(await Promise.all([0, 0, 0, 0, 0].map(() => 0)).then(async () => { const r = []; for (let i = 0; i < 5; i++) r.push(await typing(css)); return r; }));
  const stock = med(await (async () => { const r = []; for (let i = 0; i < 5; i++) r.push(await typing("")); return r; })());
  console.log(`model picker: stock ${stock.toFixed(1)} ms, theme ${base.toFixed(1)} ms`);
  const rows = [];
  for (const [a, b] of tops) {
    const r = []; for (let i = 0; i < 3; i++) r.push(await typing(css.slice(0, a) + css.slice(b)));
    rows.push([base - med(r), b - a, css.slice(a, Math.min(b, a + 110))]);
  }
  rows.sort((x, y) => y[0] - x[0]);
  for (const [d, n, t] of rows.slice(0, 25)) console.log(`${d.toFixed(1).padStart(7)} ms ${String(n).padStart(5)}  ${t}`);
  await setCss(css); await browser.close(); process.exit(0);
}
const totals = Object.fromEntries(Object.keys(variants).map((k) => [k, { style: 0, layout: 0, styleN: 0, layoutN: 0, task: 0 }]));
await workload(); // warm up
for (let r = 0; r < ROUNDS; r++) {
  for (const [name, css] of Object.entries(variants)) {
    await setCss(css); await page.waitForTimeout(400);
    const a = await metrics();
    await workload();
    const b = await metrics();
    const t = totals[name];
    t.style += (b.RecalcStyleDuration - a.RecalcStyleDuration) * 1000;
    t.layout += (b.LayoutDuration - a.LayoutDuration) * 1000;
    t.styleN += b.RecalcStyleCount - a.RecalcStyleCount;
    t.layoutN += b.LayoutCount - a.LayoutCount;
    t.task += (b.TaskDuration - a.TaskDuration) * 1000;
  }
}
await setCss(variants.built);
console.log("per workload run (mean of " + ROUNDS + "), ms:");
console.log("variant  chars   recalc-style  layout  style-count  layout-count  main-thread");
for (const [name, t] of Object.entries(totals)) {
  const f = (v) => (v / ROUNDS).toFixed(1).padStart(8);
  console.log(`${name.padEnd(8)} ${String(variants[name].length).padStart(6)} ${f(t.style)}     ${f(t.layout)} ${f(t.styleN)}   ${f(t.layoutN)}     ${f(t.task)}`);
}
await browser.close();
