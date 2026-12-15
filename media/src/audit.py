"""Finds which !important flags the theme needs, on the DEMO instance, and rebuilds it without the rest.

    npm run audit      # needs T3_DEMO_HOME and T3_DEMO_URL, as capture.mjs does; about 3 minutes a round

Run it after adding or renaming rules in scripts/build.py: a rule the audit has not seen keeps all its flags. First it
tests every rule (probe), then the CSS that ships (verify), until a round finds nothing new.
"""
import os
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
AUDIT = HERE / "out" / "important-audit.json"
WIN = os.name == "nt"


def run(cmd, **env):
    return subprocess.run(cmd, cwd=HERE, env={**os.environ, **env}, check=True, text=True, encoding="utf-8",
                          errors="replace", stdout=subprocess.PIPE).stdout


def theme(mode):
    run([sys.executable, str(ROOT / "scripts" / "build.py")], LABS_IMPORTANT=mode)
    run(["t3.cmd" if WIN else "t3", "theme", "set", "--base-dir", os.environ["T3_DEMO_HOME"], str(ROOT / "bolalabs.json")])


for mode in ("probe", "verify", "verify", "verify"):
    theme(mode)
    AUDIT.unlink(missing_ok=True)
    out = run(["node", "capture.mjs"], T3_IMPORTANT_AUDIT="1", T3_KEEP_USAGE_STILLS="1")
    print(mode, [l for l in out.splitlines() if l.startswith("important audit")])
    out = run([sys.executable, str(ROOT / "scripts" / "important.py"), str(AUDIT)])
    print(" ", out.strip(), flush=True)
    if mode == "verify" and out.strip().endswith(": 0"):
        theme("")
        sys.exit(0)
theme("")
sys.exit("still finding flags after three verify rounds: look at out/important-audit.json")
