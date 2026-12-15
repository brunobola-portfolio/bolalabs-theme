"""Lists the theme's style rules that never matched an element in a coverage run.

    T3_CSS_COVERAGE=1 node capture.mjs     # writes out/css-coverage.json
    python css-coverage.py [n]             # the n longest rules that never matched (default 80)

A nested rule inside a rule that never matched is left out. A rule that never matched is for a state the capture
does not visit, or dead: check it before deleting.
"""
import json
import pathlib
import sys

data = json.loads((pathlib.Path(__file__).parent / "out" / "css-coverage.json").read_text(encoding="utf8"))
never = data["never"]
outer = [r for r in never if not any(p is not r and p["s"] in r["s"] for p in never)]
print(f'{data["rules"]} rules, {data["matched"]} matched an element, {len(never)} never did '
      f'({sum(r["n"] for r in outer)} characters in the outermost ones)')
for r in sorted(outer, key=lambda r: -r["n"])[: int(sys.argv[1]) if len(sys.argv) > 1 else 80]:
    print(f'{r["n"]:6}  {r["s"][:170]}')
