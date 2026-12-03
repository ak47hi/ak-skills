"""Record the fit decisions inside textwrap._wrap_chunks by observing the real stdlib code.

Runs textwrap.wrap() unmodified and uses sys.settrace to record, at the lines that decide
where a line ends, the local variables the code actually holds. Nothing in textwrap is patched.
"""
import json
import sys
import textwrap

TEXT = "The quick brown fox jumps over the lazy dog"
WIDTH = 12
events = []
WATCH = {291: "fit-test", 292: "chunk-added", 296: "line-full-break", 306: "drop-trailing-space",
         310: "cur_line-nonempty", 319: "line-appended", 301: "long-word-check", 339: "return-lines"}


def tracer(frame, event, arg):
    if frame.f_code.co_name != "_wrap_chunks" or "textwrap" not in frame.f_code.co_filename:
        return None

    def local(frame, event, arg):
        if event == "line" and frame.f_lineno in WATCH:
            loc = frame.f_locals
            ev = {"line": frame.f_lineno, "what": WATCH[frame.f_lineno]}
            if "chunks" in loc and loc["chunks"]:
                ev["next_chunk"] = loc["chunks"][-1]
                ev["chunks_left"] = len(loc["chunks"])
            ev["cur_line"] = list(loc.get("cur_line", []))
            ev["cur_len"] = loc.get("cur_len")
            ev["width"] = loc.get("width")
            if loc.get("lines") is not None:
                ev["lines_so_far"] = list(loc["lines"])
            events.append(ev)
        return local
    return local


sys.settrace(tracer)
result = textwrap.wrap(TEXT, width=WIDTH)
sys.settrace(None)

print(json.dumps({
    "call": "textwrap.wrap(TEXT, width=12)",
    "input": TEXT,
    "output": result,
    "textwrap_file": textwrap.__file__,
    "events": events,
}, indent=1))
