"""Drop the !important flags the theme does not need.

T3 Code adopts the theme as an unlayered sheet after its own CSS, and Tailwind sits in @layer, so a theme rule already
wins over the utilities without !important. The flag only matters against inline styles, T3's few unlayered rules and
other theme rules. Which declarations need it is measured, not guessed: `npm run audit` in media/src compares, in every
state the capture visits, the computed style of each element under the full CSS and under the stripped CSS, and writes
scripts/important-keep.json. A rule the audit never saw on screen keeps all its flags.
"""
import json
import pathlib
import re

KEEP_FILE = pathlib.Path(__file__).with_name("important-keep.json")
FLAG = re.compile(r"\s*!\s*important\s*$", re.I)


def _match(css, i, open_ch, close_ch):
    """Index of the bracket that closes css[i], skipping strings and parentheses."""
    depth, q = 0, None
    while i < len(css):
        ch = css[i]
        if q:
            if ch == "\\":
                i += 1
            elif ch == q:
                q = None
        elif ch in "\"'":
            q = ch
        elif ch == open_ch:
            depth += 1
        elif ch == close_ch:
            depth -= 1
            if depth == 0:
                return i
        i += 1
    raise ValueError("unbalanced css at %d" % i)


def rules(css):
    """Style rules in CSSOM order (depth first, at-rules transparent, @keyframes skipped).

    Each is {"path": "sel > nested sel", "decls": [(prop, start, end, important)]}; start/end span the declaration."""
    out = []

    def block(lo, hi, path, owner):
        seg, i, paren, q = lo, lo, 0, None
        while i < hi:
            ch = css[i]
            if q:
                if ch == "\\":
                    i += 1
                elif ch == q:
                    q = None
            elif ch in "\"'":
                q = ch
            elif ch == "(":
                paren += 1
            elif ch == ")":
                paren -= 1
            elif paren == 0 and ch == ";":
                decl(seg, i, owner)
                seg = i + 1
            elif paren == 0 and ch == "{":
                end = _match(css, i, "{", "}")
                prelude = css[seg:i].strip()
                if prelude.startswith("@keyframes"):
                    pass
                elif prelude.startswith("@"):
                    block(i + 1, end, path, owner)
                else:
                    rule = {"path": " > ".join(path + [prelude]), "decls": []}
                    out.append(rule)
                    block(i + 1, end, path + [prelude], rule)
                seg = i = end + 1
                continue
            i += 1
        decl(seg, hi, owner)

    def decl(lo, hi, owner):
        text = css[lo:hi]
        if owner is None or ":" not in text or not text.strip():
            return
        prop = text.split(":", 1)[0].strip().lower()
        owner["decls"].append((prop, lo, hi, bool(FLAG.search(text))))

    block(0, len(css), [], None)
    return out


ALIASES = {"inset": {"top", "right", "bottom", "left"}, "font": {"line-height"},
           "place-items": {"align-items", "justify-items"}, "place-content": {"align-content", "justify-content"},
           "place-self": {"align-self", "justify-self"}, "flex-flow": {"flex-direction", "flex-wrap"}}


def covers(prop, longhand):
    """Whether the declared property `prop` sets the computed longhand `longhand`."""
    p, l = prop.removeprefix("-webkit-"), longhand.removeprefix("-webkit-")
    if p == l or l.startswith(p + "-") or longhand in ALIASES.get(p, ()):
        return True
    return not p.startswith("--") and set(p.split("-")) <= set(l.split("-"))


def strip(css, keep, probe=False):
    """The css without the flags `keep` does not hold. keep: {path: {"seen": bool, "keep": [props]}}.

    probe strips every rule, seen or not, so the audit can test them all."""
    cut = []
    for r in rules(css):
        k = keep.get(r["path"])
        if not probe and not (k and k.get("seen")):
            continue
        kept = set(k["keep"]) if k else set()
        for prop, lo, hi, imp in r["decls"]:
            if imp and prop not in kept:
                m = FLAG.search(css, lo, hi)
                cut.append((m.start(), m.end()))
    for a, b in sorted(cut, reverse=True):
        css = css[:a] + css[b:]
    return css


def load():
    return json.loads(KEEP_FILE.read_text(encoding="utf-8")) if KEEP_FILE.exists() else {}


def merge(css, audit):
    """Fold an audit run (indices into rules(css)) into important-keep.json; returns the number of new keeps."""
    rs = rules(css)
    if audit["total"] != len(rs):
        raise SystemExit("audit saw %d style rules, the source has %d: rebuild with LABS_IMPORTANT=probe and rerun"
                         % (audit["total"], len(rs)))
    keep, new = load(), 0
    for i in audit["seen"]:
        keep.setdefault(rs[i]["path"], {"seen": True, "keep": []})["seen"] = True
    for i, longhands in audit["keep"].items():
        r = rs[int(i)]
        entry = keep.setdefault(r["path"], {"seen": True, "keep": []})
        for lh in longhands:
            props = [p for p, _, _, imp in r["decls"] if imp and covers(p, lh)]
            if not props:  # cannot tell which declaration sets it: keep the whole rule's flags
                print("  no declaration for", lh, "in", r["path"][:90])
                props = [p for p, _, _, imp in r["decls"] if imp]
            for p in props:
                if p not in entry["keep"]:
                    entry["keep"].append(p)
                    new += 1
    KEEP_FILE.write_text(json.dumps(dict(sorted(keep.items())), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return new


if __name__ == "__main__":  # python scripts/important.py media/src/out/important-audit.json
    import sys
    root = pathlib.Path(__file__).resolve().parent.parent
    full = (root / "media/src/out/important-full.css").read_text(encoding="utf-8")
    n = merge(full, json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")))
    print("new flags kept:", n)
