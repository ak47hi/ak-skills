"""Record lo, hi, mid and the value compared at each pass of binary_search, from a real run."""
import json
import sys

from binary_search import binary_search

FUNC = "binary_search"
events = []


def tracer(frame, event, arg):
    if frame.f_code.co_name != FUNC:
        return None

    def local(frame, event, arg):
        if event == "line":
            loc = frame.f_locals
            events.append({
                "line": frame.f_lineno,
                "lo": loc.get("lo"),
                "hi": loc.get("hi"),
                "mid": loc.get("mid"),
                "value_at_mid": loc["items"][loc["mid"]] if "mid" in loc else None,
            })
        elif event == "return":
            events.append({"return": arg})
        return local

    return local


items = [3, 8, 15, 21, 30, 42, 57]
sys.settrace(tracer)
result = binary_search(items, 30)
sys.settrace(None)

print(json.dumps({"result": result, "events": events}, indent=1))
