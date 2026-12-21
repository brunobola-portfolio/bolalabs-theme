// Checks that every selector the BolaLabs theme relies on still matches the T3 Code DOM, on a DEMO instance.
// Run it after a T3 Code update, before cutting a patch release. Exit code 1 if anything is missing.
//
//   T3_DEMO_HOME=D:\t3-demo\.home T3_DEMO_URL=http://127.0.0.1:3791 node check.mjs
//
// Never point this at your real T3 Code. It only reads the DOM, but it opens threads and popups.
import { chromium } from "playwright-core";
import { execFileSync } from "node:child_process";
import { existsSync, readdirSync } from "node:fs";
import { join } from "node:path";
import os from "node:os";

const URL = process.env.T3_DEMO_URL ?? "http://127.0.0.1:3791";
const HOME = process.env.T3_DEMO_HOME ?? "D:\\t3-demo\\.home";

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
  const out = execFileSync(cli, ["pair", "--base-dir", HOME, "--ttl", "10m", "--label", "selector-check"], {
    encoding: "utf8", shell: process.platform === "win32", env: { ...process.env, T3CODE_HOME: HOME },
  });
  const m = out.match(/Pairing URL:\s*(\S+)/);
  if (!m) throw new Error("could not pair:\n" + out.replace(/https?:\/\/\S+/g, "<redacted>"));
  return m[1];
}

// [where, label, selector]. Grouped by the screen they live on; see AGENTS.md for what each one styles.
const CHECKS = {
  thread: [
    ["header", 'a[aria-label="T3 Code home"]'],
    ["thread rows (status in label)", "[data-thread-item]>[data-sidebar-row][aria-label]"],
    ["sidebar header", 'div:has(>div.shrink-0>[aria-label="New thread"])'],
    ["sidebar New thread touch target", '[aria-label="New thread"]>span[aria-hidden]'],
    ["breadcrumb crumb", 'nav[aria-label="Thread breadcrumb"] button[aria-label^="New thread in "]'],
    ["usage meters", 'section[aria-label="Usage limits"] [aria-label*="% left"]'],
    ["context meter", 'section[aria-label="Context window"] [aria-label$="% used"]'],
    ["details card sections", "[data-thread-details-card] section[aria-label]"],
    ["sidebar foot (state counts)", "[data-sidebar=footer]"],
    ["sidebar toggle (beacon)", "[data-sidebar=trigger][aria-pressed]"],
    ["composer surface", "[data-chat-composer-surface]"],
    ["composer footer", "[data-chat-composer-footer]>div:first-child"],
    ["composer strip", "[data-slot=composer-context-strip]"],
    ["branch chip", '[data-slot=composer-context-strip] [aria-label^="Branch:"]'],
    ["model picker trigger", "[data-chat-provider-model-picker]"],
    ["composer effort label", "[data-chat-provider-model-picker] [data-composer-control-label]"],
  ],
  folders: [
    ["project folder row", "li[data-testid=sidebar-project-folder]>button[data-sidebar-row]"],
    ["project folder New pill", 'li[data-testid=sidebar-project-folder] button[aria-label^="New thread in "]'],
    ["project switcher", "[data-draft-project-trigger]"],
    ["permissions chip (new thread)", '[data-slot=composer-context-strip] button[aria-label^="Permissions:"]'],
    ["start without a project", "div:has(>div>h1 [data-draft-project-trigger])>p>button"],
  ],
  // the same screen while the draft has no project: the switcher sits under the question
  noProject: [
    ["project switcher (no project)", "h1+p>[data-draft-project-trigger]"],
  ],
  filter: [
    ["project filter chip", 'div:has(>div.shrink-0>[aria-label="New thread"])>div.shrink-0>:is([aria-label^="Filter threads by project:"],[aria-label^="Projects: "])'],
    ["filter chip icon and pill", ':is([aria-label^="Filter threads by project:"],[aria-label^="Projects: "])>span:first-child~span:last-child'],
    ["picker below the chip", "[data-slot=combobox-positioner][data-side=bottom]>span"],
    ["picker All projects row", "[data-slot=combobox-item]:not(:has(button)):has([data-slot=combobox-item-content]>span:first-child)"],
    ["picker search", '[data-slot=combobox-popup] [data-slot=combobox-input]'],
  ],
  picker: [
    ["model picker", "[data-model-picker-content]"],
    ["model picker providers", "[data-model-picker-provider]"],
    ["model picker items", "[data-model-picker-content] [data-slot=combobox-item]"],
    ["effort levels", "[data-model-picker-effort] [role=radiogroup]>[role=radio][data-effort-level]"],
  ],
  projectPicker: [
    ["command palette", "[data-command-palette]"],
    ["palette rows", "[data-command-palette] [data-slot=command-item]"],
    ["palette footer", "[data-command-palette] [data-slot=command-footer]"],
    ["project picker Back", "[data-command-palette] [aria-label=Back]"],
  ],
  usage: [
    ["Usage dialog", "[role=dialog][aria-label=Usage]"],
    ["limit bars", '[role=dialog][aria-label=Usage] :is(button,[role=img])[aria-label*="% left, "]'],
  ],
};

const browser = await chromium.launch({ executablePath: chromePath() });
const page = await (await browser.newContext({ viewport: { width: 1440, height: 810 }, colorScheme: "dark" })).newPage();
const results = [];
const run = async (group) => {
  for (const [label, sel] of CHECKS[group]) {
    const n = await page.locator(sel).count().catch(() => -1);
    results.push({ group, label, sel, n });
  }
};

// States the demo cannot reach (it runs no agents and may not read usage): the same markup T3 renders, put into the page
// for a moment, with what the theme must do to it. Copied from T3's source; update it when T3's markup changes.
async function fixtures() {
  const out = await page.evaluate(async () => {
    const res = [], ok = (label, pass, got) => res.push([label, pass, got]);
    const probe = document.createElement("span"); document.body.append(probe);
    const color = (v) => { probe.style.color = v; return getComputedStyle(probe).color; };
    const box = document.createElement("div"); box.style.cssText = "position:fixed;left:0;top:0;width:280px"; document.body.append(box);
    const css = (sel, pseudo, root = box) => getComputedStyle(root.querySelector(sel), pseudo);
    const link = (pct, word) => `<a href="#" aria-label="Session: ${pct}% ${word}" class="relative flex"><span aria-hidden class="absolute inset-0"><span class="absolute inset-y-0" style="width:${pct}%"></span></span><span class="flex">Session</span><span class="inline-flex">${pct}%</span><span hidden>Resets in 2h</span></a>`;
    const usage = (rows) => { box.innerHTML = `<section aria-label="Usage limits">${rows}</section>`; };
    usage(link(80, "left"));
    ok("usage link: label keeps its height", box.querySelector("a>span:nth-child(2)").getBoundingClientRect().height > 10);
    ok("usage link: says left", css("a>span:nth-child(3)", "::after").content === '"left"');
    ok("usage link: 80% left is ok", css("a>span:nth-child(3)").color === color("var(--ok)"));
    usage(link(9, "left")); ok("usage link: 9% left is red", css("a>span:nth-child(3)").color === color("var(--err)"));
    usage(link(92, "used")); ok("usage link: 92% used is red", css("a>span:nth-child(3)").color === color("var(--err)"));
    // menus: only the multi-select one gets icons and a red last item
    const B = (t, x = "") => `<button role="menuitem" ${x}>${t}</button>`, SEP = '<div role="separator"></div>';
    const menu = (items) => { box.innerHTML = `<div data-context-menu="true" data-level="0"><div>${items}</div></div>`; };
    menu(B("Project") + B("Branch") + SEP + B("Hide status bar"));
    ok("other menus stay as they are", css("button:last-child", "::before").content === "none" && css("button:last-child").color !== color("var(--err)"));
    menu(B("Snooze (2)", 'aria-haspopup="menu"') + B("Settle (2)") + B("Mark unread (2)") + SEP + B("Regenerate titles (2)") + SEP + B("Delete (2)"));
    const icons = [...box.querySelectorAll("button")].map((b) => getComputedStyle(b, "::before").webkitMaskImage);
    ok("multi-select menu: five different icons", new Set(icons).size === 5 && !icons.includes("none"), icons.length);
    ok("multi-select menu: Delete is red", css("button:last-child").color === color("var(--err)"));
    box.remove();
    // rows in each state: the rail, T3's label and the sidebar's foot agree
    const rows = [...document.querySelectorAll("[data-thread-item]>[data-sidebar-row]")].slice(0, 5);
    const before = rows.map((r) => r.getAttribute("aria-label"));
    const states = ["Needs you", "Failed", "Working", "Done", "Offline"], vars = ["--warn", "--err", "--ot", "--ok", "--mu3"];
    rows.forEach((r, i) => r.setAttribute("aria-label", `x, ${states[i]}, y`));
    await new Promise((f) => requestAnimationFrame(() => requestAnimationFrame(f)));
    rows.forEach((r, i) => ok(`rail: ${states[i]}`, color(getComputedStyle(r).getPropertyValue("--st")) === color(`var(${vars[i]})`)));
    const foot = document.querySelector("[data-sidebar=footer]");
    ok("foot names every state", ["waiting for you", "failed", "working", "done"].every((w) => getComputedStyle(foot, "::before").content.includes(w)), getComputedStyle(foot, "::before").content);
    rows.forEach((r, i) => r.setAttribute("aria-label", before[i]));
    // a closed folder with a thread that needs you: no row, only T3's dot
    const li = document.createElement("li"); li.dataset.testid = "sidebar-project-folder";
    li.innerHTML = '<button data-sidebar-row="x"><span class="bg-warning"><span class="sr-only">, needs you</span></span></button>';
    document.body.append(li);
    ok("foot counts closed folders in", getComputedStyle(foot, "::before").content.includes("more in folders"));
    ok("folder dot names its state on hover", getComputedStyle(li.querySelector(".bg-warning")).getPropertyValue("--fl").includes("needs you"));
    li.remove();
    // T3's closed Working shelf: the threads are not in the list, only its toggle
    const shelf = document.createElement("button"); shelf.dataset.testid = "sidebar-working-shelf-toggle"; shelf.ariaExpanded = "false";
    document.body.append(shelf);
    ok("foot and beacon see a closed Working shelf", getComputedStyle(foot, "::before").content.includes("agents working") && getComputedStyle(document.body).getPropertyValue("--bk") !== "");
    shelf.remove();
    probe.remove();
    return res;
  });
  for (const [label, pass, got] of out) results.push({ group: "fixtures", label, sel: "", n: pass ? 1 : 0, got });
}

await page.goto(pairUrl());
await page.waitForTimeout(3000);
await page.evaluate(() => {
  const k = "t3code:client-settings:v1";
  const s = JSON.parse(localStorage.getItem(k) || "{}");
  localStorage.setItem(k, JSON.stringify({ ...s, persistComposerContextStrip: true, boringSidebarEnabled: false,
    threadDetailsItems: { ...(s.threadDetailsItems || {}), usage: true, context: true } }));
});
await page.goto(URL + "/");
await page.waitForTimeout(2500);

// a thread with usage and context in its details card
// threads can all be settled: open that group first
const shelf = page.locator('[data-testid=sidebar-settled-shelf-toggle][aria-expanded=false]');
if (await shelf.count()) { await shelf.first().click(); await page.waitForTimeout(500); }
await page.locator("[data-thread-item], [data-testid=sidebar-row-card]").last().click();
await page.waitForTimeout(2500);
await run("thread");
await fixtures();
// model picker
await page.locator("[data-chat-provider-model-picker]").click().catch(() => {});
await page.waitForTimeout(800);
await run("picker");
await page.keyboard.press("Escape");
// the theme itself: is it loaded, and does every rule parse?
const theme = await page.evaluate(() => document.adoptedStyleSheets.reduce((n, s) => n + s.cssRules.length, 0));
// project folders and the new thread screen
await page.evaluate(() => {
  const k = "t3code:client-settings:v1";
  const s = JSON.parse(localStorage.getItem(k) || "{}");
  localStorage.setItem(k, JSON.stringify({ ...s, boringSidebarEnabled: true, sidebarProjectGroupingMode: "repository" }));
});
await page.goto(URL + "/");
await page.waitForTimeout(2500);
// T3 opens the draft with the last choice: check the no-project state, then choose a project for the rest
const switcher = page.locator("[data-draft-project-trigger]");
if (await switcher.getAttribute("aria-label").catch(() => null) !== "No project") {
  await page.locator("div:has(>div>h1 [data-draft-project-trigger])>p>button").click().catch(() => {});
  await page.waitForTimeout(1000);
}
await run("noProject");
await switcher.click().catch(() => {});
await page.waitForTimeout(800);
await page.locator("[data-slot=combobox-item]:has([data-slot=project-monogram]),[data-slot=command-item]:has([data-slot=project-monogram])").first().click().catch(() => {});
await page.waitForTimeout(1500);
await run("folders");
// the project filter chip, and its picker opened over it
const filter = page.locator('[aria-label^="Filter threads by project"], [aria-label^="Projects"][data-slot=combobox-trigger]').first();
await filter.click();
await page.waitForTimeout(500);
await page.locator("[data-slot=combobox-item]:has(button)").nth(1).click();
await page.waitForTimeout(500);
await filter.click({ position: { x: 60, y: 18 } });
await page.waitForTimeout(600);
await run("filter");
// the picker's Clear row must sit on the chip's Clear pill, or a press on Clear opens the picker and does nothing
const pills = await page.evaluate(([chip, all]) => [chip, all].map((s) => {
  const r = document.querySelector(s)?.getBoundingClientRect();
  return r && [r.left, r.top, r.right, r.bottom];
}), [CHECKS.filter[1][1], CHECKS.filter[3][1]]);
const aligned = pills.every(Boolean) && pills[0].every((v, i) => Math.abs(v - pills[1][i]) <= 2);
results.push({ group: "filter", label: "picker Clear sits on the chip's Clear", sel: CHECKS.filter[3][1], n: aligned ? 1 : 0 });
const clicked = await page.locator(CHECKS.filter[3][1]).click({ timeout: 5000 }).then(() => true, () => false);
await page.waitForTimeout(500);
const cleared = clicked && await page.locator(CHECKS.filter[0][1]).count() === 0;
if (!cleared) { // leave a clean page for the next checks: close the picker and drop the filter
  await page.goto(URL + "/");
  await page.waitForTimeout(2500);
}
results.push({ group: "filter", label: "Clear removes the filter", sel: CHECKS.filter[3][1], n: cleared ? 1 : 0 });
// the project picker New thread opens
await page.locator('[aria-label="New thread"]').first().click();
await page.waitForTimeout(900);
await run("projectPicker");
await page.keyboard.press("Escape");
// Usage -> Limits (from a clean page: a picker or dialog left open makes the sidebar inert)
if (await page.locator('[role=dialog], [data-command-palette]').count()) {
  await page.goto(URL + "/");
  await page.waitForTimeout(2500);
}
await page.locator('[aria-label="Usage"]').first().click();
await page.waitForTimeout(1500);
await page.locator('[role=dialog][aria-label=Usage] [data-slot=toggle][title^="Limits"]').first().click().catch(() => {});
await page.waitForTimeout(2000);
// Newer T3 asks once before it reads agent usage. Never accept it from here (it reads real accounts): skip the bars.
if (await page.getByText("Show agent usage?").count()) {
  await run("usage");
  const bars = results.at(-1);
  if (bars.n < 1) { bars.n = null; bars.note = "skipped: the demo has not allowed agent usage (Usage dialog)"; }
  // the thread's usage meters read the same data, so they are empty for the same reason
  const meters = results.find((r) => r.label === "usage meters");
  if (meters?.n < 1) { meters.n = null; meters.note = "skipped: the demo has not allowed agent usage"; }
} else await run("usage");
await browser.close();

const missing = results.filter((r) => r.n !== null && r.n < 1);
for (const r of results) console.log(r.n === null ? `skip ${r.group.padEnd(13)} ${r.label.padEnd(32)} ${r.note}`
  : `${r.n > 0 ? "ok  " : "MISS"} ${r.group.padEnd(13)} ${r.label.padEnd(32)} ${r.n}`);
console.log(theme ? `theme stylesheet: ${theme} top-level rules` : "theme stylesheet: NOT LOADED (run t3 theme set on the demo)");
console.log(missing.length ? `\n${missing.length} selector(s) no longer match. Find the new attribute in the DOM (see AGENTS.md).` : "\nAll selectors match.");
process.exit(missing.length || !theme ? 1 : 0);
