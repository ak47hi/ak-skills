#!/usr/bin/env python3
"""Run one Python function on one example input and record what really happens: every call into your code,
its arguments, the line that called it, and what it returned. The output is the data for a code walkthrough,
so no value on the page is made up. Python 3.8+, standard library only.

Usage:
  python3 trace_py.py MODULE:FUNCTION --args '[...]' [--kwargs '{...}'] [--root DIR] [--depth N] [--max 200]

  MODULE:FUNCTION  e.g. shop.cart:checkout (imported with DIR on sys.path; DIR defaults to the current folder)
  --args           JSON list of positional arguments
  --kwargs         JSON object of keyword arguments
  --root           only calls whose file is under this folder are recorded (default: the --path folder)
  --path           folder to put on sys.path before importing (default: current folder)
  --depth          deepest call level to record (default 6)
  --max            most events to record (default 200)
  --watch FILE:A-B also record the local variables each time a line from A to B of FILE runs: the state of a
                   loop, without editing the code (FILE may be a path ending, such as textwrap.py)

Prints JSON on stdout:
  {"call": "...", "input": {...}, "output": ..., "error": null, "events": [
     {"event": "call", "depth": 1, "func": "parse", "file": "shop/cart.py", "line": 12, "from_line": 40, "args": {...}},
     {"event": "return", "depth": 1, "func": "parse", "file": "shop/cart.py", "line": 18, "value": ...}, ...]}
Values are made JSON-safe: objects become {"__type__": "Cart", ...their fields}, long text is cut at 200
characters, lists at 20 items. Running it executes the code: only run code you trust, with inputs that do no harm
(no real payments, no writes to shared systems).
"""
import argparse
import importlib
import json
import os
import sys
import traceback

sys.dont_write_bytecode = True  # leave no __pycache__ in the code being traced

MAX_STR, MAX_ITEMS, MAX_NEST = 200, 20, 4


def safe(v, nest=0):
    if nest > MAX_NEST:
        return "..."
    if v is None or isinstance(v, (bool, int, float)):
        return v
    if isinstance(v, str):
        return v if len(v) <= MAX_STR else v[:MAX_STR] + "..."
    if isinstance(v, bytes):
        return {"__type__": "bytes", "len": len(v), "head": v[:24].hex()}
    if isinstance(v, dict):
        out = {}
        for i, (k, x) in enumerate(v.items()):
            if i >= MAX_ITEMS:
                out["..."] = f"{len(v) - MAX_ITEMS} more"
                break
            out[str(k)] = safe(x, nest + 1)
        return out
    if isinstance(v, (list, tuple, set, frozenset)):
        items = list(v)
        out = [safe(x, nest + 1) for x in items[:MAX_ITEMS]]
        if len(items) > MAX_ITEMS:
            out.append(f"... {len(items) - MAX_ITEMS} more")
        return out
    if hasattr(v, "__dict__") and not callable(v):
        d = {"__type__": type(v).__name__}
        d.update({k: safe(x, nest + 1) for k, x in list(vars(v).items())[:MAX_ITEMS] if not k.startswith("__")})
        return d
    if hasattr(v, "_asdict"):
        return safe(v._asdict(), nest)
    return {"__type__": type(v).__name__, "repr": repr(v)[:MAX_STR]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target")
    ap.add_argument("--args", default="[]")
    ap.add_argument("--kwargs", default="{}")
    ap.add_argument("--path", default=".")
    ap.add_argument("--root", default=None)
    ap.add_argument("--depth", type=int, default=6)
    ap.add_argument("--max", type=int, default=200)
    ap.add_argument("--watch", action="append", default=[])
    a = ap.parse_args()
    path = os.path.abspath(a.path)
    root = os.path.abspath(a.root or path)
    sys.path.insert(0, path)
    mod_name, _, fn_name = a.target.partition(":")
    if not fn_name:
        print("error: target must look like module:function", file=sys.stderr)
        return 2
    try:
        args, kwargs = json.loads(a.args), json.loads(a.kwargs)
    except json.JSONDecodeError as e:
        print(f"error: --args/--kwargs must be JSON: {e}", file=sys.stderr)
        return 2
    mod = importlib.import_module(mod_name)
    fn = mod
    for part in fn_name.split("."):
        fn = getattr(fn, part)
    events, depth = [], [0]
    watches = []
    for w in a.watch:
        fpart, _, rng = w.rpartition(":")
        lo, _, hi = rng.partition("-")
        watches.append((fpart, int(lo), int(hi or lo)))

    def rel(f):
        f = os.path.abspath(f)
        return os.path.relpath(f, root) if f.startswith(root + os.sep) else f

    def watched(f, n):
        return any(f.endswith(wf) and lo <= n <= hi for wf, lo, hi in watches)

    def tracer(frame, event, arg):
        f = frame.f_code.co_filename
        if event == "line" and watches and watched(f, frame.f_lineno) and len(events) < a.max:
            events.append({"event": "line", "depth": depth[0], "func": frame.f_code.co_name, "file": rel(f),
                           "line": frame.f_lineno, "locals": {k: safe(v) for k, v in frame.f_locals.items() if k != "self"}})
            return tracer
        inside = os.path.abspath(f).startswith(root) or any(f.endswith(wf) for wf, _, _ in watches)
        if not inside or frame.f_code.co_name.startswith("<"):
            return tracer
        if event == "call":
            depth[0] += 1
            if depth[0] <= a.depth and len(events) < a.max:
                caller = frame.f_back
                events.append({"event": "call", "depth": depth[0], "func": frame.f_code.co_name, "file": rel(f),
                               "line": frame.f_lineno, "from_line": caller.f_lineno if caller else None,
                               "from_file": rel(caller.f_code.co_filename) if caller else None,
                               "args": {k: safe(frame.f_locals[k]) for k in frame.f_code.co_varnames[:frame.f_code.co_argcount] if k in frame.f_locals}})
            return tracer
        if event == "return":
            if depth[0] <= a.depth and len(events) < a.max:
                events.append({"event": "return", "depth": depth[0], "func": frame.f_code.co_name, "file": rel(f),
                               "line": frame.f_lineno, "value": safe(arg)})
            depth[0] -= 1
        if event == "exception" and len(events) < a.max:
            events.append({"event": "exception", "depth": depth[0], "func": frame.f_code.co_name, "file": rel(f),
                           "line": frame.f_lineno, "error": f"{arg[0].__name__}: {arg[1]}"})
        return tracer

    result, error = None, None
    sys.settrace(tracer)
    try:
        result = fn(*args, **kwargs)
    except Exception as e:  # the walkthrough may well be about the failure
        error = f"{type(e).__name__}: {e}"
        traceback.print_exc(file=sys.stderr)
    finally:
        sys.settrace(None)
    print(json.dumps({"call": a.target, "input": {"args": safe(args), "kwargs": safe(kwargs)}, "output": safe(result),
                      "error": error, "truncated": len(events) >= a.max, "events": events}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
