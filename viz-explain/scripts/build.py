#!/usr/bin/env python3
"""Build one standalone HTML explainer from a spec. Python 3.8+, standard library only.

Usage:
  python3 build.py SPEC.json [-o OUT.html] [--no-check]

What it does:
  1. Reads the spec. A code file given as {"from": "path/to/file.py", "lines": "40-72"} is read from disk,
     so the page shows the exact source lines with their real line numbers. Add "rev": "<commit>" to read
     the file as it was at that commit (runs `git show`, from the file's own repository).
  2. Runs every rule in check.py and stops on an error (pass --no-check to build anyway while drafting).
  3. Writes one .html file with the runtime, styles and spec inside. It opens from disk, needs no server and
     no build step to view, and works offline (fonts fall back to the system's).

Prints the output path on stdout. Exit 0 on success, 1 on check errors, 2 on bad input.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE.parent / "assets" / "template.html"


WIDTH = 48


def fmt_json(v, indent=0, width=WIDTH, lead=0):
    """JSON laid out the way Prettier would at this width: a value that fits on one line stays on one line.
    Integers keep every digit (a browser's JSON.parse would round anything past 2^53)."""
    flat = json.dumps(v, ensure_ascii=False, separators=(", ", ": "))
    if len(flat) + indent + lead <= width or not isinstance(v, (dict, list)) or not v:
        return flat
    pad, inner = " " * indent, " " * (indent + 2)
    if isinstance(v, dict):
        items = []
        for k, x in v.items():
            key = json.dumps(str(k), ensure_ascii=False) + ": "
            items.append(inner + key + fmt_json(x, indent + 2, width, len(key)).lstrip())
        return "{\n" + ",\n".join(items) + "\n" + pad + "}"
    items = [inner + fmt_json(x, indent + 2, width).lstrip() for x in v]
    return "[\n" + ",\n".join(items) + "\n" + pad + "]"


def _payload(holder, key, lang_key):
    if key in holder and holder[key] is not None and not isinstance(holder[key], str):
        holder[key] = fmt_json(holder[key])
        holder.setdefault(lang_key, "json")


def _read_source(f, base):
    src = Path(f["from"])
    if not src.is_absolute():
        src = (base / src).resolve()
    if f.get("rev"):
        top = subprocess.run(["git", "-C", str(src.parent), "rev-parse", "--show-toplevel"], capture_output=True, text=True)
        if top.returncode != 0:
            raise SystemExit(f"error: {src} is not in a git repository, so rev {f['rev']} cannot be read")
        rel = src.relative_to(Path(top.stdout.strip()).resolve())
        out = subprocess.run(["git", "-C", top.stdout.strip(), "show", f"{f['rev']}:{rel.as_posix()}"], capture_output=True, text=True)
        if out.returncode != 0:
            raise SystemExit(f"error: git show {f['rev']}:{rel} failed: {out.stderr.strip()}")
        text = out.stdout
    else:
        if not src.exists():
            raise SystemExit(f"error: code file {src} does not exist")
        text = src.read_text(encoding="utf-8")
    lines = text.split("\n")
    if text.endswith("\n"):
        lines = lines[:-1]
    a, b = 1, len(lines)
    if f.get("lines"):
        m = re.fullmatch(r"(\d+)-(\d+)", str(f["lines"]))
        if not m:
            raise SystemExit(f'error: code lines "{f["lines"]}" must look like "40-72"')
        a, b = int(m.group(1)), min(int(m.group(2)), len(lines))
    f["start"] = a
    f["text"] = "\n".join(lines[a - 1:b]).expandtabs(4)
    f.setdefault("path", Path(f["from"]).name)
    f.setdefault("lang", Path(f["from"]).suffix.lstrip(".") or Path(f["path"]).suffix.lstrip(".") or "text")


def load_spec(path):
    path = Path(path)
    try:
        spec = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise SystemExit(f"error: {path} is not valid JSON: line {e.lineno} column {e.colno}: {e.msg}")
    base = path.resolve().parent
    if spec.get("base"):
        base = (base / spec["base"]).resolve()
    trace = spec.get("trace") or {}
    _payload(trace, "input", "inputLang")
    _payload(trace, "output", "outputLang")
    for sec in spec.get("sections") or []:
        code = (sec.get("scene") or {}).get("code")
        files = (code.get("files") or [code]) if code else []
        names = [f.get("path") or Path(f.get("from", "")).name for f in files]
        for f in files:  # several excerpts of one file get tabs named by their lines
            if not f.get("path") and f.get("from") and names.count(Path(f["from"]).name) > 1 and f.get("lines"):
                f["path"] = f"{Path(f['from']).name}:{f['lines']}"
        for st in (sec.get("scene") or {}).get("steps") or []:
            if st.get("wire"):
                _payload(st["wire"], "payload", "lang")
        code = (sec.get("scene") or {}).get("code")
        if not code:
            continue
        for f in code.get("files") or [code]:
            if f.get("from"):
                _read_source(f, base)
            elif f.get("text") is not None:
                f.setdefault("start", 1)
                f.setdefault("lang", Path(f.get("path", "")).suffix.lstrip(".") or "text")
    return spec


def render(spec):
    html = TEMPLATE.read_text(encoding="utf-8")
    clean = {k: v for k, v in spec.items() if k not in ("base", "notes")}
    # "</" inside a script block would end it early; "\u003c/" reads the same to JSON.parse.
    data = json.dumps(clean, ensure_ascii=False, separators=(",", ":")).replace("</", "\\u003c/").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    title = re.sub(r"[`*{}]|\|[^}]*", "", str(spec.get("title", "Explainer")))
    title = title.replace("&", "&amp;").replace("<", "&lt;")
    return html.replace("__TITLE__", title, 1).replace("__SPEC__", data, 1)


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0 if len(argv) >= 2 else 2
    path = Path(argv[1])
    out = None
    if "-o" in argv:
        out = Path(argv[argv.index("-o") + 1])
    out = out or path.with_suffix(".html")
    spec = load_spec(path)
    if "--no-check" not in argv:
        sys.path.insert(0, str(HERE))
        from check import check
        rep = check(spec, path)
        for w in rep.warnings:
            print("warning:", w, file=sys.stderr)
        for e in rep.errors:
            print("error:", e, file=sys.stderr)
        if rep.errors:
            print(f"{len(rep.errors)} errors: fix them and build again (or --no-check while drafting)", file=sys.stderr)
            return 1
    out.write_text(render(spec), encoding="utf-8")
    print(out.resolve())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
