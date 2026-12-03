#!/usr/bin/env python3
"""Collect the values a program prints at each step, for any language: Java, Kotlin, Rust, Go, C#, JS and
the rest. Add a probe line where you want a value, run the program (or its test) through this script, and
it returns every probe in order as JSON. Python 3.8+, standard library only.

A probe is one line on stdout or stderr that starts with `@viz `, then a short step name, then the value:

  Java    System.err.println("@viz parse " + order);
  Kotlin  System.err.println("@viz parse $order")
  Rust    eprintln!("@viz parse {:?}", order);
  Go      fmt.Fprintf(os.Stderr, "@viz parse %+v\\n", order)
  C#      Console.Error.WriteLine($"@viz parse {order}");

A value that is valid JSON is kept as JSON; anything else (a Java toString, a Kotlin data class, a Rust
Debug print) is kept as text. Put the probes in a copy, never in the user's working tree: copy the files to
a harness folder, or `git clone --quiet --local <repo> <tmp>` and edit the clone.

Usage:
  python3 probes.py [--cwd DIR] [--max 200] -- COMMAND [ARG ...]

Examples:
  python3 probes.py --cwd harness -- java OrderTotal.java
  python3 probes.py --cwd harness -- sh -c 'kotlinc Retry.kt -include-runtime -d r.jar && java -jar r.jar'
  python3 probes.py --cwd harness -- sh -c 'rustc -O ring.rs -o ring && ./ring'
  python3 probes.py --cwd clone -- cargo test --quiet -- --nocapture my_test

Prints JSON: {"command": [...], "exit": 0, "probes": [{"n": 1, "step": "parse", "value": ...}],
"stdout": "...", "stderr": "..."} with probe lines removed from stdout and stderr.
"""
import json
import subprocess
import sys

PREFIX = "@viz "


def parse(line):
    rest = line[len(PREFIX):].strip()
    step, _, value = rest.partition(" ")
    value = value.strip()
    try:
        return step, json.loads(value)
    except (json.JSONDecodeError, ValueError):
        return step, value


def main(argv):
    if "--" not in argv or argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0 if len(argv) > 1 and argv[1] in ("-h", "--help") else 2
    i = argv.index("--")
    opts, cmd = argv[1:i], argv[i + 1:]
    cwd = opts[opts.index("--cwd") + 1] if "--cwd" in opts else None
    cap = int(opts[opts.index("--max") + 1]) if "--max" in opts else 200
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, timeout=600)
    except FileNotFoundError:
        print(f"error: command not found: {cmd[0]}", file=sys.stderr)
        return 2
    except subprocess.TimeoutExpired:
        print("error: the command ran for more than 600 seconds", file=sys.stderr)
        return 1
    probes, outs = [], {}
    for name, stream in (("stdout", p.stdout), ("stderr", p.stderr)):
        kept = []
        for line in stream.decode("utf-8", "replace").split("\n"):
            if line.startswith(PREFIX):
                if len(probes) < cap:
                    step, value = parse(line)
                    probes.append({"stream": name, "step": step, "value": value})
            else:
                kept.append(line)
        outs[name] = "\n".join(kept)[:4000]
    # Order: probes on one stream are in order; put every program's probes on stderr to keep one order.
    for k, pr in enumerate(probes, 1):
        pr["n"] = k
    print(json.dumps({"command": cmd, "exit": p.returncode, "probes": probes, "truncated": len(probes) >= cap,
                      "stdout": outs["stdout"], "stderr": outs["stderr"]}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
