#!/usr/bin/env python3
"""Run a Bash script on one example input and record every command it runs, with its variables already
expanded, its line number and the function it is in. Uses Bash's own trace (`bash -x`), so the script is
not edited. Python 3.8+, standard library only. Works with the Bash 3.2 that macOS ships.

Usage:
  python3 trace_bash.py SCRIPT [ARG ...] [--cwd DIR] [--env NAME=VALUE ...] [--stdin FILE] [--max 300]
                       [--watch NAME,NAME]

Prints JSON on stdout:
  {"script": "...", "args": [...], "exit": 0, "stdout": "...", "stderr": "...", "truncated": false,
   "events": [{"line": 12, "func": "rotate", "depth": 1, "command": "keep=3"}, ...]}

With --watch i,keep each event also carries "vars": the values of those variables just before the
command ran (the trace shows `(( i >= 1 ))`, not what i is).

`depth` is how deep the command is nested (1 for the script itself, more inside $(...) and subshells).
`command` is the command as Bash ran it: `cp app.log app.log.1`, not `cp "$log" "$log.1"`. A line from the
script that never shows up did not run.

Running it executes the script: read it first, and run it in a throwaway folder (--cwd) on files made for
the example, never on real data.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile

MARK = "@VIZ@"
VARS = "@VIZV@"
EVENT = re.compile(r"^(\++)" + re.escape(MARK) + r"(\d+)@([^@]*)@ ?(.*)$")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script")
    ap.add_argument("args", nargs="*")
    ap.add_argument("--cwd", default=None)
    ap.add_argument("--env", action="append", default=[])
    ap.add_argument("--stdin", default=None)
    ap.add_argument("--max", type=int, default=300)
    ap.add_argument("--bash", default="bash")
    ap.add_argument("--watch", default="")
    a = ap.parse_args()
    script = os.path.abspath(a.script)
    if not os.path.exists(script):
        print(f"error: no such script {script}", file=sys.stderr)
        return 2
    env = dict(os.environ)
    for kv in a.env:
        k, _, v = kv.partition("=")
        env[k] = v
    # The trace goes to its own file descriptor, so the script's own stderr stays separate.
    env["PS4"] = "+" + MARK + "${LINENO}@${FUNCNAME[0]:-main}@ "
    with tempfile.NamedTemporaryFile("w+", suffix=".trace", delete=False) as tf:
        trace_path = tf.name
    names = [n for n in a.watch.split(",") if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", n)]
    watch = ""
    if names:  # a DEBUG trap prints the watched variables before every command, safely under `set -u`
        fields = "|".join(f"{n}=${{{n}-}}" for n in names)
        watch = f"set -T; trap 'echo \"{VARS}${{LINENO}}@{fields}\" >&2' DEBUG; "
    runner = f'exec 9>"{trace_path}"; BASH_XTRACEFD=9; {watch}set -x; source "$0" "$@"'
    stdin = open(a.stdin, "rb") if a.stdin else subprocess.DEVNULL
    try:
        p = subprocess.run([a.bash, "-c", runner, script] + a.args, cwd=a.cwd, env=env, stdin=stdin,
                           capture_output=True, timeout=120)
    except subprocess.TimeoutExpired:
        print("error: the script ran for more than 120 seconds", file=sys.stderr)
        return 1
    finally:
        if a.stdin:
            stdin.close()
    raw = open(trace_path, encoding="utf-8", errors="replace").read()
    os.unlink(trace_path)
    if not raw.strip():
        # Bash 3.2 ignores BASH_XTRACEFD: the trace then arrives mixed into stderr.
        raw = p.stderr.decode("utf-8", "replace")
        err = "\n".join(l for l in raw.split("\n") if MARK not in l)
    else:
        err = p.stderr.decode("utf-8", "replace")
    events, pending = [], {}
    err = "\n".join(l for l in err.split("\n") if not l.startswith(VARS))
    for line in raw.split("\n"):
        m = EVENT.match(line)
        if not m:
            continue
        depth, lineno, func, cmd = len(m.group(1)), int(m.group(2)), m.group(3), m.group(4)
        if VARS in cmd:  # the DEBUG trap's own echo: it carries the watched values for the next command
            fields = cmd.split(VARS, 1)[1].partition("@")[2].rstrip("'\"")
            pending = dict(f.split("=", 1) for f in fields.split("|") if "=" in f)
            continue
        if lineno == 0 or (cmd.startswith("source ") and not events):
            continue  # the runner's own `source`
        depth = max(1, depth - 1)
        if len(events) >= a.max:
            break
        ev = {"line": lineno, "func": func, "depth": depth, "command": cmd[:300]}
        if names:
            ev["vars"] = dict(pending)
        events.append(ev)
    out = {"script": os.path.basename(script), "args": a.args, "exit": p.returncode,
           "stdout": p.stdout.decode("utf-8", "replace")[:4000], "stderr": err[:2000],
           "truncated": len(events) >= a.max, "events": events}
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
