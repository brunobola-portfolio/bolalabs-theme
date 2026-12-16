"""Build bolalabs.json (and bolalabs-palette.json) from src/base.json.

src/base.json is T3 Clawd (MIT, rohit3a/t3-clawd) with the ⌘N label changed to Ctrl+N.
This script layers the Labs changes on top and writes the theme file at the repo root.

    python scripts/build.py        # writes ./bolalabs.json and ./bolalabs-palette.json
    t3 theme set ./bolalabs.json   # publishes it and switches T3 Code to it
"""
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
src = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "src" / "base.json"
dst = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "bolalabs.json"
t = json.load(open(src, encoding="utf-8"))
c = t["css"]


def rep(old, new):
    global c
    assert c.count(old) == 1, (old[:60], c.count(old))
    c = c.replace(old, new, 1)


# T3 Clawd's effort-column rules test :has() on every element in the page; a div subject lets the browser skip
# all but divs (about 25 ms less each time the model picker opens).
rep(":has(>[data-model-picker-effort]){", "div:has(>[data-model-picker-effort]){")
rep(":has(>[data-model-picker-effort])+*{", "div:has(>[data-model-picker-effort])+*{")

# 1. Header: "T3 Code" + the beacon dot (no "Labs" pill since 0.12: it read as the old theme name)
rep('&::before{content:"T3";font-size:14.5px;font-weight:700;letter-spacing:-.02em}'
    '&::after{content:"Clawd";font-size:14.5px;font-weight:500;letter-spacing:-.01em;color:var(--o)}',
    '&::before{content:"T3 Code";font-size:14.5px;font-weight:600;letter-spacing:-.02em;white-space:nowrap}'
    '&::after{content:"";width:7px;height:7px;margin-left:3px;border-radius:50%;background:var(--bk,var(--mu3))}')


def icon(body):
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' "
           "stroke-width='2' stroke-linecap='round' stroke-linejoin='round'>" + body + "</svg>")
    return 'url("data:image/svg+xml,' + quote(svg, safe="=:/' ") + '")'


IC = {
    "check": icon("<circle cx='12' cy='12' r='10'/><path d='m9 12 2 2 4-4'/>"),
    "clock": icon("<circle cx='12' cy='12' r='10'/><path d='M12 6v6l4 2'/>"),
    "refresh": icon("<path d='M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8'/><path d='M21 3v5h-5'/>"
                    "<path d='M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16'/><path d='M8 16H3v5'/>"),
    "mail": icon("<path d='M21.2 8.4c.5.38.8.97.8 1.6v10a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V10a2 2 0 0 1 .8-1.6l8-6a2 2 0 0 1 2.4 0l8 6Z'/>"
                 "<path d='m22 10-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 10'/>"),
    "trash": icon("<path d='M3 6h18'/><path d='M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6'/>"
                  "<path d='M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2'/><path d='M10 11v6'/><path d='M14 11v6'/>"),
    "pin": icon("<path d='M12 17v5'/><path d='M9 10.76a2 2 0 0 1-1.11 1.79l-1.78.9A2 2 0 0 0 5 15.24V16a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-.76a2 2 0 0 0-1.11-1.79l-1.78-.9A2 2 0 0 1 15 10.76V7a1 1 0 0 1 1-1 2 2 0 0 0 0-4H8a2 2 0 0 0 0 4 1 1 0 0 1 1 1z'/>"),
    "dot": icon("<circle cx='12' cy='12' r='3'/>"),
}

# Multi-select menu = a top-level context menu where no item has a leading icon and with two
# separators, the second right before the last item, Delete (other icon-less menus, such as the file browser's or
# Blabs' status bar's, have one at most). T3 groups its items:
# [Unpin] [Snooze >] Settle [Mark unread] | [Regenerate titles] [group items] | Delete.
# No [style*=]/[class*=] inside :has(): Base UI rewrites inline styles while popups open, and each rewrite made the
# browser re-test the whole page (about 110 ms per model picker opening). Every test below is on the item itself.
B = 'button[role=menuitem]'
M = f'[data-context-menu][data-level="0"]:not(:has({B}>svg:first-child)):has([role=separator]~[role=separator]+{B}:last-child)'

extra = (
    # premium context menus
    "[data-context-menu]{border-radius:12px!important;border:1px solid var(--sbb);"
    "box-shadow:0 14px 36px var(--sh),0 2px 6px rgba(0,0,0,.1)!important}"
    "[data-context-menu]>div{padding:5px!important}"
    "[data-context-menu] button[role=menuitem]{min-height:32px!important;border-radius:7px!important;"
    "padding:5px 10px!important;gap:10px!important;font-size:13.5px!important;transition:background-color .12s}"
    "[data-context-menu] button[role=menuitem]:not([aria-disabled=true]):is(:hover,:focus-visible){"
    "background:color-mix(in srgb,var(--o) 13%,transparent)!important}"
    "[data-context-menu] button[role=menuitem]>svg:first-child{width:15px;height:15px;flex:none;opacity:.8}"
    "[data-context-menu] [role=separator]{margin:4px 6px!important;opacity:.7}"
    # icons for the multi-select menu (one nested block: the menu selector is long)
    f"{M}{{& {B}{{&::before{{content:\"\";flex:0 0 15px;width:15px;height:15px;opacity:.8;background:currentColor;"
    f"-webkit-mask:var(--ic,{IC['dot']}) center/contain no-repeat}}"
    # Anchored on Snooze (the first group's submenu, aria-haspopup), the separators and Delete (last): Unpin comes
    # first, Settle and Mark unread follow Snooze, Regenerate titles opens the second group.
    f"&:first-child:has(+[aria-haspopup]){{--ic:{IC['pin']}}}"
    f"&[aria-haspopup]:not([role=separator]~*){{--ic:{IC['clock']}}}"
    f"&[aria-haspopup]+{B}{{--ic:{IC['check']}}}"
    f"&[aria-haspopup]+{B}+{B}{{--ic:{IC['mail']}}}"
    f"[role=separator]+&:not(:last-child,[aria-haspopup]){{--ic:{IC['refresh']}}}"
    f"&:last-child{{--ic:{IC['trash']};&:not([aria-disabled=true]){{color:var(--err)!important;"
    f"&:is(:hover,:focus-visible){{background:color-mix(in srgb,var(--err) 13%,transparent)!important}}}}}}}}}}"
    # composer: a quiet edge, and on focus a faint accent edge with a soft halo; the context strip as soft chips
    ":root [data-slot=composer-host]{border-color:var(--line)!important;&:focus-within{border-color:color-mix(in srgb,var(--o) 30%,transparent)!important;"
    "box-shadow:0 10px 32px -16px color-mix(in srgb,var(--o) 24%,transparent),var(--csh)!important}}"
    ":is([data-slot=composer-context-strip] [data-composer-context-control]:not([role=separator]),[data-slot=composer-context-strip] [data-slot=combobox-trigger]){height:26px!important;padding:0 10px!important;"
    "gap:6px!important;border-radius:999px!important;font-size:12.5px!important;"
    "background:rgba(127,127,127,.08)!important;border-color:transparent!important;"
    "transition:background-color .15s,color .15s;& svg{width:13px!important;height:13px!important}"
    "&:hover{color:var(--hi)!important;background:rgba(127,127,127,.15)!important}}"
    "[data-chat-provider-model-picker]{border-radius:8px!important;&:hover{background:rgba(127,127,127,.12)!important}}"
    # thread details card
    "[data-thread-details-card]{border-color:transparent!important;box-shadow:var(--csh)!important}"
)
# Observability: traffic-light usage + context meters (rows expose "Name: N% left|used")
# *= not $=: newer T3 adds the pace and reset time after the value ("Session: 81% left. Under pace · …")
U = 'section[aria-label="Usage limits"] [aria-label*="% left"]'
X = ':is(section[aria-label="Usage limits"],section[aria-label="Context window"]) [aria-label*="% used"]'  # usage too, with T3's "show used"
def any_pct(base, nums, suffix):
    # " 5% l" is unique in "Session: 5% left" and "Claude: 5% left, resets…" (" 15% l" has a digit before the 5).
    # A whole decade from 20 up is one test: ": 2" but not ": 2%" is 20-29 (no value has three digits there).
    nums, parts = set(nums), []
    for d in range(2, 10):
        if set(range(d * 10, d * 10 + 10)) <= nums:
            nums -= set(range(d * 10, d * 10 + 10))
            parts.append(f'[aria-label*=": {d}"]:not([aria-label*=": {d}%"])')
    parts += [f'[aria-label*=" {n}% {suffix[0]}"]' for n in sorted(nums)]
    return f"{base}:is(" + ",".join(parts) + ")"
u_low, u_mid = range(0, 15), range(15, 35)
x_high, x_mid = range(85, 101), range(65, 85)
extra += (
    f":is({U},{X}){{--meter:var(--ok);border-radius:7px!important;transition:background-color .12s;"
    "&:hover{background:rgba(127,127,127,.08)!important}"
    # label, bar (fill, and a tick where auto-compaction starts), value
    "&:not(a){&>span:nth-child(2){height:5px!important;background:rgba(127,127,127,.16)!important;"
    "&>span:not([aria-hidden]){background:var(--meter)!important;"
    "box-shadow:0 0 6px color-mix(in srgb,var(--meter) 30%,transparent)}}"
    "&>span:last-child{color:var(--meter)!important;font-weight:600!important}}"
    # newer T3 draws each usage limit as a link: the fill sits behind the row, then label, value, hidden details
    "&:is(a){&>span:first-child>span:first-child{background:color-mix(in srgb,var(--meter) 20%,transparent)!important}"
    "&>span:nth-child(3){color:var(--meter)!important;font-weight:600!important}}}"
    f"{any_pct(U, u_mid, 'left')},{any_pct(X, x_mid, 'used')}{{--meter:var(--warn)}}"
    f"{any_pct(U, u_low, 'left')},{any_pct(X, x_high, 'used')}{{--meter:var(--err)}}"
    ':is(section[aria-label="Usage limits"],section[aria-label="Context window"])'
    "{border-top:1px solid var(--line)!important}"
)
# Thread details card: section eyebrows, "left" on usage values, a clear "add script" affordance.
D = "[data-thread-details-card]"
# BolaLabs eyebrow: small mono caps, wide tracking
EYEBROW = "font:600 10px/1.4 var(--fm)!important;letter-spacing:.1em;text-transform:uppercase;color:var(--mu2)!important"
# the sidebar's "Recents" title (a Clawd pseudo-element) in the same voice
rep('content:"Recents";order:0;display:block;padding:12px 14px 4px;font-size:13.5px;font-weight:500;color:var(--mu)',
    'content:"Recents";order:0;display:block;padding:14px 14px 6px;' + EYEBROW)
extra += (
    f"{D} section[aria-label]>div:first-child:has(>h3){{display:flex!important;min-height:0!important;"
    "margin:0 0 3px!important;padding:2px 10px 0!important}"
    f"{D} section[aria-label]>div:first-child>h3{{{EYEBROW}}}"
    f"{U}:not(a)>span:last-child::after,{U}:is(a)>span:nth-child(3)::after{{content:\"left\";margin-left:3px;font-weight:400;font-size:11px;color:var(--mu2)}}"
    # two limits share a row in narrow cards: there the label stays on one line and the value drops "left"
    f"{U}:is(a){{container-type:inline-size;&>span:nth-child(2){{white-space:nowrap}}}}"
    f"@container (max-width:200px){{{U}:is(a)>span:nth-child(3)::after{{display:none}}}}"
    # the closed summary reads "27% left": T3 keeps the word for screen readers only
    "section[aria-label=\"Usage limits\"] [aria-expanded=false]>span>.sr-only{position:static;width:auto;height:auto;margin:0 0 0 -4px;"
    "clip:auto;clip-path:none;font-size:11px;color:var(--mu2);text-transform:lowercase}"
    f"{D} button[aria-label=\"Add project script\"]{{border-color:transparent!important;background:rgba(127,127,127,.06)!important;"
    "border-radius:8px!important;margin-top:4px!important;color:var(--mu)!important;"
    "transition:color .15s,background-color .15s;"
    "& svg{color:var(--o4)!important}"
    "&:hover{color:var(--hi)!important;"
    "background:color-mix(in srgb,var(--o) 8%,transparent)!important}}"
    # tooltips: the first line (the meter's own label) stands out
    "[data-slot=tooltip-viewport]>div>span:first-child:not(:only-child){font-weight:600}"
)
# Sidebar project folders: bigger icons, count as a pill, stronger open folder, live "working" dot. Hover (or keyboard
# focus) is the folder's inspect state: accent wash and monogram ring, the status dot spelled out, the hidden count kept
# beside the "+" (room is reserved, so it never covers the name). The folder's threads are not tinted: a sibling rule
# made each hover restyle the whole list (16 ms per hover with 250 rows). No transitions here: they restyle every frame.
F = "li[data-testid=sidebar-project-folder]>button[data-sidebar-row]"
FL = "li[data-testid=sidebar-project-folder]"
FW = 24  # room for the New button, right of the count
# One nested block under the folder's li, so its long selector is written once. The hover rules carry no !important:
# they only beat T3's layered Tailwind classes, and the audit cannot see :hover (it would keep every flag).
extra += (
    f"{FL}{{&>button[data-sidebar-row]{{height:34px!important;border-radius:9px!important;gap:10px!important;"
    "&>:first-child{width:20px!important;height:20px!important;flex:0 0 20px!important;"
    "border-radius:6px!important;overflow:hidden;outline-offset:1.5px;"
    "& :is(img,svg){width:100%!important;height:100%!important}}"
    "&[aria-expanded=true]>span.truncate{font-weight:600!important;color:var(--hi)!important}"
    "& .tabular-nums{display:inline-block;min-width:20px;line-height:18px;text-align:center;"
    "padding:0 6px;border-radius:9px;font-size:11px!important;font-weight:500;"
    "background:rgba(127,127,127,.13);color:var(--mc)!important}"
    "&>.bg-warning{--fd:var(--warn);--fl:\"needs you\"}&>.bg-error{--fd:var(--err);--fl:\"failed\"}"
    "&>.bg-success{--fd:var(--ok);--fl:\"done\"}"
    "&>.bg-info{--fd:var(--ot);--fl:\"working\";animation:t3lp 1.6s ease-in-out infinite;"
    "@media (prefers-reduced-motion:reduce){animation:none}}}"
    "&:is(:hover,:has(:focus-visible))>button[data-sidebar-row]{"
    "background:color-mix(in srgb,var(--o) 10%,transparent);"
    "&>span.truncate{color:var(--hi)}"
    "&>:first-child{outline:1.5px solid color-mix(in srgb,var(--o) 75%,transparent)}"
    "&>svg:last-child{color:var(--ot)}"
    "&>span:last-of-type{min-width:0;margin-left:0;padding-right:" + str(FW) + "px}"
    "& .tabular-nums{visibility:visible;background:color-mix(in srgb,var(--o) 16%,transparent);color:var(--ot)}"
    "&>:is(.bg-warning,.bg-error,.bg-success,.bg-info){width:auto;height:auto;display:inline-flex;align-items:center;gap:4px;"
    "margin-right:-3px;font-size:11.5px;font-weight:600;white-space:nowrap;animation:none;color:var(--fd);background:none;"
    "&::before{content:\"\";width:6px;height:6px;border-radius:50%;background:var(--fd)}&::after{content:var(--fl)}}}"
    # the hover action is T3's one-click "New thread in <project>" (no picker; T3's tooltip names it): a compact accent
    # "+" that fills in solid when pointed at, so the project's name keeps the room
    '& button[aria-label^="New thread in "]{'
    "width:20px!important;height:20px!important;min-width:0!important;min-height:0!important;padding:0!important;"
    "border-radius:6px!important;"
    "color:var(--ot)!important;background:color-mix(in srgb,var(--o) 18%,transparent)!important;"
    "& svg{width:13px!important;height:13px!important;margin:0!important;stroke-width:2.2}"
    "&:is(:hover,:focus-visible){background:var(--o);color:var(--on)}}}"
    "@keyframes t3lp{50%{opacity:.6}}"
)
# Usage → Limits dialog: one card per limit, a bar per account. Each bar is a button whose label reads
# "<account>: N% left, resets in …"; the fill keeps the account's colour, so the status rides on a ring instead.
L = '[role=dialog][aria-label=Usage]'
PB = '[aria-label*="% left, "]'  # a button per account; a single-account bar is a div[role=img] in newer T3
ROW = f'{L} section>div:has({PB})'
def pool(nums):
    return any_pct(PB, nums, "left")
extra += (
    f"{L} section>h2{{font-size:14px!important;font-weight:600!important;letter-spacing:-.01em}}"
    f"{ROW}{{--lvl:var(--ok);border-radius:12px!important;border-color:transparent!important;"
    "background:rgba(127,127,127,.045);transition:background-color .15s;&:hover{background:rgba(127,127,127,.07)}"
    # title as a quiet eyebrow, the number as the hero
    "&>div:first-child>span:first-child{font-size:12px!important;font-weight:600!important;color:var(--mu)!important;"
    "letter-spacing:.02em}"
    "&>div:first-child>span:nth-child(2)>span:first-child{letter-spacing:-.03em;font-feature-settings:'tnum'}}"
    # a single-account limit: the big number takes the traffic-light colour
    f"{ROW}:not(:has({PB}~{PB}))>div:first-child>span:nth-child(2)>span:first-child{{color:var(--lvl)!important}}"
    f"{ROW}:has({pool(u_mid)}){{--lvl:var(--warn)}}"
    f"{ROW}:has({pool(u_low)}){{--lvl:var(--err)}}"
    # pace hint: ahead of pace is a warning, headroom is good news
    f'{L} [role=img][aria-label^="Ahead of pace"]{{color:var(--warn)!important}}'
    f'{L} [role=img][aria-label^="Under pace"]{{color:var(--ok)!important}}'
    # the bars: richer fill, calmer hatching, crisper pace marker, readable labels
    f"{L} {PB}{{--lvl:transparent;border-radius:8px!important;"
    "box-shadow:inset 0 0 0 1px var(--lvl);transition:box-shadow .15s,filter .15s;"
    "&:hover{filter:brightness(1.08)}"
    "&>div[aria-hidden]{border-radius:8px!important}"
    "&>div[aria-hidden]>div>div:first-child{opacity:.6!important;border-radius:8px!important;"
    "background-image:linear-gradient(rgba(255,255,255,.14),rgba(255,255,255,0) 60%)}"
    "&>div[aria-hidden]>div>div:nth-child(2){opacity:.11!important}"
    "&>span[aria-hidden]:first-of-type{width:2px!important;box-shadow:0 0 0 1px rgba(0,0,0,.35)}"
    "&>div:last-child{font-size:12px!important;font-weight:600;text-shadow:0 1px 2px var(--sh)}"
    "&>div:last-child>span:last-child{border-radius:6px!important;border:0!important}}"
    f"{ROW}:not(:has({PB}~{PB})) {PB}{{box-shadow:none}}"
    f"{L} :is({pool(u_mid)}){{--lvl:color-mix(in srgb,var(--warn) 70%,transparent)}}"
    f"{L} :is({pool(u_low)}){{--lvl:color-mix(in srgb,var(--err) 80%,transparent)}}"
    # Cost / Tokens / Limits switch: the active view in the accent
    f"{L} [data-slot=toggle-group] [data-slot=toggle][aria-pressed=true]{{"
    "background:color-mix(in srgb,var(--o) 16%,transparent)!important;color:var(--hi)!important}"
)
# Sidebar header, compact: search and the two icon actions share one row; New chat sits under them with its
# shortcuts beside the label (Ctrl+N, and Shift for "new thread in the current project", as T3's tooltip says).
H = 'div:has(>div.shrink-0>[aria-label="New thread"])'
rep(H + '{flex-direction:column!important;align-items:stretch!important;gap:4px!important;',
    H + '{flex-wrap:wrap!important;gap:6px!important;&>div:not(.shrink-0){flex:1 1 90px!important}')
rep('&>div.shrink-0>[aria-label="Add project"]::after{content:"Add project"}'
    '&>div.shrink-0>:not([aria-label="New thread"],[aria-label="Add project"]){order:-1;&::after{content:"Projects"}}',
    '&>div.shrink-0>:not([aria-label="New thread"]){flex:0 0 34px;width:34px!important;justify-content:center!important;padding:0!important;'
    'height:36px!important;min-height:36px!important;max-height:36px!important;border-radius:10px!important;'
    'background:var(--sb)!important;border-color:transparent!important;color:var(--mu)!important;'
    '&:hover{color:var(--hi)!important;background:rgba(127,127,127,.14)!important}}'
    '&>div.shrink-0>:not([aria-label="New thread"],[aria-label="Add project"]){order:-1}')
rep('&>div.shrink-0>[aria-label="New thread"]{order:5;margin-top:8px!important;',
    '&>div.shrink-0>[aria-label="New thread"]{order:5;margin-top:4px!important;white-space:nowrap;')
rep('justify-content:center!important;gap:8px!important;background:var(--o)!important;',
    'justify-content:flex-start!important;padding:0 7px 0 12px!important;gap:8px!important;background:var(--o)!important;')
KEY = ("font:500 10px/1 var(--fm);letter-spacing:-.03em;white-space:nowrap;"
       "color:var(--mu);background:rgba(127,127,127,.13);padding:4px 5px;border-radius:5px")
rep('&::after{content:"New chat"}&::before{content:"Ctrl+N";position:absolute;right:12px;top:50%;'
    'transform:translateY(-50%);font-size:11.5px;font-weight:500;letter-spacing:0;color:rgba(255,255,255,.8);'
    'background:rgba(0,0,0,.14);padding:2px 6px;border-radius:5px}',
    # T3's New thread opens the project picker (chat.new); the ellipsis says so. Shift+click skips the picker.
    '&::after{content:"New chat\\2026";order:1}'
    f'&::before{{content:"Ctrl N";order:2;margin-left:auto;{KEY}}}'
    '&>span[aria-hidden]{display:inline-flex!important;order:3;position:static!important;z-index:auto!important;width:auto!important;'
    'height:auto!important;translate:none!important;transform:none!important;'
    f'&::after{{content:"\\21E7\\2009project";{KEY};background:rgba(127,127,127,.08)}}}}')

# Active project filter: the 34px icon becomes a chip above the list: funnel, project name, Clear pill.
# The name comes from the trigger's label ("Filter threads by project: <name>", or "Projects: <name>" in T3 builds
# since #33057): its first line, squeezed to 1px text with wide word gaps, holds exactly the prefix and is out of sight.
# A theme cannot add a click. The picker opens on press and commits the highlighted row on release, so its
# "All projects" row (the one row without buttons whose icon sits in a span) is placed right under the Clear pill.
# The row is fixed to the popup (contain:layout makes the popup its box), so neither the old scroll area nor the
# virtual list of newer T3 (rows absolutely placed in boxes with contain:content, which clipped it) can move it.
# The pill is T3's touch-target span, which T3 puts at z-index -10: lifted, or light mode's opaque chip hides it.
FT = ':is([aria-label^="Filter threads by project:"],[aria-label^="Projects: "])'
FC = f"{H}>div.shrink-0>{FT}"
PILL = ("display:flex!important;align-items:center;justify-content:center;width:64px!important;height:24px!important;"
        "min-height:0!important;padding:0!important;border-radius:6px!important;font-size:11.5px;font-weight:600;"
        "color:var(--ot)!important;background:color-mix(in srgb,var(--o) 14%,transparent)!important;")
CLEAR = r'content:"\2715\A0 Clear"'
HOT = "background:color-mix(in srgb,var(--o) 24%,transparent)!important"
FUNNEL = icon("<path d='M3 6h18M7 12h10M10 18h4'/>")
# The picker's rules share one long prefix, written once as a nested block (same specificity).
FO = f"body:has({FT}[aria-expanded=true])"
FP = "& [data-slot=combobox-positioner][data-side=bottom]"
ALL = "& [data-slot=combobox-item]:not(:has(button)):has([data-slot=combobox-item-content]>span:first-child)"
extra += (
    f"{FC}{{order:6!important;flex:1 0 100%;display:block!important;position:relative;width:100%!important;overflow:hidden;"
    "margin-top:4px!important;padding:0 76px 0 35px!important;text-align:left!important;color:var(--hi)!important;"
    "border-color:transparent!important;background:color-mix(in srgb,var(--o) 8%,var(--sb))!important;"
    "&:hover{background:color-mix(in srgb,var(--o) 13%,var(--sb))!important}"
    "&::first-line{font-size:1px;word-spacing:40px}"
    "&::before{content:attr(aria-label);display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow:hidden;"
    "height:68px;margin-top:-34px;font-size:13px;font-weight:500;line-height:34px;text-indent:calc(100% - 150px);"
    "white-space:normal;word-break:break-word}"
    "&>span:first-child{position:absolute;left:11px;top:50%;translate:0 -50%;width:15px;height:15px;background:var(--ot);"
    f"-webkit-mask:{FUNNEL} center/contain no-repeat;&>*{{display:none!important}}}}"
    f"&>span:last-child{{position:absolute!important;left:auto!important;right:5px;top:5px!important;translate:none!important;"
    f"pointer-events:auto!important;z-index:1!important;{PILL}&::after{{{CLEAR}}}&:hover{{{HOT}}}}}}}"
    f'{H}>div.shrink-0>[aria-label^="Projects: "]::before{{text-indent:calc(100% - 30px)}}'
    f"{FO}{{"
    # capped before the side is chosen, so short windows do not flip it away from the chip
    "& [data-slot=combobox-popup]{max-height:min(23rem,calc(100dvh - 210px))!important}"
    f"{FP}{{&>span{{width:var(--anchor-width)!important;max-width:none!important;top:-40px}}"
    "& [data-slot=combobox-popup]>label:has([data-slot=combobox-input]){padding-top:5px!important}"
    "& [data-slot=combobox-input]{padding-right:64px!important}"
    "& [data-slot=combobox-popup]{contain:layout}& [data-slot=combobox-list] div{contain:none!important}"
    "& [data-slot=scroll-area-viewport]{mask-image:none!important}"
    "& [data-slot=combobox-item][aria-selected=true]{background:color-mix(in srgb,var(--o) 9%,transparent);color:var(--hi)}"
    f"{ALL}{{position:fixed!important;top:4px;right:4px;z-index:2;{PILL}&>div{{display:none}}&:is(:hover,[data-highlighted]){{{HOT}}}"
    f"&::after{{{CLEAR};{CLEAR}/\"All projects, clear filter\"}}}}}}}}"
    # the placement rules stop matching when it closes: do not let it jump back during the exit animation
    '[data-slot=combobox-positioner][data-closed]:has([aria-label="Search projects"]){visibility:hidden}'
    # Blabs renders a real clear button ([data-project-scope-clear]) after the filter: it takes the pill's place on
    # the chip (the chip is the header's last row) and clears in one click; the stand-in pill steps aside.
    # :is(#_,…) lends it an id's weight, over the header's generic icon-button rule, without the long prefix.
    f"div:has(>div.shrink-0>[data-project-scope-clear]){{position:relative;&>div.shrink-0>{FT}>span:last-child{{display:none!important}}}}"
    f":is(#_,[data-project-scope-clear]){{position:absolute;right:5px;bottom:7px;z-index:2;{PILL}"
    # the header forces 14px/400 on its buttons with !important; the label's own font is not theirs to force
    f"&>svg{{display:none}}&::after{{{CLEAR};font-size:11.5px;font-weight:600}}&:hover{{{HOT}}}}}"
)

# Settle sits where the status shows: grey at rest, so it does not read as a lime state
rep('[aria-label="Settle thread"]{color:var(--o)!important;font-weight:500!important;border-radius:6px!important;& svg{color:var(--o)!important;stroke:var(--o)!important}',
    '[aria-label="Settle thread"]{color:var(--mu)!important;font-weight:500!important;border-radius:6px!important;& svg{color:inherit!important;stroke:currentColor!important}')

# Style work: a selector whose last part is bare (*, :has(), :not()) is tested against every element, and an ancestor
# the browser cannot rule out quickly (a :has() or a sibling combinator) is walked for each of them. Traced with
# Chrome's selector stats while pointing along the sidebar; each of these was among the costliest.
rep("& *{flex-wrap:nowrap!important;white-space:nowrap}", "white-space:nowrap;")  # inherits; nothing in it wraps
rep("& :has([data-composer-permissions-trigger]),& [data-composer-permissions-trigger]{", "& [data-composer-permissions-trigger]{")
rep(":has(>li[data-thread-item]){display:flex", "ul:has(>li[data-thread-item]){display:flex")
rep("[data-testid*=working-h]~:not(", "[data-testid*=working-h]~li:not(")
rep('[data-slot=sidebar] :is([aria-label="Go back"],[aria-label="Go forward"])', '[data-slot=sidebar] button:is([aria-label="Go back"],[aria-label="Go forward"])')

# Breadcrumb: the project crumb starts a new thread in that project; say so with a "+" on hover.
extra += (
    'nav[aria-label="Thread breadcrumb"] button[aria-label^="New thread in "]{border-radius:6px;transition:background-color .12s;'
    '&::after{content:"+";display:none;margin-left:2px;font-weight:600;color:var(--o)}'
    '&:hover{background:rgba(127,127,127,.1);&::after{display:inline}}}'
)

# New thread screen: the project name is a switcher (a pill on its own line), and "or start without a project" gets
# its shortcut (T3's tooltip: Ctrl+Alt+N).
# With no project T3 puts the switcher under the question (p>, not in the h1): the same pill, dashed while empty,
# and the folder hover's wash and ring when pointed at, so both states read as one control.
rep("padding:3px 9px!important;border-radius:7px!important;font-size:13px!important;",
    "padding:5px 12px!important;border-radius:999px!important;font-size:13px!important;outline:1px dashed rgba(127,127,127,.4);outline-offset:-1px;")
rep("&:hover,&[data-popup-open]{background:rgba(127,127,127,.14)!important;color:var(--hi)!important}",
    "&:is(:hover,[data-popup-open]){background:color-mix(in srgb,var(--o) 14%,transparent)!important;color:var(--hi)!important;"
    "outline:1.5px solid color-mix(in srgb,var(--o) 75%,transparent)}")
rep("[data-draft-project-trigger]{cursor:pointer;transition:color .15s,background-color .15s,text-decoration-color .15s}",
    "[data-draft-project-trigger]{cursor:pointer}")  # a switcher answers at once, like the folders
DH = "div:has(>div>h1 [data-draft-project-trigger])"
H1 = "h1:has([data-draft-project-trigger])"
extra += (
    # the question on one line, the project under it as a pill switcher (dot, name, chevron); T3's "?" goes
    f"{H1}{{flex-direction:column!important;gap:14px!important;font-weight:600!important;letter-spacing:-.025em;"
    "&>span:first-child>span:first-child{display:inline!important}&>span:first-child>span:last-child,"
    "&>span:last-child>span:last-child{display:none!important}"
    "&>span:last-child{font-size:15px!important;letter-spacing:0!important;max-width:min(520px,100%)}}"
    "h1 [data-draft-project-trigger]{color:var(--ot)!important;gap:8px;padding:6px 13px 6px 11px;border-radius:999px;text-decoration:none!important;"
    "background:color-mix(in srgb,var(--o) 9%,transparent);box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--o) 20%,transparent);"
    "&::before{content:\"\";width:6px;height:6px;flex:none;border-radius:50%;background:currentColor;"
    "box-shadow:0 0 0 3px color-mix(in srgb,currentColor 18%,transparent)}"
    "&::after{content:\"\";width:5px;height:5px;flex:none;margin-left:2px;border:solid currentColor;border-width:0 1.5px 1.5px 0;"
    "rotate:45deg;translate:0 -2px;opacity:.6}"
    # hover and open read like a hovered sidebar folder: a stronger wash and the accent ring, no animation
    "&:is(:hover,[data-popup-open]){background:color-mix(in srgb,var(--o) 14%,transparent);"
    "box-shadow:inset 0 0 0 1.5px color-mix(in srgb,var(--o) 75%,transparent);&::after{opacity:1;translate:0}}"
    "&>span{text-decoration:none!important}}"
    f'{DH}>p>button::after{{content:"Ctrl Alt N";margin-left:8px;font-size:10.5px;font-weight:500;'
    "padding:2px 5px;border-radius:5px;background:rgba(127,127,127,.12);color:var(--mu2)}"
)

# Composer: keyboard hints while you type (T3's default bindings), and the permission mode at a glance.
CA = "div:first-child:not([data-chat-composer-actions])"
CF = f"[data-chat-composer-footer]>{CA}"
# Stop while the box is empty; T3 swaps it for Steer/Queue message once there is text to send
RUN = '[aria-label="Stop generation"],[aria-label=Stopping],[aria-label="Steer message"],[aria-label="Queue message"]'
extra += (
    f"{CF}{{display:flex;align-items:center;gap:10px;min-width:0;"
    # The hints follow the composer's state (T3's default bindings and follow-up mode, steer):
    # an open thread, a new thread (draft), a running agent (Stop generation shows), and a queued message.
    "&::after{content:\"\\21B5  send   \\B7   \\21E7\\21B5  new line   \\B7   Ctrl Alt \\21B5  send + new thread   \\B7   Ctrl \\21E7 M  model\";"
    "white-space:pre;overflow:hidden;text-overflow:ellipsis;font-size:11.5px;color:var(--mu2);"
    "opacity:0;transition:opacity .2s}}"
    f"body:has([data-draft-project-trigger]) {CF}::after{{content:\"\\21B5  send   \\B7   \\21E7\\21B5  new line   \\B7   Ctrl \\21B5  send in background   \\B7   Ctrl \\21E7 M  model\"}}"
    f"[data-chat-composer-footer]:has(button:is({RUN}))>{CA}::after{{content:\"\\21B5  steer   \\B7   Ctrl \\21B5  queue   \\B7   \\21E7\\21B5  new line   \\B7   Ctrl \\21E7 M  model\"}}"
    f"body:has([aria-label^=\"Queued message\"]) [data-chat-composer-footer]:has(button:is({RUN}))>{CA}::after{{content:\"\\21B5  steer   \\B7   Ctrl \\21B5  queue   \\B7   Alt \\2191  edit queued   \\B7   \\21E7\\21B5  new line\"}}"
    f"[data-chat-composer-surface]:focus-within {CF}::after{{opacity:1}}"
    f"@media (max-width:1000px){{{CF}::after{{display:none}}}}"
    '[data-slot=composer-context-strip] button[aria-label^="Permissions:"]{--pm:var(--ok);'
    "color:color-mix(in srgb,var(--pm) 80%,var(--hi))!important;"
    "background:color-mix(in srgb,var(--pm) 9%,transparent)!important}"
    '[data-slot=composer-context-strip] button[aria-label="Permissions: Full access"]{--pm:var(--warn)}'
    '[data-slot=composer-context-strip] button[aria-label^="Branch:"] [title]{font-family:var(--font-mono,ui-monospace),monospace;font-size:12px}'
)

# Model picker popup: one accent treatment. What is chosen (provider, model, level) sits on a soft lime wash with
# its mark in lime, never a lime outline; the row under the cursor is a neutral surface, so hover never reads as a
# choice. Other providers rest dimmed until hovered, and the search field's focus line stays neutral.
MP = "[data-model-picker-content]"
SOFT = "color-mix(in srgb,var(--hi) 6%,transparent)"
EASE = "background-color .16s,color .16s,opacity .16s,box-shadow .16s"
LIME = "background:var(--lw)!important"
extra += (
    ":root{--lw:color-mix(in srgb,var(--o) 12%,transparent)}"
    f"{MP}{{& [data-model-picker-provider] button{{border-radius:8px!important;transition:{EASE}}}"
    f"& [data-model-picker-provider] button[aria-pressed=true]{{{LIME};color:var(--hi)!important}}"
    "& [data-model-picker-provider]:not(:hover) [aria-pressed=false]>*{opacity:.55;transition:opacity .16s}"
    '& button[aria-label="Remove from favorites"] svg{color:var(--o4)!important;fill:var(--o4)!important}'
    "& div:has(>*>*>[data-slot=combobox-input]):focus-within{border-color:var(--line)!important}"
    f"& [data-slot=combobox-item]{{border-radius:8px!important;transition:{EASE}}}"
    f"& [data-slot=combobox-item][data-highlighted]{{background:{SOFT}!important;color:var(--hi)!important}}"
    f"& [data-slot=combobox-item][aria-selected=true]{{color:var(--hi)!important;{LIME};& svg.lucide-check{{color:var(--ot)}}}}}}"
    f"div:has(>{MP})::after{{content:\"\\2191\\2193  move   \\B7   \\21B5  choose   \\B7   Esc  close   \\B7   Ctrl \\21E7 M  toggle\";"
    "display:block;white-space:pre;padding:7px 14px 8px;font-size:11px;color:var(--mu2);"
    "border-top:1px solid var(--line)}"
)
# Reasoning effort, read at a glance. In the picker: the chosen segment is a soft raised surface that eases in
# (its text turns warm from Extra High up, where turns get slow and costly) and a caption under them says what the
# level trades.
# In the composer: signal bars before the level name. T3 marks each row with data-effort-level, and the trigger's
# label reads "<model>, <level> · <mode>".
E = "[data-model-picker-effort]"
EG = f"{E} [role=radiogroup]"
EFFORT = {"Low": "Fastest replies \\B7  fewest tokens", "Medium": "Balanced \\B7  a good default",
          "High": "Thinks longer \\B7  for harder tasks", "Extra High": "Deep reasoning \\B7  slower",
          "Max": "Maximum depth \\B7  slow, uses the most tokens", "Ultra": "Longest thinking \\B7  use sparingly"}
HOTLV = ':is([data-effort-level="Extra High"],[data-effort-level=Max],[data-effort-level=Ultra])'
extra += (
    f"{E}>div:first-child span:first-child{{{EYEBROW}}}"
    f"{EG}{{position:relative;margin-bottom:22px!important;background:rgba(127,127,127,.07)!important;"
    "&:not(:has([data-effort-level=High])){margin-bottom:4px!important}"
    f"&>[role=radio]{{position:static!important;transition:{EASE};&:not([aria-checked=true]):hover{{background:{SOFT}!important}}}}"
    f"&>[data-effort-level][aria-checked=true]{{{LIME};color:var(--ot)!important;font-weight:500}}"
    f"&>{HOTLV}[aria-checked=true]{{--lw:color-mix(in srgb,var(--warn) 12%,transparent);"
    "color:color-mix(in srgb,var(--warn) 75%,var(--hi))!important}"
    "&>[aria-checked=true]::after{content:var(--ec,\"\");position:absolute;left:2px;top:calc(100% + 6px);"
    "font-size:11.5px;font-weight:400;white-space:pre;color:var(--mu)}}"
    + "".join(f'[data-effort-level={k if " " not in k else repr(k)}]{{--ec:"{v}"}}' for k, v in EFFORT.items())
)
CM = "[data-chat-provider-model-picker]"
BAR = "linear-gradient(var(--b{0}),var(--b{0})) {1}px 100%/2.5px {2}px no-repeat"
extra += (
    f"{CM}{{--q:rgba(127,127,127,.35);--f:var(--ot);--b1:var(--q);--b2:var(--q);--b3:var(--q);--b4:var(--q)}}"
    f"{CM} [data-composer-control-label]::before{{content:\"\";display:var(--bd,none);width:14px;height:10px;margin-right:5px;"
    "background:" + ",".join(BAR.format(i + 1, round(i * 3.8, 1), 4 + 2 * i) for i in range(4)) + "}"
    f'{CM}:is([aria-label*=", Low"],[aria-label*=", Medium"],[aria-label*=", High"]){{--b1:var(--f);--bd:inline-block}}'
    f'{CM}:is([aria-label*=", Medium"],[aria-label*=", High"]){{--b2:var(--f)}}'
    f'{CM}[aria-label*=", High"]{{--b3:var(--f)}}'
    f'{CM}:is([aria-label*=", Extra High"],[aria-label*=", Max"],[aria-label*=", Ultra"]){{--f:var(--warn);--bd:inline-block;'
    "--b1:var(--f);--b2:var(--f);--b3:var(--f);--b4:var(--f)}"
)

# Command palette (Ctrl K, and the project picker New chat opens): accent row, and in the project picker a tip
# that Shift+click on New chat skips it. The picker is the palette with a Back button.
P = "[data-command-palette]"
extra += (
    f"{P} [data-slot=command-item]{{border-radius:8px!important;transition:background-color .1s}}"
    f"{P} [data-slot=command-item][data-highlighted]{{background:linear-gradient(var(--ro),var(--ro))!important}}"
    f"{P} [data-slot=command-shortcut]{{font-variant-numeric:tabular-nums}}"
    # every other list popup (project switcher, branch picker, menus) gets the same accent row
    ":is([data-slot=combobox-popup] [data-slot=combobox-item],[data-slot=menu-popup] [data-slot=menu-item])[data-highlighted]{"
    "background:color-mix(in srgb,var(--o) 12%,transparent)!important}"
    # the project under the pointer wears the same icon ring as a hovered sidebar folder
    ":is([data-slot=command-item],[data-slot=combobox-item])[data-highlighted] [data-slot=project-monogram]{"
    "outline:1.5px solid color-mix(in srgb,var(--o) 75%,transparent);outline-offset:1.5px}"
    f"{P}:has([aria-label=Back]) [data-slot=command-footer]::after{{"
    "content:\"\\21E7  click New chat to skip this\";font-size:11px;color:var(--mu2);white-space:nowrap}"
    f"@media (max-width:700px){{{P} [data-slot=command-footer]::after{{display:none}}}}"
)

# BolaLabs look on the new thread screen: the dotted grid and the lime glow of bolalabs.pt behind the question,
# and the project name in the accent.
extra += (
    "[data-chat-canvas]:has([data-draft-project-trigger])::before{content:\"\";position:absolute;inset:0;z-index:1;pointer-events:none;"
    "background:radial-gradient(ellipse 34% 26% at 50% 40%,color-mix(in srgb,var(--o) 7%,transparent),transparent 70%),"
    "radial-gradient(circle,var(--dot) 1px,transparent 1.5px) 0 0/28px 28px;"
    "-webkit-mask:radial-gradient(ellipse 65% 60% at 50% 42%,#000 25%,transparent 80%)}"
    # numbers line up
    ":is([aria-label$=\"% left\"],[aria-label$=\"% used\"],span.tabular-nums,[data-slot=badge]){font-variant-numeric:tabular-nums}"
    "::selection{background:color-mix(in srgb,var(--o) 30%,transparent)}"
)
# Thread states at a glance. T3 labels each sidebar row "<title>, <status>, <project>" (no project: ends with
# the status). A rail on the left of the row takes the state's colour: lime while the agent works, amber when it
# needs you, red when it failed, green when it finished and you have not looked, grey when it is offline. The Labs
# pill's dot is the beacon for the whole sidebar: the most urgent state's colour, grey when nothing is going on. With
# the sidebar closed it sits on the button that opens it.
R = "[data-thread-item]>[data-sidebar-row]"  # flat rows (sidebar-row-card) and rows in project folders
HOME = 'a[aria-label="T3 Code home"]'


def st(*words):
    return ":is(" + ",".join(f'[aria-label*=", {w}, "],[aria-label$=", {w}"]' for w in words) + ")"


RUN, ATT, BAD = st("Working", "Setting up", "Goal"), st("Approval", "Input", "Needs you", "Request"), st("Failed")
DONE, OFF = st("Done", "Woke"), st("Connecting", "Reconnecting", "Offline", "Pending")
TRIG = "[data-sidebar=trigger][aria-pressed=false]"


def on(state, counter, decls):
    # the counter sits on the li: its content-visibility keeps counters set below it inside it
    return (f"[data-thread-item]:has(>[data-sidebar-row]{state}){{counter-increment:{counter};"
            f"&>[data-sidebar-row]{{{decls}}}}}")


extra += (
    f"{R}{{background-image:linear-gradient(var(--st,#0000),var(--st,#0000));background-size:3px 44%;"
    "background-position:0 50%;background-repeat:no-repeat;transition:background-color .18s,box-shadow .18s,opacity .18s;"
    # the open thread is a raised card: a hairline edge, a faint top light and a soft drop
    "&[aria-current=page]{box-shadow:inset 0 1px 0 #ffffff0a,0 0 0 1px var(--line),0 2px 8px -2px var(--sh)!important}}"
    # One rule per state: the rail's colour, the same colour for T3's own label, and a counter for the sidebar's foot.
    # A working thread's rail breathes in steps: about 5 repaints a second, not one per frame.
    + on(RUN, "r", "--st:var(--ot);--info-foreground:var(--ot);animation:t3rl 2.4s steps(6) infinite")
    + on(ATT, "a", "--st:var(--warn);--warning-foreground:var(--warn);--color-indigo-300:var(--warn);--color-indigo-600:var(--warn);--guest-foreground:var(--warn)")
    + on(BAD, "f", "--st:var(--err);--error-foreground:var(--err)")
    + on(DONE, "d", "--st:var(--ok);--info-foreground:var(--ok)") +
    f"{R}{OFF}{{--st:var(--mu3)}}"
    f"{R}{st('Limited')}{{--st:var(--warn)}}"  # out of usage: nothing to answer, so not counted below
    "@keyframes t3rl{50%{background-size:3px 68%}}"
    f"@media (prefers-reduced-motion:reduce){{{R}{{animation:none!important;transition:none}}}}"
    # the beacon: the body carries the most urgent state's colour (last rule wins) and the counts' text
    "body{counter-reset:a f r d}"
    f"body:has({R}{DONE}){{--bk:var(--ok);--cd:counter(d) \"\\A0 done   \"}}"
    f"body:has({R}{RUN}){{--bk:var(--ot);--cr:counter(r) \"\\A0 working   \"}}"
    # T3's closed Working shelf renders no rows either, and shows its own number beside its title
    "body:has([data-testid=sidebar-working-shelf-toggle][aria-expanded=false]){--bk:var(--ot);--cr:\"agents working   \"}"
    f"body:has({R}{BAD}){{--bk:var(--err);--ct:var(--hi);--cf:counter(f) \"\\A0 failed   \"}}"
    # a closed project folder renders no rows; T3 puts its threads' most urgent state on the folder as a dot
    f"body:has({F}>.bg-error){{--bk:var(--err);--ct:var(--hi);--cg:\"more in folders\"}}"
    f"body:has({R}{ATT}){{--bk:var(--warn);--ct:var(--hi);--ca:counter(a) \"\\A0 waiting for you   \"}}"
    f"body:has({F}>.bg-warning){{--bk:var(--warn);--ct:var(--hi);--cg:\"more in folders\"}}"
    # with the sidebar closed the beacon shows on the button that opens it, only when there is something to see
    f"{TRIG}{{position:relative}}{TRIG}::after{{content:\"\";position:absolute;top:5px;right:5px;width:6px;"
    "height:6px;border-radius:50%;background:var(--bk,#0000)}"
    # the sidebar's foot counts the threads in each state ("1 waiting for you   2 working"), most urgent first
    "[data-sidebar=footer]::before{content:var(--ca,\"\") var(--cf,\"\") var(--cr,\"\") var(--cd,\"\") var(--cg,\"\");"
    "white-space:pre-wrap;font-size:11px;font-weight:500;color:var(--ct,var(--mu));padding:4px 6px 4px 22px;"
    "background:radial-gradient(circle at 11px 12px,var(--bk,#0000) 3px,#0000 3.5px)}"
    # the timeline: a pending approval stands out from the work log; an error row gets a red edge
    "[data-v2-item-type=approval_request]{border-color:color-mix(in srgb,var(--warn) 60%,transparent)!important;"
    "box-shadow:0 0 0 3px color-mix(in srgb,var(--warn) 12%,transparent)}"
    "[data-v2-item-type=error]{box-shadow:inset 2px 0 var(--err);border-radius:4px}"
    # keyboard focus stays visible on everything the theme restyles
    ":is(button,a,[role=menuitem],[role=option],[role=radio]):focus-visible{outline:2px solid var(--ot);outline-offset:-2px}"
)
c = c + extra
assert c.count("{") == c.count("}"), "unbalanced braces"
# The accent is lime now: whatever sits on it is ink (--on), not white.
c = c.replace("color:#fff!important", "color:var(--on)!important").replace("stroke:#fff!important", "stroke:var(--on)!important")
for old in ("rgba(217,119,87,.6)", "rgba(217,119,87,.15)", "rgba(217,119,87,.14)"):
    assert old in c, old
    c = c.replace(old, "rgba(127,197,40," + old[16:])
c = c.replace("switch-thumb]{background:#fff", "switch-thumb]{background:var(--on)")
# Clawd's fixed dark greys (composer, code blocks) move to the navy scale.
for old, new in {"#2A2A2A": "#152033", "#3C3C3C": "#22304A", "#505050": "#33445F", "#1F1F1F": "#0D1526"}.items():
    assert old in c, old
    c = c.replace(old, new)

# New chat: a quiet row like the search box, with the lime only on its icon; its key caps go neutral.
rep("background:var(--o)!important;color:var(--on)!important;font-weight:500!important;border:none!important;"
    "box-shadow:0 1px 2px rgba(0,0,0,.25)!important;&:hover{background:var(--o2)!important}&:active{background:var(--o3)!important}"
    "& svg{color:var(--on)!important;stroke:var(--on)!important}&::after{content:\"New chat",
    "background:var(--sb)!important;color:var(--hi)!important;font-weight:500!important;"
    "border:none!important;box-shadow:none!important;&:hover{background:rgba(127,127,127,.14)!important}"
    "&:active{background:rgba(127,127,127,.2)!important}"
    "& svg{color:var(--o4)!important;stroke:var(--o4)!important}&::after{content:\"New chat")

HB = 'a[aria-label="T3 Code home"]'
rep(HB + "{gap:5px;align-items:center;&>span{display:none!important}&::before{content:\"T3 Code\";font-size:14.5px;"
    "font-weight:600;letter-spacing:-.02em;white-space:nowrap}",
    HB + "{gap:5px;align-items:center;&:not([data-sidebar-brand]){&>span{display:none!important}&::before{content:\"T3 Code\";"
    "font-size:14.5px;font-weight:600;letter-spacing:-.02em;white-space:nowrap}")
# A fork with its own wordmark (Blabs) keeps it and gets the same beacon dot.
rep("border-radius:50%;background:var(--bk,var(--mu3))}}",
    "border-radius:50%;background:var(--bk,var(--mu3))}}"
    "&[data-sidebar-brand]::after{content:\"\";width:6px;height:6px;border-radius:50%;background:var(--bk,var(--mu3))}}")
c = c.replace(HB, ':is(' + HB + ',[data-sidebar-brand])')  # stock T3 Code, and Blabs

# Typography: IBM Plex, as on bolalabs.pt, when installed; otherwise Windows 11's Segoe UI Variable and Cascadia.
rep('body{font-family:ui-sans-serif,-apple-system,BlinkMacSystemFont,"Segoe UI",system-ui,sans-serif;',
    'body{font-family:var(--fs);')


def setvars(block, values):
    """Rewrite custom properties inside the first `block{...}` rule, adding the ones it lacks."""
    global c
    i = c.index(block + "{") + len(block) + 1
    j = c.index("}", i)
    props = dict(p.split(":", 1) for p in c[i:j].split(";") if p)
    props.update(values)
    c = c[:i] + ";".join(f"{k}:{v}" for k, v in props.items()) + c[j:]


# BolaLabs palette (bolalabs.pt): night navy and slate, lime accent. Status colours stay apart from the lime.
setvars(":root", {
    "--fs": '"IBM Plex Sans","Segoe UI Variable Text","Segoe UI",ui-sans-serif,system-ui,sans-serif',
    "--fm": '"IBM Plex Mono","Cascadia Code","Cascadia Mono",ui-monospace,Consolas,monospace',
    "--o": "#7FC528", "--o2": "#A3E635", "--o3": "#6BAA1F", "--o4": "#A3E635", "--on": "#0B1222",
    "--ot": "#A3E635", "--om": "#7FC528", "--ob": "color-mix(in srgb,#7FC528 40%,transparent)", "--mc": "#94A3B8",
    "--ro": "color-mix(in srgb,#7FC528 12%,transparent)", "--err": "#F87171", "--warn": "#FBBF24", "--ok": "#34D399",
    "--hi": "#F1F5F9", "--hi2": "#fff", "--mu": "#94A3B8", "--mu2": "#8A97AC", "--mu3": "#8492A9",
    "--seg": "#22304A", "--pop": "#152033", "--off": "#22304A", "--offi": "#64748B", "--dot": "rgba(148,163,184,.11)",
    "--sb": "rgba(148,163,184,.07)", "--sbb": "rgba(148,163,184,.1)", "--sh": "rgba(2,6,23,.55)",
    "--line": "rgba(148,163,184,.1)",
})
setvars(":root:not(.dark)", {
    "--o2": "#8FD13A", "--o3": "#6BAA1F", "--o4": "#3F6212", "--pk": "#3F6212",
    "--ot": "#3F6212", "--om": "#65A30D", "--ob": "color-mix(in srgb,#65A30D 75%,transparent)", "--mc": "#475569",
    "--ro": "color-mix(in srgb,#7FC528 18%,transparent)", "--err": "#B91C1C", "--warn": "#935A07", "--ok": "#047857",
    "--sb": "#fff", "--sbb": "#E6EBF1", "--sh": "rgba(15,23,42,.1)", "--cb": "#E2E8F0",
    "--csh": "0 1px 3px rgba(15,23,42,.05),0 4px 14px rgba(15,23,42,.05)",
    "--hi": "#0F172A", "--hi2": "#0F172A", "--mu": "#475569", "--mu2": "#56657B", "--mu3": "#56657B",
    "--seg": "#fff", "--pop": "#fff", "--off": "#E2E8F0", "--offi": "#94A3B8", "--dot": "rgba(15,23,42,.09)",
    "--line": "rgba(15,23,42,.07)",
})

DARK = dict(
    canvas="#0B1220", chrome="#0D1526", toolbar="#0B1220", toolbarForeground="#CBD5E1", toolbarBorder="#17223A",
    toolbarControl="#131C30", toolbarControlForeground="#CBD5E1", toolbarControlHover="#1A2540", surface="#111A2C",
    surfaceRaised="#152033", surfaceOverlay="#152033", text="#E2E8F0", textMuted="#94A3B8", border="#1E2A40",
    input="#172238", focus="#7FC528", accent="#7FC528", accentForeground="#0B1222", secondary="#1A2540",
    secondaryForeground="#E2E8F0", muted="#101929", mutedForeground="#94A3B8", placeholder="#7D8AA0",
    secondaryLabel="#8492A9", iconMuted="#8492A9", accentSurface="#172338", accentSurfaceForeground="#A3E635",
    messageSurface="#142034", messageForeground="#E2E8F0", messageAction="#7FC528", messageActionForeground="#0B1222",
    messageActionHover="#A3E635", codeBackground="#0D1526", codeForeground="#CBD5E1", sidebar="#0D1526",
    sidebarForeground="#E2E8F0", sidebarMutedForeground="#8492A9", sidebarControlSurface="#141E32",
    sidebarRowHover="#131D31", sidebarRowActive="#19253D", sidebarRowSelected="#19253D", sidebarBorder="#16213A",
    terminalBackground="#0B1220", terminalForeground="#CBD5E1", terminalCursor="#A3E635", terminalSelection="#2B3D1E",
    error="#F87171", warning="#FBBF24", searchMatchBackground="#3A5218", searchMatchForeground="#FFFFFF",
    searchMatchActiveBackground="#7FC528", searchMatchActiveForeground="#0B1222")
LIGHT = dict(
    canvas="#F8FAFC", chrome="#F1F5F9", toolbar="#F8FAFC", toolbarForeground="#334155", toolbarBorder="#E2E8F0",
    toolbarControl="#FFFFFF", toolbarControlForeground="#334155", toolbarControlHover="#EDF1F6", surface="#FFFFFF",
    surfaceRaised="#FFFFFF", surfaceOverlay="#FFFFFF", text="#0F172A", textMuted="#475569", border="#E2E8F0",
    input="#FFFFFF", focus="#4D7C0F", accent="#7FC528", accentForeground="#0B1222", secondary="#EEF2F6",
    secondaryForeground="#1E293B", muted="#F1F5F9", mutedForeground="#475569", placeholder="#64748B",
    secondaryLabel="#56657B", iconMuted="#64748B", accentSurface="#EEF5E3", accentSurfaceForeground="#3F6212",
    messageSurface="#F1F5F9", messageForeground="#0F172A", messageAction="#7FC528", messageActionForeground="#0B1222",
    messageActionHover="#6DB31F", codeBackground="#F1F5F9", codeForeground="#1E293B", sidebar="#F1F5F9",
    sidebarForeground="#1E293B", sidebarMutedForeground="#56657B", sidebarControlSurface="#E8EDF3",
    sidebarRowHover="#E8EDF3", sidebarRowActive="#E2E8F0", sidebarRowSelected="#E2E8F0", sidebarBorder="#E2E8F0",
    terminalBackground="#F1F5F9", terminalForeground="#1E293B", terminalCursor="#4D7C0F", terminalSelection="#D9F0B8",
    error="#B91C1C", warning="#935A07", searchMatchBackground="#D9F0B8", searchMatchForeground="#0F172A",
    searchMatchActiveBackground="#7FC528", searchMatchActiveForeground="#0B1222")
assert set(DARK) == set(t["colors"]) == set(LIGHT) == set(t["variants"]["light"]), "palette keys drifted"
t["colors"], t["variants"]["light"] = DARK, LIGHT
t["canvas"], t["accent"] = DARK["canvas"], DARK["accent"]

# The name sets the theme id (bolalabs). It matches the built-in id in Blabs, which ships this same file.
t["name"] = "BolaLabs"
# Same grey, shorter: rgba(127,127,127,.1) -> #7f7f7f1a. Keeps the CSS under T3's 50,000-character cap.
c = re.sub(r"rgba\(127,127,127,(0?\.\d+)\)", lambda m: "#7f7f7f%02x" % round(float(m[1]) * 255), c)
# Same colour, shorter: transparent -> #0000 (only the keyword, never a class name such as bg-transparent).
c = re.sub(r"(?<![\w-])transparent(?![\w-])", "#0000", c)
# Same colour, shorter: color-mix(in srgb,X N%,#0000) -> rgb(from X r g b/N%) (relative colour; not for currentColor).
c = re.sub(r"color-mix\(in srgb,((?:var\([^()]*\)|#[0-9a-fA-F]+)) (\d+%),#0000\)", r"rgb(from \1 r g b/\2)", c)
# The accent's tints, many near-equal values, snap to three steps held once on :root (--o is only set there):
# rest 9%, hover or chosen 14%, pressed 22%. Shorter, and the same step means the same thing everywhere.
STEPS = {"a1": (range(7, 11), 9), "a2": (range(12, 17), 14), "a3": (range(18, 25), 22)}
def step(m):
    n = int(m[1])
    return next((f"var(--{k})" for k, (r, _) in STEPS.items() if n in r), m[0])
c = re.sub(r"rgb\(from var\(--o\) r g b/(\d+)%\)", step, c)
c = ":root{" + ";".join(f"--{k}:rgb(from var(--o) r g b/{v}%)" for k, (_, v) in STEPS.items()) + "}" + c
# Drop the !important flags the audit found unneeded (scripts/important.py). LABS_IMPORTANT=probe|verify keeps the full
# CSS in the theme and writes the CSS to test against it to media/src/out for `npm run audit`.
import os
import important
mode = os.environ.get("LABS_IMPORTANT")
full, c = c, important.strip(c, important.load(), probe=mode == "probe")
print("css chars before !important trim", len(full))
if mode:
    out = ROOT / "media" / "src" / "out"
    out.mkdir(parents=True, exist_ok=True)
    (out / "important-full.css").write_text(full, encoding="utf-8")
    (out / "important-candidate.css").write_text(c, encoding="utf-8")
    c = full
t["css"] = c
assert len(c) <= 50000 or mode, len(c)
with open(dst, "w", encoding="utf-8") as f:
    json.dump(t, f, ensure_ascii=False, indent=2)
print("css chars", len(c))

# Sibling theme: the BolaLabs palette and type on stock T3 Code, with no layout changes.
p = {k: t[k] for k in ("version", "appearance", "canvas", "accent", "colors", "variants")}
p["name"] = "BolaLabs Palette"
p["css"] = ('body{font-family:"IBM Plex Sans","Segoe UI Variable Text","Segoe UI",ui-sans-serif,system-ui,sans-serif}'
            "::selection{background:color-mix(in srgb,#7FC528 30%,transparent)}"
            # An active project filter is easy to miss on stock T3 (the funnel becomes a small project badge): ring it,
            # and tint the picker's "All projects" row, the way to clear it. Colour only, no layout.
            f"[data-slot=combobox-trigger]{FT}{{box-shadow:inset 0 0 0 1.5px #7FC528;"
            "background:color-mix(in srgb,#7FC528 14%,transparent)}"
            f"body:has({FT}[aria-expanded=true]) [data-slot=combobox-item]:not(:has(button)):has([data-slot=combobox-item-content]>span:first-child)"
            "{background:color-mix(in srgb,#7FC528 14%,transparent);font-weight:600}")
with open(dst.with_name("bolalabs-palette.json"), "w", encoding="utf-8") as f:
    json.dump({"version": p.pop("version"), "name": p.pop("name"), **p}, f, ensure_ascii=False, indent=2)
print("palette written")
