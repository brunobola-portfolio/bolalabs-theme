# BolaLabs

A calm theme for [T3 Code](https://github.com/pingdotgg/t3code), with quiet surfaces and colour only where it tells you something. Thread state, usage limits and the context window read at a glance, from one file and with no fork.

**Unofficial theme.** Not affiliated with, endorsed by or maintained by T3 Tools, Inc. "T3 Code" is their trademark.

[![Release](https://img.shields.io/github/v/release/brunobola-portfolio/bolalabs-theme?color=7FC528&label=release)](https://github.com/brunobola-portfolio/bolalabs-theme/releases/latest) [![License: MIT](https://img.shields.io/badge/license-MIT-94A3B8)](LICENSE) [![T3 Code theme](https://img.shields.io/badge/T3%20Code-theme-0B1220)](https://github.com/pingdotgg/t3code)

[Português](README.pt.md)

[![BolaLabs: watch the launch film](media/poster.png)](media/bolalabs-film.mp4)

**Try it in 30 seconds:** download [`bolalabs.json`](https://github.com/brunobola-portfolio/bolalabs-theme/releases/latest/download/bolalabs.json), then run `t3 theme set ./bolalabs.json`. Commands for PowerShell, cmd and macOS/Linux are in [Install](#install).

BolaLabs gives T3 Code a navy and slate look, IBM Plex type, and a lime accent used sparingly. Colour is kept for what needs your attention: thread states, usage and context meters, and reasoning levels.

## What changes

**Look and feel**
- Night navy and slate in dark mode, cool slate in light mode, with the BolaLabs lime as the accent. Text on lime is navy, and the green, amber and red of the meters stay apart from the lime.
- Quiet surfaces: soft fills instead of outlines, faint hairlines, and colour only where it means something (state, limits, context, the current choice).
- IBM Plex Sans and Plex Mono, the BolaLabs type, when they are installed; otherwise Segoe UI Variable and Cascadia Code. Section titles are small mono capitals.
- "T3 Code" header followed by a small dot: the sidebar beacon (see Observability).
- The new thread screen has a dotted grid and a soft lime glow behind the question, and the project name in the accent.
- A compact sidebar header: search, Projects and Add project on one row, then **New chat…** with its shortcuts beside the label. A click or **Ctrl N** opens T3's project picker (Enter picks the current one); **⇧ project** (Shift+click or Ctrl+Shift+N) starts a thread in the current project straight away.
- When the sidebar groups threads by project, each project folder shows a **New** pill on hover: one click starts a thread in that project, no picker.
- On the new thread screen the project name gets a chevron (it is a switcher), and "or start without a project" shows its shortcut, **Ctrl Alt N**.
- Command palette, project picker, project switcher and menus share one look: rounded rows and the highlighted row in the accent. The project picker also tells you how to skip it.
- An active project filter becomes a chip with the project's name and a **✕ Clear** pill, so you can see that a filter is on and remove it without hunting for "All projects" in the list. Press Clear and release to remove it; if the picker stays open, click Clear once more.
- The project in the breadcrumb shows a **+** on hover: one click starts a new thread there.
- Two-line thread rows, a "Recents" heading, and tidier Working / Settled shelves.
- A single-column model picker with the active provider highlighted, filled favourite stars, the hovered model in the accent, and a key-hint footer (↑↓ move, ↵ choose, Esc close, Ctrl+Shift+M toggle).
- Rounded, softer context menus with an accent hover. Icons are added to the multi-select menu (Settle, Snooze, Regenerate titles, Mark unread, Delete) when T3 Code renders it in HTML.

**Observability**
- **Thread states at a glance**: one colour per state, on a short bar beside the thread and on T3 Code's own label. Lime: the agent is working. Amber: it needs you. Red: it failed. Green: it finished and you have not looked yet. Grey: offline.
- **A live count at the foot of the sidebar**: "2 waiting for you  1 failed  3 working  1 done", most urgent first. It also says when a closed project folder hides a thread that needs you, or when agents run in T3 Code's closed Working section. A filter or a closed shelf hides threads from the count too.
- **The beacon**: the dot after "T3 Code" takes the most urgent state's colour, and goes grey when nothing is going on. Close the sidebar and it moves to the button that opens it.
- A pending approval in the conversation gets an amber frame, and an error a red edge.
- **Reasoning at a glance**: in the model picker the levels fill like a gauge up to the one you chose, amber from Extra High up (slow and costly turns), with a line that says what the level trades ("Balanced · a good default", "Maximum depth · slow, uses the most tokens"). The composer shows the level as signal bars.
- Usage-limit meters in the thread details card are **green** while you have room, **amber** below 35% left and **red** below 15% left.
- The context-window meter is **green** with room to spare, turns **amber** at 65% used and **red** at 85%, so you know when a thread is getting full.
- The **Usage → Limits** page (Ctrl+U) gets one card per limit: the number turns green, amber or red. With several accounts, the one running low gets a thin amber or red ring (accounts keep their own colours). The pace hint shows amber when you spend faster than the window and green when you have headroom.
- The composer has a quiet edge that turns faintly lime with a soft glow while you type, and key hints that follow what you are doing. In a thread: ↵ sends, Ctrl+Alt+↵ sends and opens a new thread. On a new thread: Ctrl+↵ sends in the background. While the agent works: ↵ steers, Ctrl+↵ queues, Alt+↑ edits the queued message. Its context strip shows as chips: the branch in monospace, and the permission mode in green, or amber when the agent has **Full access**.

## Preview

| Usage & context meters | Reasoning levels | Composer |
| --- | --- | --- |
| ![Meters going green, amber, red](media/meters.gif) | ![Reasoning gauge from Low to Max](media/reasoning.gif) | ![Composer glow and chips](media/composer.gif) |

| Menus (web) | Before → after | Dark ↔ light |
| --- | --- | --- |
| ![Multi-select menu with icons](media/menu.gif) | ![Wipe from stock T3 Code to BolaLabs](media/before-after.gif) | ![Dark and light modes](media/dark-light.gif) |

**Before and after** (stock T3 Code on the left, BolaLabs on the right)

![Before and after](media/before-after.png)

**Usage → Limits** (Ctrl+U), before and after

![Usage limits before and after](media/usage-limits.png)

**Composer and model picker**, before and after

![Model picker and composer before and after](media/composer-picker.png)

**New thread screen**, before and after (project folders with the **New** pill, the project switcher, Ctrl Alt N)

![New thread screen before and after](media/new-thread.png)

**Project filter**, before and after (an active filter shows its name and how to clear it)

![Project filter before and after](media/project-filter.png)

**Thread states**, before and after (rails by state, and the beacon turns amber when a thread needs you)

![Thread states before and after](media/thread-states.png)

[Watch the launch film](media/bolalabs-film.mp4) (66 s, with sound). Every frame of the UI is the real T3 Code web app running on a demo instance, composited from HTML; the music and sound effects are synthesized from scratch in about 200 lines of JavaScript. The [before/after wipe](media/before-after.mp4) is also available as a short clip. All media use demo data, and you can regenerate them with the scripts in [`media/src`](media/src/README.md).

## Install

### In one step, with the T3 CLI

Downloads the latest release and switches T3 Code to it. Run the same command again to update.

**Windows PowerShell** (5.1 or 7, the default in Windows Terminal)

```powershell
iwr https://github.com/brunobola-portfolio/bolalabs-theme/releases/latest/download/bolalabs.json -OutFile "$env:TEMP\bolalabs.json" -UseBasicParsing
if ($?) { t3 theme set "$env:TEMP\bolalabs.json" }
```

**Windows Command Prompt** (cmd)

```bat
curl -fsSLo "%TEMP%\bolalabs.json" https://github.com/brunobola-portfolio/bolalabs-theme/releases/latest/download/bolalabs.json && t3 theme set "%TEMP%\bolalabs.json"
```

**macOS or Linux**

```sh
curl -fsSLo /tmp/bolalabs.json https://github.com/brunobola-portfolio/bolalabs-theme/releases/latest/download/bolalabs.json && t3 theme set /tmp/bolalabs.json
```

- If the download fails, nothing changes: the theme is only set after a good download.
- T3 Code names the theme after the file, so the commands keep it as `bolalabs.json`.
- `t3` not found? Install the T3 Code CLI, or use the steps below.

### By hand, in T3 Code

1. Download [`bolalabs.json`](https://github.com/brunobola-portfolio/bolalabs-theme/releases/latest/download/bolalabs.json) from the [latest release](https://github.com/brunobola-portfolio/bolalabs-theme/releases/latest).
2. Open **Settings → Appearance → Add theme**.
3. Drop the file in (or paste it into **Theme JSON**) and pick **BolaLabs**.

Dark and light modes are both included.

### Just the colours

[`bolalabs-palette.json`](https://github.com/brunobola-portfolio/bolalabs-theme/releases/latest/download/bolalabs-palette.json) is a sibling theme, **BolaLabs Palette**: the BolaLabs navy, slate and lime and the IBM Plex type on stock T3 Code, with no layout changes. Install it the same way, with `bolalabs-palette` in place of `bolalabs` in the commands.

### Recommended settings

The theme styles information T3 Code already has, but some of it is off by default. Turn it on to get the full dashboard:

1. **Settings → Appearance → Thread details**: open the list and turn on **Usage limits** and **Context window**.
2. **Settings → Appearance → Advanced → Composer context**: on. This keeps the branch and worktree visible below the composer after a thread starts.

For cost per model, tokens and cache savings, open T3 Code's built-in usage page with **Ctrl+U**.

## Requirements and notes

- Needs a T3 Code build whose themes accept `css`. Tested on stable `0.1.17` and Nightly `0.1.15-nightly.20261207`; older nightlies import the colours only.
- On the desktop app, right-click menus are native OS menus, which themes cannot style. The menu icons show up when T3 Code runs in the browser. Everything else (sidebar, composer, model picker, meters, Usage page) looks the same on desktop and web.
- Themes are CSS only, so Clear works through T3's own project picker: it opens right under the pointer and choosing happens on release. With a perfectly still mouse, or on touch, it takes a second click. The chip needs T3 Code in English; in other languages the filter keeps its icon.
- The key hints show T3 Code's default shortcuts (Windows and Linux labels). If you remapped them, the hints do not know.
- This theme was called T3 Code Labs up to v0.9.0. If you had it installed, install `bolalabs.json` and pick **BolaLabs** once in **Settings → Appearance**.
- T3 Code styles can change between releases. The theme uses T3's stable selectors where it can; if something looks off after an update, [open an issue](https://github.com/brunobola-portfolio/bolalabs-theme/issues).

## Build from source

`bolalabs.json` is generated. Edit `scripts/build.py` (or `src/base.json`), then run:

```sh
python scripts/build.py
```

## Support

If BolaLabs makes your day a little nicer, you can [buy me a coffee on Ko-fi](https://ko-fi.com/brunobola) or [Buy Me a Coffee](https://buymeacoffee.com/brunobola). Stars and issues help too.

## Credits

Built on [T3 Clawd](https://github.com/rohit3a/t3-clawd) by [@rohit3a](https://github.com/rohit3a) (MIT), whose layout work is the base of this theme.

Unofficial. Not affiliated with T3 Tools Inc. T3 Code is a product of T3 Tools Inc.

## License

[MIT](LICENSE). Made by [BolaLabs](https://github.com/BolaLabs).
