# AGENTS.md

Guidance for agents working on BolaLabs, an unofficial T3 Code theme (one JSON file with colours and CSS). It was
called T3 Code Labs up to v0.9.0; T3's TRADEMARK.md forbids "T3 Code" in a project's name, so keep it out of names.

## Layout

- `bolalabs.json`: the theme users install. Generated; never edit it by hand.
- `src/base.json`: T3 Clawd (MIT, rohit3a/t3-clawd) with ⌘N changed to Ctrl+N. The layout base.
- `scripts/build.py`: applies the Labs changes to the base and writes `bolalabs.json`. Every change goes here.
- `bolalabs-palette.json`: the sibling theme (colours and type only), also written by `build.py`. Ship both in a release.
- Blabs (the user's T3 Code fork) ships both files verbatim as its built-in themes, with the same ids. Do not add
  fields such as `collection`, and tell the Blabs side before changing `canvas` or `accent` (its first paint copies them).

## Workflow

1. Edit `scripts/build.py`.
2. `python scripts/build.py`.
3. Apply locally: `t3 theme set ./bolalabs.json` (or the T3 MCP tool `t3_theme_set` after copying the file to
   `~/.t3/userdata/themes/bolalabs.json`).
4. Check the result, in both dark and light mode. Agents cannot see the desktop app: use screenshots, or open
   T3 Code's web app (`http://127.0.0.1:3773`) in a browser after `t3 pair --scope orchestration:read --ttl 5m`, and
   inspect the DOM there. The web app applies the same theme.
5. Add a line to `CHANGELOG.md`.

## What a theme can and cannot do

- `css` is capped at 50,000 characters (`build.py` prints the count). No `@import`; `url()` only with `data:` or `#id`. Icons are inline SVG masks.
- CSS restyles the DOM that exists. It cannot add data (repo, cost, session) that T3 does not render; prefer turning
  on T3 settings (Thread details → Usage limits / Context window; Advanced → Composer context) and styling those.
- On the desktop app, context menus are native Electron menus (`desktopBridge.showContextMenu`) and cannot be styled.
  The HTML menu (`[data-context-menu]`) only appears in the web app.
- Prefer T3's stable selectors (`t3_theme_read` lists them: `[data-slot=…]`, `[data-thread-item]`,
  `[data-chat-composer-form]`, `[data-thread-details-card]`, …). Tailwind class names change between releases.

## Selectors this theme relies on

- Header: `a[aria-label="T3 Code home"]`, or `[data-sidebar-brand]` in forks that mark their home link (they keep
  their wordmark and get the same beacon dot; the back/forward buttons are hidden in both).
- Multi-select menu: `[data-context-menu][data-level="0"]` with no item that starts with an `svg` and two
  `[role=separator]`, the second right before the last item (Delete). One separator is not enough: Blabs' status bar menu
  ends in separator + item. Items carry no id, so icons hang off Snooze (`aria-haspopup`), the separators and the last
  item, following T3's order: [Unpin] [Snooze ▸] Settle [Mark unread] | [Regenerate titles] [group items] | Delete.
- Never put `[style*=…]` or `[class*=…]` inside `:has()`: Base UI rewrites inline styles while popups open and each
  rewrite re-tests the page (110 ms per model picker opening). Give `:has()` a subject (`div:has(…)`, not `:has(…)`).
- Usage meters: `section[aria-label="Usage limits"] [aria-label*="% left"]` (label like `Session: 97% left`; newer T3 adds
  `. Under pace · … Resets in …`, so never anchor on the end). Folded into one summary row until opened. An `a` in newer
  T3 (fill behind the row, label, value, hidden details), a `div` with a bar before. "Show used" makes it `% used`.
- Context meter: `section[aria-label="Context window"] [aria-label$="% used"]`.
- Details card sections: `[data-thread-details-card] section[aria-label]`, whose first child holds a hidden `h3`
  title the theme shows; Add project script is `button[aria-label="Add project script"]`.
- Sidebar project folders ("boring" sidebar): `li[data-testid=sidebar-project-folder]>button[data-sidebar-row]`, with
  `[aria-expanded]`, the icon as first child, the count as `span.tabular-nums` inside the last `span` (only while folded;
  T3 hides it on hover) and the status dot as the span holding `.sr-only` (`.bg-warning`, `.bg-error`, `.bg-success`,
  `.bg-info`). The New button sits outside the button, absolute over that last span; on hover the theme pads the
  span so the "+" never covers the name. Never tint the folder's threads with a sibling rule: it restyles the list on
  every hover.
- Usage → Limits dialog: `[role=dialog][aria-label=Usage]`. Each limit is a `section>div` card; each account bar is a
  `button` labelled `<account>: N% left, resets in …` (a `div[role=img]` for a single account in newer builds) whose first hidden child holds the fill (keeps the account's
  colour) and the hatched rest of the window. Pace icons are `[role=img]` labelled `Ahead of pace…`, `Under pace…`,
  `On pace…`. The big number is coloured only when the card has a single account bar.
- Sidebar header: the row holding `[aria-label="New thread"]` (search box, then `div.shrink-0` with the project filter,
  Add project and New thread). New thread's `::before`/`::after` and its inner touch-target `span[aria-hidden]` carry the
  label and the two shortcut chips. The breadcrumb crumb is `nav[aria-label="Thread breadcrumb"]
  button[aria-label^="New thread in "]`; project folders carry their own `button[aria-label^="New thread in "]` (the
  one-click New pill), so always scope that selector.
- Project filter: the trigger is `[aria-label^="Filter threads by project:"]` while a filter is on, or `[aria-label^="Projects: "]`
  in T3 builds since pingdotgg/t3code#33057 (which also drops Add project from the header). The chip prints the name from
  that label. Its picker's "All projects" row is the only `[data-slot=combobox-item]` with no `button` and a `span` as first
  child (Add project starts with an `svg`). Base UI opens the picker on press and commits the highlighted row on release.
  Keep the row exactly under the chip's Clear pill (both at top 5px, right 5px; chip 36px high). The row is
  `position:fixed` inside the popup (`contain:layout`): newer T3 virtualises the list into absolute boxes with
  `contain:content`, which moved and clipped it. `npm run check` measures that the two pills overlap.
- Blabs adds a real clear button after the filter trigger, `[data-project-scope-clear]` (label "All projects"), only
  while a filter is on. The theme lays it on the chip as the Clear pill and hides the stand-in.
- T3's touch-target `span[aria-hidden]` inside buttons has `z-index:-10`; lift it when the theme shows it (Clear pill,
  New chat hints), or light mode's opaque backgrounds hide it.
- New thread screen: the project switcher is `[data-draft-project-trigger]`, inside the `h1` once a project is chosen
  and in the `p` under it (`h1+p>`) while the draft has none; "or start without a project" is
  `div:has(>div>h1 [data-draft-project-trigger])>p>button`.
- Composer strip: `[data-slot=composer-context-strip]` with `[data-composer-context-control]`, the branch
  `[data-slot=combobox-trigger]` (`aria-label="Branch: …"`) and `button[aria-label^="Permissions:"]`.
- Composer footer: `[data-chat-composer-footer]>div:first-child` (attach button) carries the key hints, shown while
  `[data-chat-composer-surface]` has focus. The text changes with the state: a new thread (`body:has([data-draft-project-trigger])`), a running agent (the footer holds a button labelled `Stop generation` or `Stopping`, or `Steer message` / `Queue message` once there is text), and a queued message (`[aria-label^="Queued message"]`).
- Sidebar thread rows: `[data-thread-item]>[data-sidebar-row]` (`sidebar-row-card` flat, `sidebar-row-folder` inside project folders), labelled `<title>, <status>, <project>` (no project: the label
  ends with the status). Statuses: Working, Setting up, Goal, Waiting, Approval, Input, Needs you, Request, Limited, Failed, Woke, Done,
  Connecting, Reconnecting, Offline, Pending. The rails, the beacon and the count read them from the label. T3's own
  label is recoloured by overriding `--info-foreground`, `--warning-foreground`, `--error-foreground`,
  `--guest-foreground` and `--color-indigo-300/600` on the row.
- State colours have one meaning each: lime working, amber needs you, red failed, green finished and unread, grey idle or
  offline. Do not use lime for a dot or rail that is not a working agent.
- The count is CSS counters set on `[data-thread-item]` (its `content-visibility` isolates counters set deeper) and
  printed by `[data-sidebar=footer]::before`. Closed folders render no rows; T3 marks them with a dot (`.bg-warning`,
  `.bg-error`, `.bg-info`, `.bg-success`) inside the folder button. A closed
  Working shelf renders none either: `[data-testid=sidebar-working-shelf-toggle][aria-expanded=false]` (only exists while
  agents work; threads that need the user stay in the main list).
- Closed sidebar: `[data-sidebar=trigger][aria-pressed=false]`. Timeline: `[data-v2-item-type=approval_request]` and
  `[data-v2-item-type=error]`.
- Model picker: `[data-model-picker-content]` (providers `[data-model-picker-provider]`, models
  `[data-slot=combobox-item]`), effort `[data-model-picker-effort] [role=radio]` with `data-effort-level` (Low, Medium,
  High, Extra High, Max, Ultra); the hint footer is `::after` on its parent. The composer trigger
  `[data-chat-provider-model-picker]` is labelled `<model>, <level> · <mode>`; its level text is `[data-composer-control-label]`.
- Command palette: `[data-command-palette]`, rows `[data-slot=command-item]` (`[data-highlighted]`), footer
  `[data-slot=command-footer]`. The project picker that New thread opens (`chat.new`) is the palette with a
  `[aria-label=Back]` button; Ctrl K's palette has none. A theme cannot change what the click does.
- Key hints quote T3's default bindings (`~/.t3/userdata/keybindings.json`): check them there before changing a hint.

`build.py` drops the `!important` flags that `scripts/important-keep.json` does not list. After adding or renaming rules,
run `npm run audit` in `media/src` against the demo (about 10 minutes): a rule it has not seen keeps all its flags.
`npm run perf` times the browser's style work against stock T3; run it after adding `:has()`. A selector whose last part
is bare (`*`, `:has()`, `:not()`) is tested against every element: give it an element or attribute, and never put `& *`
under a parent the browser cannot rule out quickly (`:has()`, `+`, `~`). Chrome's selector stats (trace category
`disabled-by-default-blink.debug`) name the costly ones.

After a T3 Code update, run `npm run check` in `media/src` against the demo: it lists any selector above that no longer matches.
The Usage → Limits bars show as `skip` until T3 is allowed to read agent usage. Do not allow it on the demo: it reads
the real accounts on this machine. `capture.mjs` then needs `T3_KEEP_USAGE_STILLS=1` to reuse earlier Usage stills.
If an update breaks one of these, find the new attribute in the web app's DOM before reaching for class names.

## Media (README images, GIFs and the launch film)

Everything in `media/` is generated by `media/src` (Node + `playwright-core` + ffmpeg); see `media/src/README.md`.

- Capture only from a **demo** T3 Code instance (`t3 serve --base-dir <demo home> --port 3791`) with fake projects in a
  neutral path. Never point `capture.mjs` at the real instance on 3773: it has client projects.
- `capture.mjs` masks the machine name and refuses to save a frame if the hostname, the OS user name or anything in
  `T3_DEMO_FORBIDDEN` is on screen. Still look at every asset before committing.
- The "before" look is the same page with the theme's adopted stylesheet and the colour tokens T3 writes on `<html>`
  (`style`, `data-theme-id`) removed, so it is stock T3 Code and before/after are pixel-aligned.
- Order: `npm run capture` → `npm run audio` → `npm run film` → `node gifs.mjs` → `node social.mjs`. Timing lives in `timeline.mjs`,
  shared by the picture and the music.
- Keep the film under ~10 MB and each GIF under ~4 MB.

## Commits and pull requests

- Conventional commits (`feat:`, `fix:`, `docs:`, `chore:`), small and focused.
- No tool attribution in pull requests: a PR title or description never says "Generated with Claude Code" (or any
  other tool).
- Keep rohit3a's copyright line in `LICENSE` and the credit in both READMEs.
- Screenshots in `media/` must use demo data: no real project names, clients, costs or paths.

## Ask a human before

- Pushing, tagging or publishing a release.
- Changing the theme's id (`bolalabs`) or name, which breaks users' saved choice.
