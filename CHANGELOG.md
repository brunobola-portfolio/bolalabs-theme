# Changelog

## [Unreleased]

## [0.12.8] - 2026-12-16

### Changed
- New thread screen: with no project, the switcher under the question is the same pill as a chosen project's,
  dashed while empty. Both states take the sidebar folder's hover (accent wash and ring) and answer without animation.

### Performance
- The CSS is 48,023 characters (0.12.7: 48,067).

## [0.12.7] - 2026-12-16

### Changed
- The project filter list marks the project in use with a soft lime wash, as the model picker does, so the current
  filter is visible while you search.
- The new thread screen's heading rules are merged into one block each (two fewer rules, same look).
- The accent's tints snap to three steps (9% at rest, 14% on hover or chosen, 22% pressed), held once on `:root`.

### Performance
- The CSS is 48,067 characters, 235 fewer than 0.12.6 with the new filter mark included. On the demo workload
  (`npm run perf`, 5 rounds) style recalculation took 303 ms against 318 ms for 0.12.6 (stock T3: 179 ms); one run.

## [0.12.6] - 2026-12-16

### Performance
- Pointing along the sidebar costs less style work: 144 ms now, 163 ms with 0.12.5 and 173 ms with 0.12.0 (one run on
  the demo: 180 hovers over a 246-row list, median of 7; a second run gave 148, 161 and 199 ms). Chrome's selector
  stats showed five selectors the browser tested against every element: a `& *` under the model picker footer, whose
  `:has()` parent it walked for each ancestor, the "Recents" list, the rows after T3 Code's Working header, the
  permissions button's wrapper and the project filter's search row. Each now names its element (`ul`, `li`, `label`,
  `button`), or was dropped where T3 Code no longer needs it.
- The CSS is 48,302 characters (0.12.0: 48,362).

## [0.12.5] - 2026-12-16

### Performance
- The CSS is now smaller than in 0.12.0, new project hover included: 48,352 characters (0.12.0: 48,362; 0.12.4:
  48,751). The project folder rules sit under one selector, and the hover rules drop `!important` flags they never
  needed (the audit cannot see `:hover`, so it kept them all).
- Correction to 0.12.2: a longer run (7 rounds, three builds side by side) puts the folder hover within noise of 0.12.0
  (209 ms for 0.12.0, 200 ms for 0.12.2, 203 ms now, for 180 hovers over 246 rows). The new hover shows more and costs
  the same; the 11% measured then was partly noise.

## [0.12.4] - 2026-12-16

### Performance
- The CSS is 351 characters shorter (49,102 to 48,751): a colour faded to transparent is written as a relative colour,
  `rgb(from var(--o) r g b/24%)` in place of `color-mix(in srgb,var(--o) 24%,#0000)`. Same colours; needs Chromium 119
  or later (T3 Code and Blabs ship a newer one).

## [0.12.3] - 2026-12-16

### Performance
- The CSS is 398 characters shorter (49,500 to 49,102): `transparent` is written as `#0000`, the same colour, and the
  `!important` audit now also visits a folded project folder under the pointer. Nothing you see changes.

## [0.12.2] - 2026-12-16

### Performance
- Project folder hover: about 11% less style work than 0.12.0 while pointing along the folders (one run on the demo,
  180 hovers over a 246-row list, median of 5: 187 ms with 0.12.0, 166 ms now). The row and icon ring switch at once
  instead of fading, and the status label no longer uses `:has()`.

## [0.12.1] - 2026-12-16

### Changed
- Project folders ("boring" sidebar), on hover or keyboard focus: an accent wash, a ring on the project's icon and a
  lime chevron. The status dot spells itself out ("● needs you", "● failed", "● working", "● done"), and a folded
  folder keeps its thread count beside the New button instead of hiding it. The New button is a compact "+" (T3 Code's
  tooltip still names the project) that fills in solid when pointed at, and room is kept for it, so it no longer covers
  long project names.
- The project under the pointer in the project picker and the project filter wears the same accent ring on its icon.

### Fixed
- Project folders: the folded count is a pill again on T3 Code `0.1.17`, which nests it one level deeper.
- Project folders: a folder no longer stays highlighted after a click.

## [0.12.0] - 2026-12-16

### Added
- A live count at the foot of the sidebar: "2 waiting for you  1 failed  3 working  1 done", most urgent first, with a
  dot in the most urgent state's colour. It adds "more in folders" when a closed project folder hides a thread that
  needs you or failed, and "agents working" when T3 Code's Working section is closed. It counts the threads in the list, so a filter or a closed shelf leaves some out.
- With the sidebar closed, the beacon shows on the button that opens it.
- Finished threads you have not opened get a green rail, offline ones a grey rail, and `Needs you` the amber one.
- In the conversation, a pending approval gets an amber frame and an error a red edge.
- A visible keyboard focus ring on buttons, links, menu items and options.
- The closed usage summary says "27% left", not just "27%". With T3 Code's "show used" setting on, the meters keep
  their green, amber and red.

### Changed
- One colour per state: T3 Code's label in the row matches the rail (Working was blue beside a lime rail, Input indigo
  beside an amber one).
- The header drops the "Labs" pill, which read as the theme's old name: "T3 Code" is followed by the beacon dot alone.
- The beacon is grey when nothing is going on, so lime always means an agent is working. It no longer blinks.
- A usage-limited thread keeps its amber rail but no longer counts as waiting for you.
- The Settle button is grey until hovered, so it does not read as a state. A healthy context meter is green, like a
  healthy usage limit. Only a working project folder's dot pulses.
- Contrast: the light focus colour, placeholders, muted labels and small lime icons are darker in light mode (lighter
  in dark mode where needed) to reach 4.5:1 for text and 3:1 for the focus ring.

### Performance
- The browser spends about half as long restyling the page as with 0.11.3. One run on the demo (typing, hovering rows,
  opening the model picker, scrolling): 742 ms with 0.11.3, 361 ms now, 202 ms without a theme. Opening the model
  picker improved most: two `:has()` rules made the browser re-test the whole page each time.
- The CSS is about 4,000 characters shorter without the `!important` flags it did not need. `npm run audit` finds the
  needed ones by comparing computed styles in every screen it captures.

### Fixed
- Multi-select menu (web): icons match their items again on T3 Code `0.1.17`, which groups the items with separators.
  On older builds without separators the menu shows no icons.
- Usage limits in the thread details card: newer T3 Code draws each limit as a link, and the theme squashed its name
  to 5 px high. The name, fill and value are styled for both layouts.
- Usage limits keep their green, amber and red on T3 Code `0.1.17`, whose labels add the pace and reset time after the
  value ("Session: 81% left. Under pace · …"): the theme matched only labels ending in "% left".
- The context meter's auto-compaction tick is visible again; the theme painted it in the fill's colour.

## [0.11.3] - 2026-12-15

### Added
- Project filter: forks that render a real clear button beside the filter (`[data-project-scope-clear]`, as Blabs
  does from this release) get it as the chip's Clear pill. It clears in one click, every time, also from the
  keyboard. The stand-in pill steps aside. Stock T3 Code keeps the stand-in from 0.11.2.

### Changed
- The project picker no longer moves its scrollbar below the search field on T3 Code builds before `0.1.17`, to make
  room for the above under the 50,000-character limit.

## [0.11.2] - 2026-12-15

### Fixed
- Project filter: Clear clears the filter again. On T3 Code `0.1.17` the picker's list is virtual, and its
  "All projects" row slid 80 px below the chip's Clear pill and was clipped out of sight, so pressing Clear only
  opened the picker and nothing in it cleared the filter. The row sits on the pill again. A press that moves even
  slightly before release clears the filter in one go. A click with no movement at all (common on a trackpad)
  opens the picker with Clear under the pointer, and a second click clears. One click every time needs a real
  Clear button in the app; a theme cannot add one.
- Light mode: the chip's Clear pill and New chat's `⇧ project` hint show again. T3 now draws these at z-index -10,
  under the opaque light-mode backgrounds.
- `npm run check` now fails if the picker's Clear row does not sit on the chip's Clear pill, not only if it exists,
  and reports a failed Clear instead of stopping. The thread's usage meters show as skipped, like the Usage → Limits
  bars, when the demo has not allowed T3 Code to read agent usage.
- Composer context strip: the divider T3 Code now draws between the machine and the workspace controls no longer
  shows as an empty pill. It stays a thin line.

### Changed
- BolaLabs Palette: an active project filter is easy to miss on stock T3 Code, where the funnel turns into a small
  project badge. The button now has a lime ring and wash, and the picker's "All projects" row (the way to clear it)
  is tinted and bold. Colour only; the layout stays stock.

## [0.11.1] - 2026-12-10

### Fixed
- Install: the README command failed in Windows PowerShell, where `curl` is an alias of `Invoke-WebRequest`
  (`A parameter cannot be found that matches parameter name 'LO'`). The README now has one tested command each for
  PowerShell (5.1 and 7), Command Prompt, and macOS or Linux. Each saves to the temp folder and sets the theme
  only if the download worked. The install section is split into one step, by hand, and just the colours.
- New thread screen: the project name no longer runs into T3 Code's "?". The question sits on its own line
  ("What should we build?") and the project is a pill under it, with a lime dot, the name and a chevron. It
  brightens on hover and while the picker is open, and long names end in an ellipsis.
- `npm run check` reports the Usage → Limits bars as skipped, not missing, when the demo has not allowed T3 Code to
  read agent usage yet.

### Changed
- README images, GIFs, launch film and social clip captured again on T3 Code `0.1.15-nightly.20261207`. The capture
  script keeps the demo meter values on T3's new meter rows and keeps the earlier Usage stills when the demo has not
  allowed agent usage.

## [0.11.0] - 2026-12-06

### Changed
- Model picker: one quiet accent for what is chosen. The chosen provider, model and reasoning level sit on a faint
  lime wash with the lime mark and ease in. The row under the cursor is a neutral surface with neutral text, so hover
  never reads as a choice. Other providers rest dimmed until hovered, and the search field's focus line stays
  neutral. This replaces the strong lime fills, the bold text, the dark segment and the gauge underline.
- Extra High and above use the same wash in the warm warning tone.
- Sidebar: the open thread is a raised card (hairline edge, faint top light, soft shadow) and rows ease between
  states. A working thread's rail breathes in small steps, about five repaints a second, so it costs almost nothing
  to draw. Motion stops with reduced motion.
- Shorter CSS for the same greys, to stay under T3 Code's 50,000-character limit. Long repeated selectors (project
  filter, project folders, model picker, composer hints) are written once as nested blocks; about 1,700 characters
  free for later changes.

## [0.10.0] - 2026-11-29

### Changed
- **Renamed to BolaLabs** (and BolaLabs Palette), with ids `bolalabs` and `bolalabs-palette`. T3 Code's trademark
  policy does not allow "T3 Code" in a project's name. The files are `bolalabs.json` and `bolalabs-palette.json`,
  and the repository is `brunobola-portfolio/bolalabs-theme`. If you had T3 Code Labs installed, install the new
  file and pick BolaLabs once in Settings → Appearance. The header keeps T3 Code's name with the Labs pill.
- Quieter look: soft fills instead of outlines across the sidebar header, composer chips, the details card, the
  Usage cards, the project filter chip, the Labs pill and the Ctrl Alt N key cap. Hairlines are fainter in both
  modes.
- New chat is a quiet row like the search box, with the lime only on its icon; its key caps are neutral.
- The composer has a quiet edge; while you type it turns faintly lime with a soft glow (no 3px ring).
- Thread states: a short centred bar only for Working, needs-you and Failed, with no row tint. Done stays quiet.
- Model picker and command palette: the chosen or highlighted row is a fill, with no side bar or underline.
- Usage → Limits: a single-account card colours its number only; the thin ring is kept for cards with several
  accounts.
- The header rules also match `[data-sidebar-brand]`: a fork that marks its home link keeps its own wordmark and
  gets the beacon as a plain dot, without the Labs pill.
- Usage → Limits also styles single-account bars drawn as `div[role=img]` (newer T3 builds), not only buttons.

### Added
- `media/social/`: a 30-second square clip for social posts and a 1280x640 GitHub social preview, cut from
  the film by `media/src/social.mjs`.

### Fixed
- Menu icons only go on the multi-select menu (its last item is Delete). Other icon-less menus, such as the file
  browser's, no longer get misleading icons.

## [0.9.0] - 2026-11-29

### Added
- **Thread states**: each sidebar row has a rail in its state's colour: lime while the agent works, amber when it
  needs approval or input (with a faint amber tint), red when it failed, green when a reply is waiting.
- **Labs beacon**: the dot in the Labs pill blinks while any thread works, and turns amber when one needs you or red
  when one failed. It stays still with reduced motion.
- **T3 Code Labs Palette** (`t3-code-labs-palette.json`): a sibling theme with the BolaLabs colours and IBM Plex type
  on stock T3 Code, with no layout changes.
- README and media: a "Thread states" before/after image.

### Changed
- The multi-select menu icons are one nested CSS block, which frees room under the 50,000-character limit.

## [0.8.1] - 2026-11-29

### Fixed
- The New chat key chips fit with IBM Plex Mono installed, which is wider than Cascadia Code.

## [0.8.0] - 2026-11-29

### Changed
- **BolaLabs look**: night navy and slate surfaces with the BolaLabs lime accent, in dark and light. Text on lime is
  navy. Status colours (green, amber, red) stay apart from the lime.
- **Typography**: IBM Plex Sans and Plex Mono, as on bolalabs.pt, when installed; otherwise Segoe UI Variable and
  Cascadia Code. Section titles are small mono capitals, and the header badge is a Labs pill with a lime dot.
- The new thread screen has the bolalabs.pt dotted grid and a soft lime glow, and the project name in the accent.

### Added
- **Model picker**: the reasoning levels fill like a gauge up to the chosen one (amber from Extra High up, where turns
  get slow and costly), and a line under them says what the level trades, such as "Balanced · a good default".
- **Composer**: signal bars before the reasoning level (one to three bars, four amber bars from Extra High up).
- The active provider in the model picker is underlined in the accent, and favourite stars are filled.
- The launch film has a "Reasoning, at a glance" scene (66 s), and the README a reasoning GIF. Film, poster, GIFs
  and stills recaptured in the new look.

### Fixed
- The "⇧ project" chip on New chat no longer gets cut off.
- The sidebar's "Recents" title uses the mono caps of the other section titles.
- `npm run check` opens the Settled group when every demo thread is settled.
- The "before" images and film shots show stock T3 Code. They used to keep the theme's colours, because only
  its CSS was removed.

### Internal
- The meter colour rules test a whole decade at once (": 2" but not ": 2%"), which frees about 900 characters of
  the 50,000 the CSS may use.

## [0.7.0] - 2026-11-22

### Added
- **Project filter**: an active filter becomes a chip with the project's name and a **✕ Clear** pill. Pressing Clear opens
  T3's picker with its "All projects" row right under the pointer; releasing clears the filter. With a perfectly still
  mouse, or on touch, it takes a second click.
- The launch film has a project filter scene (60 s), and the README a before/after image of it. Film, poster and GIFs recaptured.
- `npm run check` also covers the filter chip and confirms that Clear removes the filter.

### Changed
- **Contrast**: small accent text, quiet text, counts and the light mode status colours now aim for WCAG AA (4.5:1).
  New chat uses a deeper clay so its white label reads clearly.
- The sidebar header wraps instead of using fixed columns, so it stays tidy on T3 builds without the Add project button
  (pingdotgg/t3code#33057).
- The New pill on project folders is 24 px high.

### Fixed
- Composer key hints fell back to the idle text once you typed while the agent was working.
- Composer key hints no longer appear beside Send when the composer has no attach button.
- The highlighted row in the Ctrl K palette is in the accent, like the project picker's.
- "New chat…" no longer wraps in a narrow sidebar.

## [0.6.0] - 2026-11-20

### Changed
- **Composer key hints** follow the composer's state: in a thread, Ctrl Alt ↵ send + new thread; on a new thread, Ctrl ↵ send in background; while the agent works, ↵ steer, Ctrl ↵ queue, and Alt ↑ edit queued once a message waits.

### Added
- The launch film has a new scene, "One click into any project": the **New** pill, then the project picker (54 s).
- `npm run check` in `media/src`: confirms on a demo instance that every selector the theme relies on still matches.

## [0.5.0] - 2026-11-20

### Changed
- **New chat…** now ends in an ellipsis: like T3's own New thread button, a click opens the project picker
  (Enter picks the current project). Shift+click or Ctrl+Shift+N skips the picker.

### Added
- **Project folders**: the hover action, T3's one-click "New thread in <project>", becomes an accent **New** pill.
- **New thread screen**: a chevron on the project name (it opens the project switcher) and a **Ctrl Alt N** chip on
  "or start without a project".
- **Command palette and project picker**: rounded rows, the highlighted row in the accent, and in the project picker a
  tip that Shift+click on New chat skips it. The project switcher, branch picker and menus use the same accent row.
- New README image: the new thread screen, before and after. Film, poster and GIFs recaptured.

### Fixed
- The breadcrumb's hover **+** no longer leaks onto other "New thread in …" buttons.

## [0.4.0] - 2026-11-20

### Changed
- **Sidebar header**: search, Projects and Add project share one row (icon buttons with T3's tooltips), and **New chat** sits under them with its shortcuts beside the label: Ctrl N, and ⇧ project for a new thread in the current project (Shift+click or Ctrl+Shift+N). About 75 px shorter than before.

### Added
- **Composer key hints**: while the composer has focus, its footer shows ↵ send, ⇧↵ new line and Ctrl+Shift+M model (T3's default bindings); hidden on narrow windows.
- **Permission chip**: the access mode below the composer is green, or amber for Full access; the branch chip uses monospace.
- **Model picker**: the active provider and the hovered model use the accent, the chosen model gets an accent edge, the selected effort is bold, and a footer lists the keys (↑↓, ↵, Esc, Ctrl+Shift+M).
- **Breadcrumb**: the project crumb shows a "+" on hover, since clicking it starts a new thread in that project.
- **Text selection** in the accent colour.
- **Media**: a before/after image of the composer and model picker (`media/composer-picker.png`); the film, poster and GIFs were recaptured with the new sidebar and composer.

## [0.3.0] - 2026-11-18

### Added
- **Usage → Limits**: each limit is a card with a quiet title and a traffic-light number (single-account limits); account bars keep their colour but get a fuller fill, calmer hatching, a crisper pace marker and an amber or red ring when that account runs low; "ahead of pace" shows amber and "under pace" green; the active Cost / Tokens / Limits view uses the accent.
- **README**: a before/after image of Usage → Limits, release and licence badges, and install links that point at the latest release.
- **Issue form** for reports like "something looks off after a T3 Code update", with a reminder to share demo data only.

## [0.2.0] - 2026-11-18

### Changed
- **Multi-select menu**: icons and the red Delete are anchored on what T3 marks (the submenu and the destructive item) instead of the item's position, so they stay right if T3 adds or reorders items.

### Added
- **Thread details card**: each section shows its name (Workspace, Version Control, Usage limits, Context window); usage values read "67% left"; Add project script is a dashed button with an accent hover.
- **Project folders**: 20 px icons (monograms and favicons aligned), the thread count as a pill (accent when the folder is open), the open folder's name in bold, and a pulsing "working" dot (static when the system asks for reduced motion).
- **Tooltips**: the first line (the meter's label) is bold.
- **Media**: launch film (`media/t3-code-labs-film.mp4`, 1080p, synthesized music and sound effects), poster, before/after image and wipe clip, and preview GIFs for the meters, composer, menus and dark/light modes. All captured from a demo T3 Code instance; scripts in `media/src`.

## [0.1.0] - 2026-11-17

First release: T3 Clawd's layout rebranded as T3 Code Labs, with colour-coded usage and context meters.

### Added
- **Labs branding**: "T3 Code" header with a Labs badge; the theme is named T3 Code Labs.
- **Usage meters**: usage limits turn green, amber (below 35% left) or red (below 15% left).
- **Context meter**: the context window turns amber at 65% used and red at 85%.
- **Composer**: accent focus glow; the context strip (checkout, branch, access) shows as chips.
- **Menus**: rounded context menus with an accent hover, and icons for the multi-select menu when it renders in HTML.

### Changed
- **Windows shortcut**: the New chat button shows Ctrl+N instead of ⌘N.
