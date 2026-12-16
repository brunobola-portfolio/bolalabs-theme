// Captures stills and frame sequences of T3 Code from a DEMO instance, with and without the theme.
//
// Never point this at your real T3 Code: it must only ever see demo projects and threads.
// See media/src/README.md for how the demo instance is set up.
//
//   T3_DEMO_HOME=D:\t3-demo\.home T3_DEMO_URL=http://127.0.0.1:3791 node capture.mjs
import { chromium } from "playwright-core";
import { execFileSync } from "node:child_process";
import { mkdirSync, rmSync, existsSync, readdirSync, writeFileSync, readFileSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import os from "node:os";

const HERE = dirname(fileURLToPath(import.meta.url));
const OUT = join(HERE, "out");
// Coverage and audit runs go on without the demo meter values, so their frames must never reach the README or the film:
// they get their own folder, which nothing else reads.
const LENIENT = !!(process.env.T3_CSS_COVERAGE || process.env.T3_IMPORTANT_AUDIT);
const FRAMES = LENIENT ? join(OUT, "audit-frames") : OUT;
const URL = process.env.T3_DEMO_URL ?? "http://127.0.0.1:3791";
const HOME = process.env.T3_DEMO_HOME ?? "D:\\t3-demo\\.home";
const W = 1440, H = 810, DSF = 4 / 3; // 1920x1080 output

// Text that must never reach a frame. Extend it with anything private on your machine.
const MACHINE = os.hostname();
const FORBIDDEN = [MACHINE, os.userInfo().username, ...(process.env.T3_DEMO_FORBIDDEN ?? "").split(",")]
  .map((s) => s.trim()).filter((s) => s.length > 2);
const DEMO_MACHINE = "labs-demo";

function chromePath() {
  if (process.env.CHROME_PATH) return process.env.CHROME_PATH;
  const root = join(os.homedir(), "AppData", "Local", "ms-playwright");
  const dirs = existsSync(root) ? readdirSync(root).filter((d) => /^chromium-\d+$/.test(d)).sort() : [];
  for (const d of dirs.reverse()) {
    for (const sub of ["chrome-win64", "chrome-win"]) {
      const p = join(root, d, sub, "chrome.exe");
      if (existsSync(p)) return p;
    }
  }
  return undefined; // let playwright-core find a channel
}

function pairUrl() {
  const cli = process.platform === "win32" ? "t3.cmd" : "t3";
  const out = execFileSync(cli, ["pair", "--base-dir", HOME, "--ttl", "30m", "--label", "media-capture"], {
    encoding: "utf8", shell: process.platform === "win32", env: { ...process.env, T3CODE_HOME: HOME },
  });
  const m = out.match(/Pairing URL:\s*(\S+)/);
  if (!m) throw new Error("could not pair:\n" + out.replace(/https?:\/\/\S+/g, "<redacted>"));
  return m[1];
}

// Runs in the page: hides the machine name, and exposes helpers the capture drives.
const pageInit = (args) => {
  const { forbidden, demoMachine } = args;
  const fix = (node) => {
    const walker = document.createTreeWalker(node, NodeFilter.SHOW_TEXT);
    let n;
    while ((n = walker.nextNode())) {
      const v = clean(n.nodeValue);
      if (v !== n.nodeValue) n.nodeValue = v;
    }
    const els = node.nodeType === 1 ? [node, ...node.querySelectorAll("[title],[aria-label]")] : [];
    for (const e of els) fixAttrs(e);
  };
  const res = forbidden.map((f) => new RegExp(f.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"), "gi"));
  const clean = (s) => res.reduce((acc, re) => acc.replace(re, demoMachine), s);
  const fixAttrs = (e) => {
    for (const a of ["title", "aria-label"]) {
      const v = e.getAttribute?.(a);
      if (v && clean(v) !== v) e.setAttribute(a, clean(v));
    }
  };
  const start = () => {
    fix(document.body);
    new MutationObserver((ms) => ms.forEach((m) => {
      if (m.type === "characterData") fix(m.target.parentNode ?? document.body);
      if (m.type === "attributes") fixAttrs(m.target);
      m.addedNodes.forEach((a) => (a.nodeType === 3 ? fix(a.parentNode) : a.nodeType === 1 && fix(a)));
    })).observe(document.body, { subtree: true, childList: true, characterData: true, attributes: true,
      attributeFilter: ["title", "aria-label"] });
  };
  if (document.body) start(); else addEventListener("DOMContentLoaded", start);

  window.__labs = {
    sheets: null,
    off() { // the stock look: drop the theme's stylesheet and the colour tokens T3 writes on <html>
      if (!this.sheets) this.sheets = [...document.adoptedStyleSheets];
      document.adoptedStyleSheets = [];
      const h = document.documentElement;
      if (h.hasAttribute("style")) this.tokens = { style: h.getAttribute("style"), id: h.getAttribute("data-theme-id") };
      h.removeAttribute("style"); h.removeAttribute("data-theme-id");
    },
    on() {
      if (this.sheets) document.adoptedStyleSheets = this.sheets;
      const h = document.documentElement;
      // T3 writes fresh tokens itself when the colour scheme changes; restore ours only if it has not
      if (this.tokens && !h.hasAttribute("style")) h.setAttribute("style", this.tokens.style);
      if (this.tokens?.id && !h.hasAttribute("data-theme-id")) h.setAttribute("data-theme-id", this.tokens.id);
    },
    leak() {
      const text = document.body.innerText + " " + document.title + " " +
        [...document.querySelectorAll("[title],[aria-label]")].map((e) => (e.title || "") + " " + (e.getAttribute("aria-label") || "")).join(" ");
      return forbidden.filter((f) => text.toLowerCase().includes(f.toLowerCase()));
    },
    // Sets a meter row: label like "Session", value 0-100, kind "left" | "used".
    meter(sectionLabel, name, pct, kind) {
      // older T3 names the per-model limit "Weekly · Fable", newer just "Fable"
      const rows = [...document.querySelectorAll(`section[aria-label="${sectionLabel}"] [aria-label]`)]
        .filter((r) => [name + ":", "Weekly · " + name + ":"].some((p) => r.getAttribute("aria-label").startsWith(p)));
      // fail closed: a meter the demo values cannot reach would show the machine's live usage
      if (!rows.length && args.lenient) return; // coverage runs keep going; their frames are not for publishing
      if (!rows.length) throw new Error(`meter "${name}" not found in ${sectionLabel}`);
      for (const r of rows) {
        // keep the rest of the label (pace, reset time): newer T3 adds it after the value
        r.setAttribute("aria-label", r.getAttribute("aria-label").replace(/^([^:]+): \d+% (left|used)/, `$1: ${pct}% ${kind}`));
        r.dataset.demo = String(pct);
        // a div with label, bar, value; or (newer) a link with the fill behind it, label, value
        const bar = r.querySelector(":scope > span[aria-hidden] > span:first-child, :scope > span:nth-child(2) > span");
        if (bar) bar.style.width = r.matches("a") ? `${pct}%` : `max(${pct}%, 6px)`;
        const val = r.querySelector(":scope > span.tabular-nums") ?? (r.matches("a") ? r.querySelector(":scope > span:nth-child(3)") : null);
        if (!val) throw new Error(`meter "${name}": value not found, the row layout changed`);
        // React writes "81" and "%" as separate text nodes: drop them all, keep any icon
        for (const n of [...val.childNodes]) if (n.nodeType === 3) n.remove();
        val.append(kind === "left" ? `${pct}%` : `${Math.round(pct * 2)}k / 200k`);
      }
      // the collapsed summary shows the tightest limit
      const sum = document.querySelector(`section[aria-label="${sectionLabel}"] [data-slot=collapsible-trigger]`);
      const left = [...document.querySelectorAll(`section[aria-label="${sectionLabel}"] [data-demo]`)].map((e) => +e.dataset.demo);
      const leaf = sum && [...sum.querySelectorAll("span")].find((e) => !e.children.length && /^\d+%$/.test(e.textContent.trim()));
      if (leaf && left.length) leaf.textContent = `${Math.min(...left)}%`;
    },
    // Gives every usage value on screen a demo number, unless a step set its own: the demo reads this machine's usage.
    demoUsage() {
      const sec = 'section[aria-label="Usage limits"]';
      for (const r of document.querySelectorAll(`${sec} [aria-label*="% left"]:not([data-demo])`)) {
        const name = r.getAttribute("aria-label").split(":")[0].replace(/^Weekly · /, "");
        this.meter("Usage limits", name, { Session: 72, Weekly: 41, Fable: 88 }[name] ?? 60, "left");
      }
      for (const sum of document.querySelectorAll(`${sec} [data-slot=collapsible-trigger]`)) {
        const leaf = [...sum.querySelectorAll("span")].find((e) => !e.children.length && /^\d+%$/.test(e.textContent.trim()));
        if (!leaf) continue;
        const left = [...document.querySelectorAll(`${sec} [data-demo]`)].map((e) => +e.dataset.demo);
        leaf.textContent = `${left.length ? Math.min(...left) : 41}%`;
        leaf.dataset.demo = "1";
      }
    },
    // Usage values still showing the machine's own numbers (none may reach a published frame).
    liveUsage() {
      const sec = 'section[aria-label="Usage limits"]';
      const rows = document.querySelectorAll(`${sec} [aria-label*="% left"]:not([data-demo]),${sec} [aria-label*="% used"]:not([data-demo])`).length;
      const sums = [...document.querySelectorAll(`${sec} [data-slot=collapsible-trigger] span`)]
        .filter((e) => !e.children.length && /^\d+%$/.test(e.textContent.trim()) && !e.dataset.demo).length;
      return rows + sums;
    },
    // Shows the i-th visible sidebar row in a run state, as T3 would: the status in its label ("<title>, <status>,
    // <project>") and the coloured pill in its status slot. The demo has no live agents to put rows in these states.
    state(i, status) {
      const P = {
        Working: ["text-info-foreground", '<path d="M21 12a9 9 0 1 1-6.219-8.56"/>'],
        Approval: ["text-warning-foreground", '<circle cx="12" cy="12" r="10"/><path d="M12 8v4M12 16h.01"/>'],
        Input: ["text-indigo-600 dark:text-indigo-300", '<circle cx="12" cy="12" r="10"/><path d="M9.1 9a3 3 0 0 1 5.8 1c0 2-3 3-3 3M12 17h.01"/>'],
        Failed: ["text-error-foreground", '<circle cx="12" cy="12" r="10"/><path d="m15 9-6 6M9 9l6 6"/>'],
        Done: ["text-success-foreground", '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>'],
      };
      const row = [...document.querySelectorAll("[data-thread-item]>[data-sidebar-row]")].filter((r) => r.offsetParent)[i];
      if (!row || !P[status]) return;
      const parts = row.getAttribute("aria-label").split(", ");
      row.setAttribute("aria-label", `${parts[0]}, ${status}, ${parts.at(-1)}`);
      const slot = row.querySelector("[class*=sidebar-status-slot]>span:first-child") ?? row.querySelector(":scope>div>span:nth-child(2)>span:first-child");
      if (slot) slot.innerHTML = `<span class="inline-flex items-center gap-1 font-medium ${P[status][0]}"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="shrink-0 size-4" aria-hidden="true">${P[status][1]}</svg>${status}</span>`;
    },
    // Sets the i-th limit card of the Usage dialog (single account) to `pct` % left.
    limit(i, pct) {
      const rows = [...document.querySelectorAll('[role=dialog][aria-label=Usage] section>div')]
        .filter((r) => r.querySelector(':is(button,[role=img])[aria-label*="% left, "]'));
      const row = rows[i];
      if (!row) throw new Error(`Usage limit card ${i} not found: the demo values would not apply`);
      const big = row.querySelector(":scope>div:first-child>span:nth-child(2)>span:first-child");
      if (big) big.textContent = `${pct}%`;
      const bar = row.querySelector(':is(button,[role=img])[aria-label*="% left, "]');
      bar.setAttribute("aria-label", bar.getAttribute("aria-label").replace(/: \d+% left/, `: ${pct}% left`));
      const [fill, rest] = bar.querySelectorAll("div[aria-hidden]>div>div");
      if (fill) fill.style.width = `${pct}%`;
      if (rest) rest.style.width = `${100 - pct}%`;
    },
  };
};

async function main() {
  // stills are overwritten one by one; a previous run's Usage stills survive when that step is skipped
  rmSync(join(FRAMES, "seq"), { recursive: true, force: true });
  for (const d of ["stills", "seq/meters", "seq/composer", "seq/menu"]) mkdirSync(join(FRAMES, d), { recursive: true });

  const browser = await chromium.launch({ executablePath: chromePath() });
  const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: DSF, colorScheme: "dark" });
  await ctx.addInitScript(pageInit, { forbidden: FORBIDDEN, demoMachine: DEMO_MACHINE, lenient: LENIENT });
  const page = await ctx.newPage();
  const coverage = process.env.T3_CSS_COVERAGE ? await trackThemeCss(page) : null;
  const audit = process.env.T3_IMPORTANT_AUDIT ? await auditImportant(page) : null;

  await page.goto(pairUrl());
  await page.waitForTimeout(3000);
  // Client settings live in localStorage: show usage + context in thread details, keep the composer strip.
  await page.evaluate(() => {
    const k = "t3code:client-settings:v1";
    const s = JSON.parse(localStorage.getItem(k) || "{}");
    Object.assign(s, {
      persistComposerContextStrip: true, panelAnimationDurationMs: 0,
      threadDetailsItems: { ...(s.threadDetailsItems || {}), usage: true, context: true, openIn: false, scripts: false,
        servers: false, automations: false, lineage: false, sideChats: false },
    });
    localStorage.setItem(k, JSON.stringify(s));
    localStorage.setItem("t3code:theme-appearance-mode", "system");
  });
  await page.goto(URL + "/");
  await page.waitForTimeout(2500);

  let shotN = 0;
  const shot = async (path) => {
    const leaks = await page.evaluate(() => window.__labs.leak());
    if (leaks.length) throw new Error(`private text on screen (${leaks.join(", ")}), refusing to capture ${path}`);
    if (!LENIENT && await page.evaluate(() => { window.__labs.demoUsage(); return window.__labs.liveUsage(); })) throw new Error(`live usage values on screen, refusing to capture ${path}`);
    await page.screenshot({ path: join(FRAMES, path) });
    shotN++;
  };
  const scheme = async (s) => { await page.emulateMedia({ colorScheme: s }); await page.waitForTimeout(500); };
  const themed = async (on) => { await page.evaluate((v) => (v ? window.__labs.on() : window.__labs.off()), on); await page.waitForTimeout(250); };
  const mouseAway = () => page.mouse.move(W - 5, H - 5);
  // newer T3 folds the usage limits into one summary row: open it, so every limit gets a demo value
  const expandUsage = async () => {
    const t = page.locator('section[aria-label="Usage limits"] [data-slot=collapsible-trigger][aria-expanded=false]');
    if (await t.count()) { await t.first().click(); await page.waitForTimeout(700); }
  };

  // ---- thread view: before / after, light / dark
  await page.getByText("Add rate limiting to the public API").first().click();
  await page.waitForTimeout(3000);
  await page.evaluate(() => window.__labs.on());
  await expandUsage();
  await page.evaluate(() => { // calm, readable demo values
    window.__labs.meter("Usage limits", "Session", 72, "left");
    window.__labs.meter("Usage limits", "Weekly", 41, "left");
    window.__labs.meter("Usage limits", "Fable", 88, "left");
    window.__labs.meter("Context window", "Context", 34, "used");
  });
  await mouseAway();
  for (const s of ["dark", "light"]) {
    await scheme(s);
    await themed(true); await shot(`stills/thread-after-${s}.png`);
    await themed(false); await shot(`stills/thread-before-${s}.png`);
  }
  await themed(true);

  // ---- meters sequence (dark): green -> amber -> red
  await scheme("dark");
  const N = 150;
  const ease = (t) => t * t * (3 - 2 * t);
  for (let i = 0; i < N; i++) {
    const t = ease(i / (N - 1));
    const session = Math.round(96 - t * 90); // 96% left -> 6% left
    const weekly = Math.round(70 - t * 52);  // 70 -> 18
    const ctxUsed = Math.round(14 + t * 82); // 14% used -> 96% used
    await page.evaluate(([a, b, c]) => {
      window.__labs.meter("Usage limits", "Session", a, "left");
      window.__labs.meter("Usage limits", "Weekly", b, "left");
      window.__labs.meter("Usage limits", "Fable", Math.max(40, b + 22), "left");
      window.__labs.meter("Context window", "Context", c, "used");
    }, [session, weekly, ctxUsed]);
    await shot(`seq/meters/${String(i).padStart(4, "0")}.png`);
  }
  // the stock meters at the end state, for the comparison
  await themed(false); await shot("stills/meters-before-dark.png"); await themed(true);

  // ---- composer (dark): focus glow + chips while typing, on a new chat
  await page.keyboard.press("Escape");
  await page.goto(URL + "/");
  await page.waitForTimeout(2000);
  await page.getByText("New chat").first().click().catch(() => {});
  await page.waitForTimeout(1500);
  await mouseAway();
  await shot("stills/draft-after-dark.png");
  await themed(false); await shot("stills/draft-before-dark.png"); await themed(true);
  const editor = page.locator("[contenteditable=true]").first();
  await page.evaluate(() => document.querySelectorAll("[contenteditable]").forEach((e) => e.setAttribute("spellcheck", "false")));
  await editor.click();
  await mouseAway();
  const msg = "Add a /health endpoint with uptime and version";
  let f = 0;
  for (let k = 0; k < 8; k++) await shot(`seq/composer/${String(f++).padStart(4, "0")}.png`);
  for (const ch of msg) {
    await page.keyboard.type(ch);
    await shot(`seq/composer/${String(f++).padStart(4, "0")}.png`);
  }
  await page.locator("[data-slot=composer-context-strip] [data-slot=combobox-trigger]").first().hover().catch(() => {});
  for (let k = 0; k < 12; k++) await shot(`seq/composer/${String(f++).padStart(4, "0")}.png`);
  await page.keyboard.press("Control+A"); await page.keyboard.press("Delete");
  await page.evaluate(() => document.activeElement?.blur());

  // ---- multi-select menu (dark): Ctrl+click two threads, right-click
  await page.goto(URL + "/");
  await page.waitForTimeout(2000);
  await mouseAway();
  const rows = page.locator("[data-thread-item]");
  await rows.nth(1).click({ modifiers: ["Control"] });
  await rows.nth(2).click({ modifiers: ["Control"] });
  await rows.nth(2).click({ button: "right" });
  await page.waitForTimeout(600);
  const items = page.locator('[data-context-menu][data-level="0"] button[role=menuitem]');
  const count = await items.count();
  await mouseAway(); await page.waitForTimeout(200);
  await shot("stills/menu-after-dark.png");
  await themed(false); await shot("stills/menu-before-dark.png"); await themed(true);
  for (let k = 0; k < count; k++) {
    await items.nth(k).hover();
    await page.waitForTimeout(150);
    await shot(`seq/menu/${String(k).padStart(4, "0")}.png`);
  }
  await page.keyboard.press("Escape");
  await scheme("light");
  await rows.nth(2).click({ button: "right" });
  await page.waitForTimeout(500);
  await items.nth(count - 1).hover();
  await shot("stills/menu-after-light.png");
  await page.keyboard.press("Escape"); await page.keyboard.press("Escape");

  // ---- Usage -> Limits dialog (dark), with demo values covering green, amber and red
  await scheme("dark");
  await page.locator('[aria-label="Usage"]').first().click();
  await page.waitForTimeout(1500);
  await page.locator('[role=dialog][aria-label=Usage] [data-slot=toggle][title^="Limits"]').first().click();
  await page.waitForTimeout(2500);
  // Newer T3 asks once before it reads agent usage. Never allow it from here (it reads the real accounts on this
  // machine): keep the Usage stills from an earlier run instead.
  if (await page.getByText("Show agent usage?").count()) {
    const kept = ["stills/usage-after-dark.png", "stills/usage-before-dark.png"].map((f) => join(OUT, f));
    if (!LENIENT && (process.env.T3_KEEP_USAGE_STILLS !== "1" || !kept.every((f) => existsSync(f))))
      throw new Error("The demo has not allowed agent usage. To reuse the earlier Usage stills (look at them first), set T3_KEEP_USAGE_STILLS=1");
    console.log("Usage: agent usage not allowed on the demo, reusing the earlier Usage stills (T3_KEEP_USAGE_STILLS=1)");
  } else {
    // Account labels can carry an organisation name ("Claude · <org>"). Fail closed unless every bar
    // belongs to a bare provider name, so a demo instance signed in to a work account never gets captured.
    const accounts = await page.evaluate(() => [...document.querySelectorAll('[role=dialog][aria-label=Usage] :is(button,[role=img])[aria-label*="% left, "]')]
      .map((b) => b.getAttribute("aria-label").split(":")[0].trim()));
    const named = accounts.filter((a) => !/^(Claude|Codex|OpenAI|Gemini|Cursor)$/i.test(a));
    if (!accounts.length || named.length) throw new Error(`Usage dialog shows account names (${named.join(", ") || "none found"}); use a demo instance with a single unnamed account`);
    await page.evaluate(() => [28, 11, 82].forEach((pct, i) => window.__labs.limit(i, pct)));
    await mouseAway(); await page.waitForTimeout(300);
    await shot("stills/usage-after-dark.png");
    await themed(false); await shot("stills/usage-before-dark.png"); await themed(true);
  }
  await page.keyboard.press("Escape");

  // ---- model picker over the focused composer (dark): key hints in the footer and in the popup
  await page.goto(URL + "/");
  await page.waitForTimeout(2000);
  await page.getByText("Add rate limiting to the public API").first().click();
  await page.waitForTimeout(2500);
  await expandUsage();
  await page.evaluate(() => { // the same calm demo values as the thread view, not the machine's live usage
    window.__labs.meter("Usage limits", "Session", 72, "left");
    window.__labs.meter("Usage limits", "Weekly", 41, "left");
    window.__labs.meter("Usage limits", "Fable", 88, "left");
    window.__labs.meter("Context window", "Context", 34, "used");
  });
  await page.locator("[data-testid=composer-editor]").click();
  await page.locator("[data-chat-provider-model-picker]").click();
  await page.waitForTimeout(800);
  await page.locator("[data-model-picker-content] [data-slot=combobox-item]").nth(1).hover();
  await page.waitForTimeout(300);
  await shot("stills/picker-after-dark.png");
  await themed(false); await shot("stills/picker-before-dark.png"); await themed(true);
  await page.keyboard.press("Escape");

  // ---- new thread screen with project folders (dark): the one-click "New" pill on a hovered folder, the project
  // switcher chevron and the Ctrl Alt N chip
  await page.evaluate(() => {
    const k = "t3code:client-settings:v1";
    const s = JSON.parse(localStorage.getItem(k) || "{}");
    localStorage.setItem(k, JSON.stringify({ ...s, boringSidebarEnabled: true, sidebarProjectGroupingMode: "repository" }));
  });
  await page.goto(URL + "/");
  await page.waitForTimeout(2500);
  await page.locator("li[data-testid=sidebar-project-folder]").first().hover();
  await page.waitForTimeout(400);
  await shot("stills/newthread-after-dark.png");
  await themed(false); await shot("stills/newthread-before-dark.png"); await themed(true);
  // a folded folder under the pointer: its status spelled out, the count kept beside the "+"
  const fold = page.locator("li[data-testid=sidebar-project-folder]").last().locator(">button");
  await fold.click(); await fold.hover(); await page.waitForTimeout(400);
  await shot("stills/folder-folded-after-dark.png");
  await fold.click(); await mouseAway();
  // the project picker New chat opens, with the tip on how to skip it
  await page.locator('[aria-label="New thread"]').first().click();
  await page.waitForTimeout(900);
  await mouseAway();
  await shot("stills/projpicker-after-dark.png");
  await themed(false); await shot("stills/projpicker-before-dark.png"); await themed(true);
  await page.keyboard.press("Escape");

  // project filter: the chip, the picker over it (its Clear pill sits under the chip's), and the cleared sidebar
  await page.waitForTimeout(400);
  const filter = page.locator('[aria-label^="Filter threads by project"], [aria-label^="Projects"][data-slot=combobox-trigger]').first();
  await filter.click();
  await page.waitForTimeout(500);
  await page.locator("[data-slot=combobox-item]:has(button)").nth(1).click();
  await page.waitForTimeout(600);
  await mouseAway();
  await shot("stills/filter-after-dark.png");
  await themed(false); await shot("stills/filter-before-dark.png"); await themed(true);
  await filter.click({ position: { x: 60, y: 18 } });
  await page.waitForTimeout(700);
  await shot("stills/filter-open-dark.png");
  await page.locator("[data-slot=combobox-item]:not(:has(button)):has([data-slot=combobox-item-content]>span:first-child)").click();
  await page.waitForTimeout(600);
  await mouseAway();
  await shot("stills/filter-cleared-dark.png");

  // ---- thread states (dark): rows in each run state, so the rails and the beacon show. Stock T3 has the
  // same pills, without the rails.
  await page.goto(URL + "/");
  await page.waitForTimeout(2500);
  await mouseAway();
  await page.evaluate(() => ["Working", "Approval", "Done", "Failed", "Input"].forEach((s, i) => window.__labs.state(i, s)));
  await page.waitForTimeout(300);
  await shot("stills/states-after-dark.png");
  await themed(false); await shot("stills/states-before-dark.png"); await themed(true);
  const side = await page.locator("[data-thread-item]>[data-sidebar-row]:visible").first().boundingBox();
  console.log("states crop (1920 px): sidebar right edge", Math.round((side.x + side.width) * DSF));

  // ---- reasoning levels (dark): the model picker on a new thread, one still per level (the gauge fills, amber
  // from Extra High up, and the caption changes), with the composer's signal bars under it. Needs a model with
  // reasoning levels (GPT-5.6-Terra on the demo); restores Medium afterwards.
  await page.goto(URL + "/");
  await page.waitForTimeout(2500);
  const picker = page.locator("[data-chat-provider-model-picker]");
  await picker.click();
  await page.waitForTimeout(700);
  if (!(await page.locator("[data-model-picker-effort] [data-effort-level=High]").count())) {
    await page.locator("[data-model-picker-provider=codex] button").click();
    await page.locator("[data-model-picker-content] [data-slot=combobox-item]", { hasText: "GPT-5.6-Terra" }).click();
    await page.waitForTimeout(600);
    if (!(await page.locator("[data-model-picker-content]").count())) { await picker.click(); await page.waitForTimeout(700); }
  }
  const levels = ["Low", "Medium", "High", "Extra High", "Max"];
  for (const [i, lv] of levels.entries()) {
    await page.locator(`[data-model-picker-effort] [data-effort-level="${lv}"]`).click();
    await page.waitForTimeout(350);
    await mouseAway();
    await shot(`stills/effort-${i}-dark.png`);
  }
  const box = await page.evaluate(() => {
    const r = (s) => document.querySelector(s).getBoundingClientRect();
    const a = r("div:has(>[data-model-picker-content])"), b = r("[data-chat-provider-model-picker]");
    return { x: Math.min(a.x, b.x), y: Math.min(a.y, b.y), r: Math.max(a.right, b.right), b: Math.max(a.bottom, b.bottom) };
  });
  console.log("effort crop (1920 px):", JSON.stringify({ x: Math.round((box.x - 16) * DSF), y: Math.round(Math.max(0, box.y - 16) * DSF),
    w: Math.round((box.r - box.x + 32) * DSF), h: Math.round((box.b - Math.max(0, box.y - 16) + 16) * DSF) }));
  await page.locator('[data-model-picker-effort] [data-effort-level="Medium"]').click();
  await page.keyboard.press("Escape");

  console.log(`captured ${shotN} frames into ${FRAMES}`);
  if (coverage) await coverage.report(join(OUT, "css-coverage.json"));
  if (audit) await audit.report(join(OUT, "important-audit.json"));
  await browser.close();
}

// T3_CSS_COVERAGE=1: records which of the theme's style rules ever matched an element during the run and writes
// out/css-coverage.json; `python css-coverage.py` lists the ones that never did. Nested rules are resolved to full
// selectors; pseudo-elements and interaction states (:hover, :focus…) are dropped, so a rule counts as matched when
// its element exists. A rule that never matched is for a state the capture does not visit, or dead: check first.
async function trackThemeCss(page) {
  const all = new Map(); // full selector -> characters of its rule text
  const hit = new Set();
  const sample = () => page.evaluate(() => {
    const sheet = [...document.adoptedStyleSheets].find((s) =>
      [...s.cssRules].some((r) => r.cssText.includes("data-project-scope-clear")));
    if (!sheet) return null;
    const strip = (sel) => sel
      .replace(/::?(before|after|first-line|placeholder|selection|-webkit-[\w-]+)(\([^)]*\))?/g, "")
      .replace(/:(hover|focus-visible|focus-within|focus|active|checked|disabled|enabled)\b/g, "") || "*";
    const out = [];
    const walk = (rules, parent) => {
      for (const r of rules) {
        if (r instanceof CSSStyleRule) {
          const full = parent ? (r.selectorText.includes("&")
            ? r.selectorText.replaceAll("&", `:is(${parent})`) : `:is(${parent}) ${r.selectorText}`) : r.selectorText;
          let m = false;
          try { m = !!document.querySelector(strip(full)); } catch { m = false; }
          out.push([full, r.cssText.length, m]);
          if (r.cssRules?.length) walk(r.cssRules, full);
        } else if (r.cssRules && !(r instanceof CSSKeyframesRule)) walk(r.cssRules, parent);
      }
    };
    walk(sheet.cssRules, "");
    return out;
  }).catch(() => null);
  const take = async () => {
    const rows = await sample();
    for (const [sel, n, m] of rows ?? []) { all.set(sel, n); if (m) hit.add(sel); }
  };
  for (const name of ["goto", "reload"]) {
    const f = page[name].bind(page);
    page[name] = async (...a) => { await take(); return f(...a); };
  }
  const timer = setInterval(take, 400);
  return {
    async report(file) {
      clearInterval(timer); await take();
      const never = [...all].filter(([s]) => !hit.has(s)).map(([s, n]) => ({ s, n }));
      writeFileSync(file, JSON.stringify({ rules: all.size, matched: hit.size, never }, null, 1));
      console.log(`css coverage: ${hit.size} of ${all.size} rules matched an element -> ${file}`);
    },
  };
}

main().catch((e) => { console.error(e); process.exit(1); });

// T3_IMPORTANT_AUDIT=1 (after `LABS_IMPORTANT=probe|verify python scripts/build.py` and setting that theme on the demo):
// in every state the run visits, compares each element's computed style under the applied (full) theme CSS and under
// out/important-candidate.css, in one task so nothing paints in between. Writes the !important flags that changed a
// value to out/important-audit.json; `python scripts/important.py` folds them into scripts/important-keep.json.
async function auditImportant(page) {
  const candidate = readFileSync(join(OUT, "important-candidate.css"), "utf8");
  const seen = new Set(), keep = new Map();
  let total = 0, diffs = 0;
  const examples = [];
  const sample = () => page.evaluate(async (cand) => {
    // Compare in a scriptless clone of the page, so the app never sees the swapped sheets (its virtual lists and
    // transitions react to them). Hover and focus do not carry over: rules that need them stay unseen and keep flags.
    const live = document.adoptedStyleSheets;
    const theme = live.find((s) => [...s.cssRules].some((r) => r.cssText.includes("data-project-scope-clear")));
    if (!theme || !document.documentElement.hasAttribute("data-theme-id")) return null;
    const text = (s) => [...s.cssRules].map((r) => r.cssText).join("\n");
    const f = document.createElement("iframe");
    f.setAttribute("sandbox", "allow-same-origin");
    f.style.cssText = `position:fixed;left:-30000px;top:0;width:${innerWidth}px;height:${innerHeight}px;border:0`;
    f.srcdoc = "<!doctype html>" + document.documentElement.outerHTML.replace(/<script\b[\s\S]*?<\/script>/gi, "")
      .replace(/<head([^>]*)>/i, `<head$1><base href="${location.href}">`);
    const loaded = new Promise((res) => f.addEventListener("load", res, { once: true }));
    document.documentElement.appendChild(f);
    await loaded;
    try {
      const d = f.contentDocument, W = f.contentWindow;
      const sheet = (t) => { const s = new W.CSSStyleSheet(); s.replaceSync(t); return s; };
      const others = live.filter((s) => s !== theme).map((s) => sheet(text(s)));
      const A = sheet(text(theme)), B = sheet(cand);
      const T = sheet("*,*::before,*::after,*::placeholder{transition:none!important}");
      const PE = /::?(before|after|placeholder)\b/g, OTHER = /::[\w-]+|:(first-line|first-letter|selection)\b/;
      const rules = [];
      const walk = (rs, parent) => {
        for (const r of rs) {
          if (r instanceof W.CSSStyleRule) {
            const own = r.selectorText;
            const full = parent ? (own.includes("&") ? own.replaceAll("&", `:is(${parent})`) : `:is(${parent}) ${own}`) : own;
            const props = new Set();
            const take = (st) => { for (let i = 0; i < st.length; i++) if (st.getPropertyPriority(st.item(i)) === "important") props.add(st.item(i)); };
            take(r.style);
            for (const k of r.cssRules) if (!(k instanceof W.CSSStyleRule) && k.style) take(k.style);
            const pseudos = [...new Set([...full.matchAll(PE)].map((m) => "::" + m[1]))];
            const el = full.replace(PE, "");
            rules.push({ el: OTHER.test(el) ? null : el, pseudos, props: [...props] });
            walk(r.cssRules, el);
          } else if (r.cssRules && !(r instanceof W.CSSKeyframesRule)) walk(r.cssRules, parent);
        }
      };
      walk(A.cssRules, "");
      d.adoptedStyleSheets = [...others, A, T];
      const targets = new Map(); // element -> pseudo -> prop -> [rule index]
      const seenNow = [];
      rules.forEach((r, i) => {
        if (!r.el || !r.props.length) return;
        let els = [];
        try { els = d.querySelectorAll(r.el); } catch { return; }
        if (!els.length) return;
        seenNow.push(i);
        for (const e of els) {
          let m = targets.get(e); if (!m) targets.set(e, (m = new Map()));
          for (const ps of r.pseudos.length ? r.pseudos : [""]) {
            let pm = m.get(ps); if (!pm) m.set(ps, (pm = new Map()));
            for (const p of r.props) { const a = pm.get(p) || []; a.push(i); pm.set(p, a); }
          }
        }
      });
      const read = () => {
        const v = [];
        for (const [e, m] of targets) for (const [ps, pm] of m) {
          const cs = W.getComputedStyle(e, ps || null);
          for (const p of pm.keys()) v.push(cs.getPropertyValue(p));
        }
        return v;
      };
      const va = read();
      d.adoptedStyleSheets = [...others, B, T];
      const vb = read();
      const keepNow = {}, ex = [];
      let k = 0;
      for (const [e, m] of targets) for (const [ps, pm] of m) for (const [p, idx] of pm) {
        if (va[k] !== vb[k]) {
          for (const i of idx) (keepNow[i] ||= []).includes(p) || keepNow[i].push(p);
          if (ex.length < 3) ex.push(`${e.tagName.toLowerCase()}${ps} ${p}: ${va[k]} -> ${vb[k]}`);
        }
        k++;
      }
      return { total: rules.length, seen: seenNow, keep: keepNow, ex };
    } finally { f.remove(); }
  }, candidate).catch((e) => { console.log("audit sample failed:", e.message.split("\n")[0]); return null; });
  let current = null, nav = false;
  const run = async () => {
    const r = await sample();
    if (!r) return;
    total = r.total;
    r.seen.forEach((i) => seen.add(i));
    for (const [i, ps] of Object.entries(r.keep)) {
      const s = keep.get(i) || new Set(); ps.forEach((p) => { if (!s.has(p)) diffs++; s.add(p); }); keep.set(i, s);
    }
    for (const e of r.ex) if (examples.length < 40 && !examples.includes(e)) examples.push(e);
  };
  const take = () => (current ??= run().finally(() => { current = null; }));
  for (const name of ["goto", "reload"]) {
    const f = page[name].bind(page);
    page[name] = async (...a) => {
      await current; await take(); nav = true;
      try { return await f(...a); } catch (e) { // a clone's teardown can abort the next navigation: retry it once
        if (!/ERR_ABORTED/.test(e.message)) throw e;
        await page.waitForTimeout(500); return await f(...a);
      } finally { nav = false; }
    };
  }
  const timer = setInterval(() => nav || take(), 1200);
  return {
    async report(file) {
      clearInterval(timer); await take();
      const out = { total, seen: [...seen].sort((a, b) => a - b), keep: Object.fromEntries([...keep].map(([i, s]) => [i, [...s]])), examples };
      writeFileSync(file, JSON.stringify(out, null, 1));
      console.log(`important audit: ${seen.size} of ${total} rules seen, ${diffs} flags changed a value -> ${file}`);
    },
  };
}
