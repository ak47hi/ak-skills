#!/usr/bin/env python3
"""Check an explainer spec (JSON) against the viz-explain rules. Python 3.8+, standard library only.

Usage:
  python3 check.py SPEC.json            print every problem, exit 1 if any error
  python3 check.py SPEC.json --json     the same, as JSON on stdout

Errors break a rule the page depends on. Warnings are worth a look but do not fail the build.
Every message says where (section / step) and what to do instead, so a fix needs no other file.
"""
import json
import re
import sys
from pathlib import Path

KINDS = {"code-walkthrough", "topic", "algorithm", "system-flow", "pr-change", "comparison", "incident"}
NODE_KINDS = {"service", "store", "queue", "state", "actor", "external", "plain"}
TINTS = {"active", "window", "good", "bad", "off"}

# Word limits by place: (lead, points, words per point, takeaway). Steps are read while stepping, so they stay short.
LIMITS = {
    "step": (16, 3, 28, 24),
    "block": (20, 5, 40, 40),
}
SCENE_STEPS = (2, 8)
SCENE_STEPS_TRACE = (2, 12)  # a code or algorithm run may take more steps: one per line or pass that matters
PAYLOAD_LINES, PAYLOAD_COLS = 16, 64
LABEL_WORDS, LABEL_CHARS = 4, 28
TOKEN_CHARS = 22
GLOSS_WORDS, GLOSS_SENTENCES = 40, 2
QUESTIONS = (2, 4)
REFERENCES = (1, 5)
MAX_COLS, MAX_ROWS = 6, 6
MAX_NODES = 8
CHART_TONES = {"busy", "backpressured", "record", "accent", "ok", "fail", "state"}
MAX_BUFFER = 8

# Words that sound like an explanation but say nothing. Each maps to what to write instead.
VAGUE = {
    "smooth": "say what the reader would see instead (no gaps, 50 requests a second)",
    "smoothly": "say what keeps going, and what would stop it",
    "seamless": "say what does not break, and why",
    "seamlessly": "say what does not break, and why",
    "leverage": 'say "use", and what for',
    "leverages": 'say "uses", and what for',
    "utilize": 'say "use"',
    "utilizes": 'say "uses"',
    "materialize": "say what is written where (to a table, a file, memory)",
    "robust": "say which failure it survives, and how",
    "efficient": "say what it saves (copies, bytes, round trips) and how many",
    "efficiently": "say what it saves (copies, bytes, round trips) and how many",
    "optimal": "say what it is best at, measured how",
    "various": "name them",
    "etc": 'name them all, or say "such as" and give one',
    "magic": "say what actually happens",
    "magically": "say what actually happens",
    "simply": "cut it, or show the one step",
    "basically": "cut it",
    "obviously": "cut it; if it were obvious the reader would not be here",
    "under the hood": "say which function, thread or process does it",
    "behind the scenes": "say which function, thread or process does it",
    "takes care of": "say what it does",
    "deals with": "say what it does",
}
PLACEHOLDER = re.compile(r"\b(TODO|TBD|FIXME|XXX|lorem ipsum)\b", re.I)
# No question breaks the stepping: retrieval belongs in the optional set at the end.
INTERRUPT = re.compile(r"\b(predict|guess what|what do you think|before you click|pause and)\b", re.I)
TERM = re.compile(r"\{\{([^}|]+)(?:\|([^}]+))?\}\}")
CHIP = re.compile(r"`[^`]*`")


class Report:
    def __init__(self):
        self.errors, self.warnings = [], []

    def err(self, where, msg):
        self.errors.append(f"{where}: {msg}")

    def warn(self, where, msg):
        self.warnings.append(f"{where}: {msg}")


def words(s):
    return len(re.findall(r"[\w'’/.-]+", plain(s)))


def plain(s):
    """Text as the reader sees it: chips kept as one word, term markup reduced to the shown form."""
    s = CHIP.sub("x", str(s or ""))
    s = TERM.sub(lambda m: (m.group(2) or m.group(1)), s)
    return re.sub(r"\*\*|\[([^\]]+)\]\([^)]*\)", lambda m: m.group(1) or "", s)


def prose_problems(r, where, text):
    if not text:
        return
    p = CHIP.sub(" ", str(text)).lower()
    p = TERM.sub(lambda m: (m.group(2) or m.group(1)), p)
    for w, instead in VAGUE.items():
        if re.search(r"\b" + re.escape(w).replace(r"\ ", r"\s+") + r"\b", p):
            r.err(where, f'"{w}" is vague: {instead}. Text: "{text}"')
    if PLACEHOLDER.search(CHIP.sub(" ", str(text))):
        r.err(where, f'placeholder text: "{text}"')
    if "—" in str(text):
        r.warn(where, "an em dash; split the sentence or use a comma")


def check_text(r, where, t, place):
    lead_max, pts_max, pt_words, take_max = LIMITS[place]
    if not t.get("lead"):
        r.err(where, "needs a lead: one sentence that says what happens here")
    elif words(t["lead"]) > lead_max:
        r.err(where, f"lead has {words(t['lead'])} words, at most {lead_max}: \"{t['lead']}\"")
    pts = t.get("points") or []
    if len(pts) > pts_max:
        r.err(where, f"{len(pts)} points, at most {pts_max}; move the rest to another step or block")
    for i, p in enumerate(pts, 1):
        if words(p) > pt_words:
            r.err(where, f"point {i} has {words(p)} words, at most {pt_words}: \"{p}\"")
        if len(CHIP.findall(p)) > 3:
            r.warn(where, f"point {i} has {len(CHIP.findall(p))} code chips; three at most read well")
    if t.get("takeaway") and words(t["takeaway"]) > take_max:
        r.err(where, f"takeaway has {words(t['takeaway'])} words, at most {take_max}")
    for k in ("lead", "takeaway"):
        prose_problems(r, where, t.get(k))
    for p in pts:
        prose_problems(r, where, p)
    for k in ("lead", "takeaway"):
        if t.get(k) and INTERRUPT.search(t[k]):
            r.err(where, "asks the reader to predict or stop; put questions in the optional set at the end")
    for p in pts:
        if INTERRUPT.search(p):
            r.err(where, "asks the reader to predict or stop; put questions in the optional set at the end")


def label_ok(r, where, label, what="label"):
    if not label:
        r.err(where, f"needs a {what}")
        return
    if len(str(label).split()) > LABEL_WORDS:
        r.err(where, f'{what} "{label}" has more than {LABEL_WORDS} words')
    if len(str(label)) > LABEL_CHARS:
        r.err(where, f'{what} "{label}" is {len(str(label))} characters, at most {LABEL_CHARS}; shorten it or move detail to "sub"')
    if re.search(r"[←-⇿➔➡]", str(label)):
        r.err(where, f'{what} "{label}" uses an arrow character; write "to" (the diagram draws arrows)')


def payload_lines(payload):
    text = payload if isinstance(payload, str) else json.dumps(payload, indent=2, ensure_ascii=False)
    return text.split("\n")


def segment_hits_box(p, q, box, pad=6):
    """True if the straight segment p-q passes through the rectangle box (x, y, w, h), grown by pad."""
    x, y, w, h = box
    x0, y0, x1, y1 = x - pad, y - pad, x + w + pad, y + h + pad
    for k in range(1, 40):
        t = k / 40
        px, py = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
        if x0 < px < x1 and y0 < py < y1:
            return True
    return False


def edge_state_ok(r, where, v):
    if v.get("of") is not None and not (isinstance(v["of"], int) and 0 <= v["of"] <= MAX_BUFFER):
        r.err(where, f"of (buffer slots) is a whole number from 0 to {MAX_BUFFER}; draw a few slots that stand for the real number, and say the real number in the text")
    if v.get("buffer") is not None and not (isinstance(v["buffer"], int) and 0 <= v["buffer"] <= (v.get("of") or MAX_BUFFER)):
        r.err(where, "buffer (slots full) is a whole number from 0 to of")
    if v.get("flow") is not None and not (isinstance(v["flow"], (int, float)) and 0 <= v["flow"] <= 1):
        r.err(where, "flow is a rate from 0 (stopped) to 1 (full speed)")


def check_scene(r, sec_where, sc, spec):
    where = f"{sec_where} scene"
    if sc.get("title") and len(plain(sc["title"]).split()) > 7:
        r.err(where, f'title "{sc["title"]}" has more than 7 words')
    nodes = sc.get("nodes") or []
    ids = [n.get("id") for n in nodes]
    # Small examples teach; big ones bury the point. A scene shows the few parts the relationship needs.
    if len(nodes) > MAX_NODES:
        r.err(where, f"{len(nodes)} boxes; a scene shows at most {MAX_NODES}. Keep the parts this relationship needs and name the rest in the text")
    elif len(nodes) > 6:
        r.warn(where, f"{len(nodes)} boxes; 3 to 6 read best. Is every box needed for this relationship?")
    if len(set(ids)) != len(ids):
        r.err(where, "two nodes share an id")
    cells = {}
    for n in nodes:
        nw = f"{where} node {n.get('id')}"
        if not n.get("id"):
            r.err(nw, "needs an id")
        label_ok(r, nw, n.get("label"))
        if n.get("kind") and n["kind"] not in NODE_KINDS:
            r.err(nw, f'kind "{n["kind"]}" is not one of {sorted(NODE_KINDS)}')
        if n.get("sub") and len(str(n["sub"])) > 30:
            r.err(nw, f'sub "{n["sub"]}" is over 30 characters')
        for k in ("busy", "backpressured", "fill", "limit"):
            if n.get(k) is not None and not (isinstance(n[k], (int, float)) and 0 <= n[k] <= 100):
                r.err(nw, f"{k} is a percentage from 0 to 100")
        for k, word in (("busy", "busy"), ("backpressured", "bp")):
            m = re.search(word + r"\s+(\d+)%", str(n.get("sub", "")))
            if m and n.get(k) is not None and int(m.group(1)) != round(n[k]):
                r.err(nw, f'sub says {word} {m.group(1)}% but {k} is {n[k]}; keep the two the same')
        c, rw = n.get("col", 0), n.get("row", 0)
        if not (isinstance(c, int) and isinstance(rw, int)) or c < 0 or rw < 0:
            r.err(nw, "col and row must be whole numbers from 0")
            continue
        if c >= MAX_COLS or rw >= MAX_ROWS:
            r.err(nw, f"col {c}, row {rw}: a diagram has at most {MAX_COLS} columns and {MAX_ROWS} rows, or it will not fit a laptop screen beside the text")
        if (c, rw) in cells:
            r.err(nw, f"sits in the same cell as {cells[(c, rw)]} (col {c}, row {rw})")
        cells[(c, rw)] = n.get("id")
    byid = {n.get("id"): n for n in nodes}
    plain_nodes = [n for n in nodes if n.get("cells") is None]
    if sum(1 for n in plain_nodes) and len({n.get("col", 0) for n in nodes}) >= 5 and sc.get("code"):
        r.warn(where, "5 or more columns beside a code panel is cramped at 1280 px; consider 4")
    # Geometry on the grid: an edge must not run through a box it does not connect.
    def box_of(n):
        return (n.get("col", 0) * 10 + 1, n.get("row", 0) * 10 + 2, 8, 6)

    def centre(n):
        b = box_of(n)
        return (b[0] + b[2] / 2, b[1] + b[3] / 2)

    edges = sc.get("edges") or []
    ekeys = set()
    for e in edges:
        ew = f"{where} edge {e.get('from')} to {e.get('to')}"
        if e.get("from") not in byid or e.get("to") not in byid:
            r.err(ew, "names a node that does not exist")
            continue
        if e.get("label"):
            label_ok(r, ew, e["label"])
        edge_state_ok(r, ew, e)
        ekeys.add(f"{e['from']}>{e['to']}")
        ekeys.add(f"{e['to']}>{e['from']}")
        if e.get("id"):
            ekeys.add(e["id"])
        a, b = byid[e["from"]], byid[e["to"]]
        for n in nodes:
            if n is a or n is b or n.get("hidden"):
                continue
            if segment_hits_box(centre(a), centre(b), box_of(n), pad=0.5):
                r.err(ew, f"runs straight through {n.get('id')}; move one of the three to another row or column")
    # Code files
    files = []
    code = sc.get("code")
    if code:
        files = code.get("files") or [code]
        for f in files:
            fw = f"{where} code {f.get('path') or f.get('id')}"
            if not f.get("path"):
                r.err(fw, "needs a path (shown on the tab)")
            if not f.get("text"):
                r.err(fw, 'has no text; give "from" (a file to read) or "text"')
            elif len(str(f["text"]).split("\n")) > 80:
                r.warn(fw, f'excerpt is {len(str(f["text"]).split(chr(10)))} lines; one function per excerpt (under 80 lines) keeps the marked lines in view')
            if spec.get("kind") in ("code-walkthrough", "pr-change") and not f.get("url"):
                r.warn(fw, "no url: the reader cannot open these lines in the repository (give a blob url pinned to a commit)")
            if f.get("url") and re.search(r"/blob/(main|master|develop)/", f["url"]):
                r.warn(fw, "url points at a branch; pin it to a commit sha so the line numbers stay right")
    fileinfo = {}
    for f in files:
        start = f.get("start", 1)
        n = len(str(f.get("text", "")).split("\n"))
        fileinfo[f.get("id") or f.get("path")] = (start, start + n - 1)
        fileinfo[f.get("path")] = (start, start + n - 1)
    # Estimate the drawn width the way the runtime lays it out, so a too-wide diagram is caught before the browser.
    if plain_nodes:
        cands = [(120, "the minimum box width")]
        for n in plain_nodes:
            cands.append((len(str(n.get("label", ""))) * 7.4 + 32, f'label "{n.get("label")}" of node {n.get("id")}'))
            cands.append((len(str(n.get("sub", ""))) * 7.3 + 32, f'sub "{n.get("sub")}" of node {n.get("id")}'))
        for k, st in enumerate(sc.get("steps") or [], 1):
            for nid, v in (st.get("set") or {}).items():
                if v.get("sub"):
                    cands.append((len(str(v["sub"])) * 7.3 + 32, f'sub "{v["sub"]}" set on {nid} in step {k}'))
        bw, bwhy = max(cands)
        bw = min(bw, 260)
        gcands = [(72, "the minimum gap")]
        for k, st in enumerate(sc.get("steps") or [], 1):
            for m in st.get("move") or []:
                gcands.append((len(str(m.get("label", ""))) * 7.3 + 42, f'record label "{m.get("label")}" in step {k}'))
        for e in edges:
            if e.get("label"):
                gcands.append((len(str(e["label"])) * 6.4 + 32, f'edge label "{e["label"]}"'))
        for e in edges:
            slots = max([e.get("of") or 0] + [((st.get("edges") or {}).get(f'{e["from"]}>{e["to"]}') or {}).get("of") or 0 for st in sc.get("steps") or []])
            if slots:
                gcands.append((slots * 11 + 40, f'{slots} buffer slots on {e["from"]}>{e["to"]}'))
        gap, gwhy = max(gcands)
        cols = sorted({n.get("col", 0) for n in nodes})
        colw = {}
        for n in nodes:
            c = n.get("col", 0)
            if n.get("cells") is not None:
                variants = [n["cells"]] + [((st.get("set") or {}).get(n.get("id")) or {}).get("cells") for st in sc.get("steps") or []]
                rowsets = [(v if v and isinstance(v[0], list) else [v]) for v in variants if v is not None]
                cw = max([44] + [len(str(x)) * 7.8 + 16 for rs in rowsets for row in rs for x in row])
                colw[c] = max(colw.get(c, 0), cw * max([1] + [len(row) for rs in rowsets for row in rs]))
            else:
                colw[c] = max(colw.get(c, 0), bw)
        ncols = max(cols) + 1 if cols else 0
        width = sum(colw.get(c, bw) for c in range(ncols)) + (ncols - 1) * gap + 48
        if width > 810:
            r.err(where, f"the diagram comes out about {int(width)} px wide over {ncols} columns; it must fit 800 px beside the step text on a 1280 px screen. Every box is {int(bw)} px wide, set by {bwhy}; every gap is {int(gap)} px, set by {gwhy}; tables are as wide as their cells. Stack boxes in rows instead of columns, or shorten those texts")
    steps = sc.get("steps") or []
    lo, hi = SCENE_STEPS_TRACE if spec.get("kind") in ("code-walkthrough", "algorithm", "pr-change") else SCENE_STEPS
    if not (lo <= len(steps) <= hi):
        r.err(where, f"{len(steps)} steps; a scene shows one relationship in {lo} to {hi} steps. Split it into two scenes")
    for i, s in enumerate(steps, 1):
        sw = f"{where} step {i}"
        check_text(r, sw, s, "step")
        for fid in s.get("focus") or []:
            if fid not in byid:
                r.err(sw, f'focus names "{fid}", which is not a node')
        for d in s.get("dim") or []:
            if d not in byid:
                r.err(sw, f'dim names "{d}", which is not a node')
        for m in s.get("move") or []:
            key = m.get("edge") or f"{m.get('from')}>{m.get('to')}"
            if key not in ekeys:
                r.err(sw, f'moves along "{key}", which is not an edge; add the edge first')
            if not m.get("label"):
                r.err(sw, "a moving record needs a label with a real value, such as `u-1307` or `3 rows`")
            elif len(str(m["label"])) > TOKEN_CHARS:
                r.err(sw, f'record label "{m["label"]}" is over {TOKEN_CHARS} characters')
        for nid, v in (s.get("set") or {}).items():
            if nid not in byid:
                r.err(sw, f'set names "{nid}", which is not a node')
                continue
            if v.get("sub") and len(str(v["sub"])) > 30:
                r.err(sw, f'sub for {nid} is over 30 characters')
            for cell, tone in (v.get("tint") or {}).items():
                if tone not in TINTS and tone != "":
                    r.err(sw, f'tint "{tone}" is not one of {sorted(TINTS)}')
            for pname, idx in (v.get("pointers") or {}).items():
                if idx is not None and not isinstance(idx, int):
                    r.err(sw, f'pointer "{pname}" must be a cell index (a whole number) or null')
                elif idx is not None and byid[nid].get("cells") and not isinstance(byid[nid]["cells"][0], list) and not (0 <= idx < len(byid[nid]["cells"])):
                    r.err(sw, f'pointer "{pname}" points at cell {idx}, outside the table')
            for k in ("busy", "backpressured", "fill"):
                if v.get(k) is not None and not (isinstance(v[k], (int, float)) and 0 <= v[k] <= 100):
                    r.err(sw, f"{k} for {nid} is a percentage from 0 to 100")
            for k, word in (("busy", "busy"), ("backpressured", "bp")):
                m = re.search(word + r"\s+(\d+)%", str(v.get("sub", "")))
                if m and v.get(k) is not None and int(m.group(1)) != round(v[k]):
                    r.err(sw, f'{nid}: sub says {word} {m.group(1)}% but {k} is {v[k]}; keep the two the same')
            if v.get("status") not in (None, "", "failed", "done"):
                r.err(sw, 'status is "failed", "done" or ""')
        for key, v in (s.get("edges") or {}).items():
            if key not in ekeys:
                r.err(sw, f'edges names "{key}", which is not an edge (write it as "from>to")')
            else:
                edge_state_ok(r, f"{sw} edge {key}", v)
        w = s.get("wire")
        if not w:
            r.err(sw, "needs a wire: what moves, its form, what carries it, and the payload (when nothing moves, say what sits where)")
        else:
            for k in ("moving", "form", "carriedBy"):
                if not w.get(k):
                    r.err(sw, f"wire needs {k}")
                else:
                    prose_problems(r, sw + " wire", w[k])
            for k in ("from", "to"):
                if w.get(k) and w[k] not in byid:
                    r.err(sw, f'wire {k} "{w[k]}" is not a node')
            if "payload" not in w:
                r.err(sw, "wire needs a payload: the real example data at this step")
            else:
                lines = payload_lines(w["payload"])
                if len(lines) > PAYLOAD_LINES:
                    r.err(sw, f"payload has {len(lines)} lines, at most {PAYLOAD_LINES}; show the fields that matter and write \"...\": 3 more")
                long = [l for l in lines if len(l) > PAYLOAD_COLS]
                if long:
                    r.err(sw, f"payload line is {len(long[0])} characters, at most {PAYLOAD_COLS}: {long[0][:70]}")
        c = s.get("code")
        if c:
            key = c.get("file") or (files[0].get("id") or files[0].get("path") if files else None)
            if not files:
                r.err(sw, "names code lines but the scene has no code panel")
            elif key not in fileinfo:
                r.err(sw, f'code file "{key}" is not in the scene\'s code')
            elif c.get("lines"):
                parts = [re.fullmatch(r"(\d+)(?:-(\d+))?", x.strip()) for x in str(c["lines"]).split(",")]
                if not all(parts):
                    r.err(sw, f'lines "{c["lines"]}" must look like "12", "12-18" or "12-13,16-18"')
                else:
                    first, last = fileinfo[key]
                    for m in parts:
                        a, b = int(m.group(1)), int(m.group(2) or m.group(1))
                        if a > b or a < first or b > last:
                            r.err(sw, f"lines {a}-{b} are outside the excerpt shown ({first}-{last})")
        elif files and spec.get("kind") in ("code-walkthrough", "pr-change"):
            r.warn(sw, "no code lines: a walkthrough step should point at the line that runs")
    ch = sc.get("chart")
    if ch:
        series = ch.get("series") or []
        if not ch.get("title"):
            r.err(where + " chart", "needs a title, such as \"Busy time of enrich\"")
        if not 1 <= len(series) <= 3:
            r.err(where + " chart", "shows 1 to 3 series; more cannot be told apart in 320 px")
        for k, se in enumerate(series, 1):
            vals = se.get("values") or []
            if len(vals) != len(steps):
                r.err(where + " chart", f"series {k} has {len(vals)} values; give one per step ({len(steps)})")
            if any(not isinstance(v, (int, float)) for v in vals):
                r.err(where + " chart", f"series {k} values must be numbers")
            if se.get("tone") and se["tone"] not in CHART_TONES and not re.fullmatch(r"#[0-9a-fA-F]{3,8}", str(se["tone"])):
                r.err(where + " chart", f'series {k} tone is one of {sorted(CHART_TONES)} or a hex colour')
            if not se.get("name"):
                r.err(where + " chart", f"series {k} needs a short name")
    if spec.get("kind") in ("code-walkthrough", "pr-change") and files and steps:
        if not any(s.get("code") for s in steps):
            r.err(where, "a walkthrough scene highlights the code each step runs; give steps a code.lines")


def check_terms(r, spec):
    gloss = spec.get("glossary") or {}
    keys = {k.lower(): k for k in gloss}
    used = set()
    for k, v in gloss.items():
        if len(str(v).split()) > GLOSS_WORDS:
            r.err(f"glossary {k}", f"{len(str(v).split())} words, at most {GLOSS_WORDS}")
        if len(re.findall(r"[.!?](\s|$)", str(v))) > GLOSS_SENTENCES:
            r.err(f"glossary {k}", f"more than {GLOSS_SENTENCES} sentences")
        prose_problems(r, f"glossary {k}", v)
    # Every text a reader sees, in reading order, per section.
    for si, sec in enumerate(spec.get("sections") or [], 1):
        where = f"section {si} ({sec.get('title', '')})"
        texts = []
        for b in sec.get("blocks") or []:
            texts += [b.get("lead")] + list(b.get("points") or []) + [b.get("takeaway")]
        for s in ((sec.get("scene") or {}).get("steps") or []):
            texts += [s.get("lead")] + list(s.get("points") or []) + [s.get("takeaway")]
            w = s.get("wire") or {}
            texts += [w.get("moving"), w.get("form"), w.get("carriedBy")]
        marked = set()
        for t in texts:
            if not t:
                continue
            for c in CHIP.findall(str(t)):
                if "{{" in c:
                    r.err(where, f'{c} puts a term inside a code chip, where it shows as raw text; take the backticks off: {c.strip("`")}')
            for m in TERM.finditer(str(t)):
                key = m.group(1).strip().lower()
                if key not in keys:
                    r.err(where, f'{{{{{m.group(1)}}}}} is marked but the glossary has no "{m.group(1)}"')
                else:
                    used.add(keys[key])
            # A glossary term met unmarked before it is marked in this section leaves the reader without its box.
            for low, k in keys.items():
                if low in marked:
                    continue
                # Only the words before this text's own mark of the term count as an unmarked first use.
                first = next((m.start() for m in TERM.finditer(str(t)) if m.group(1).strip().lower() == low), len(str(t)))
                bare = TERM.sub(" ", CHIP.sub(" ", str(t)[:first]))
                if re.search(r"\b" + re.escape(low) + r"(s|es)?\b", bare, re.I):
                    r.warn(where, f'uses "{k}" before marking it; write {{{{{k}}}}} on its first use in this section')
                    marked.add(low)
            for m in TERM.finditer(str(t)):
                marked.add(m.group(1).strip().lower())
    for k in gloss:
        if k not in used:
            r.err(f"glossary {k}", "is never marked on the page; mark it with {{" + k + "}} where it first appears, or drop it")
    return used


def check(spec):
    r = Report()
    if spec.get("kind") not in KINDS:
        r.err("spec", f'kind must be one of {sorted(KINDS)}')
    if not spec.get("title"):
        r.err("spec", "needs a title")
    elif words(spec["title"]) > 12:
        r.err("spec", "title over 12 words")
    if not spec.get("summary"):
        r.err("spec", "needs a summary: one sentence on what the reader will understand")
    else:
        prose_problems(r, "summary", spec["summary"])
    if spec.get("kind") in ("code-walkthrough", "algorithm", "pr-change"):
        t = spec.get("trace") or {}
        if t.get("input") is None or t.get("output") is None:
            r.err("trace", "a walkthrough shows the one example input and the final output: give trace.input and trace.output")
    PROSE = {"lead", "points", "takeaway", "text", "payload", "from", "summary"}

    def walk(v, path):  # placeholders in fields the prose check does not read (urls, labels, sources)
        if isinstance(v, dict):
            for k, x in v.items():
                if k not in PROSE and not path.endswith("trace"):
                    walk(x, f"{path}.{k}")
        elif isinstance(v, list):
            for i, x in enumerate(v):
                walk(x, f"{path}[{i}]")
        elif isinstance(v, str) and "TODO" in v:
            r.err(path.lstrip("."), f'still a placeholder: "{v[:60]}"')
    walk({k: v for k, v in spec.items() if k != "notes"}, "")
    secs = spec.get("sections") or []
    if not secs:
        r.err("spec", "needs at least one section")
    sec_ids = set()
    for si, sec in enumerate(secs, 1):
        where = f"section {si} ({sec.get('title', '')})"
        if not sec.get("title"):
            r.err(where, "needs a title that names the topic the way a reader would search for it")
        elif words(sec["title"]) > 10:
            r.err(where, "title over 10 words")
        sid = sec.get("id") or re.sub(r"[^a-z0-9]+", "-", str(sec.get("title", "")).lower()).strip("-")
        if sid in sec_ids:
            r.err(where, f'id "{sid}" is used twice')
        if sid in {"references", "check-yourself", "terms"}:
            r.err(where, f'id "{sid}" is taken by the page itself')
        sec_ids.add(sid)
        blocks = sec.get("blocks") or []
        labels = []
        for bi, b in enumerate(blocks, 1):
            bw = f"{where} block {bi}"
            check_text(r, bw, b, "block")
            if len(blocks) > 1:
                lab = b.get("label")
                if not lab or not (2 <= len(str(lab).split()) <= 4):
                    r.err(bw, f'a section with two or more blocks shows a reading path: give each block a "label" of 2 to 4 words (this one: "{lab}", {len(str(lab).split()) if lab else 0} words)')
                labels.append(str(lab).lower())
        if len(labels) != len(set(labels)):
            r.err(where, "two blocks share a label")
        if not blocks and not sec.get("scene"):
            r.err(where, "has neither blocks nor a scene")
        if sec.get("scene"):
            check_scene(r, where, sec["scene"], spec)
    if spec.get("kind") == "comparison":
        scenes = [s["scene"] for s in secs if s.get("scene")]
        if len(scenes) >= 2:
            def layout(sc):
                return sorted((n.get("id"), n.get("col", 0), n.get("row", 0)) for n in sc.get("nodes") or [])
            first = scenes[0]
            for k, sc in enumerate(scenes[1:], 2):
                if layout(sc) != layout(first):
                    r.err(f"comparison scene {k}", "has different boxes or places than scene 1; the options are compared on the same picture, so use the same node ids, cols and rows")
                if len(sc.get("steps") or []) != len(first.get("steps") or []):
                    r.err(f"comparison scene {k}", f"has {len(sc.get('steps') or [])} steps and scene 1 has {len(first.get('steps') or [])}; step k of each option shows the same moment")
    used = check_terms(r, spec)
    if not spec.get("glossary"):
        r.warn("glossary", "empty: mark the terms a newcomer may not know with {{term}} and explain each in one or two sentences")
    qs = spec.get("questions") or []
    lo, hi = QUESTIONS
    if not (lo <= len(qs) <= hi):
        r.err("questions", f"{len(qs)} questions; end with {lo} to {hi} that apply the idea to a new case (diagnose, choose, what changes if)")
    for i, q in enumerate(qs, 1):
        if not q.get("q") or not q.get("a"):
            r.err(f"question {i}", "needs q and a")
        elif re.match(r"\s*(what is|define|what does .* stand for)\b", q["q"], re.I):
            r.warn(f"question {i}", "asks for recall; ask the reader to apply the idea to a new case instead")
    refs = spec.get("references") or []
    lo, hi = REFERENCES
    need_refs = spec.get("kind") not in ("code-walkthrough", "pr-change", "incident")
    if (need_refs and len(refs) < lo) or len(refs) > hi:
        r.err("references", f"{len(refs)} references; list {lo if need_refs else 0} to {hi}, the main official docs only")
    allowed = [s.rstrip("/") for s in (spec.get("sources") or [])]
    for i, ref in enumerate(refs, 1):
        url = str(ref.get("url", ""))
        if not url.startswith("https://"):
            r.err(f"reference {i}", "must be an https link")
        if allowed and not any(url.startswith(a) for a in allowed):
            r.err(f"reference {i}", f"{url} is not under the official docs listed in sources")
        if re.search(r"medium\.com|dev\.to|stackoverflow\.com|towardsdatascience|geeksforgeeks|w3schools|tutorialspoint|blogspot", url):
            r.err(f"reference {i}", f"{url} is a blog or tutorial; cite the official docs")
    if refs and not allowed:
        r.warn("sources", "list the official docs prefixes in sources so references can be checked against them")
    for i, s in enumerate(secs, 1):
        for b in s.get("blocks") or []:
            src = b.get("source")
            if src and allowed and not any(str(src.get("url", src)).startswith(a) for a in allowed):
                r.err(f"section {i}", f"source {src} is not under the official docs in sources")
    # Accessibility of the whole: a page with no scene is just text.
    if not any(s.get("scene") for s in secs):
        r.err("spec", "no section has a scene; an explainer shows the idea moving, at least once")
    return r


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0 if len(argv) >= 2 else 2
    path = Path(argv[1])
    sys.path.insert(0, str(Path(__file__).parent))
    from build import load_spec  # resolves code "from" files, so line numbers are checked against the real file
    spec = load_spec(path)
    rep = check(spec)
    if "--json" in argv:
        print(json.dumps({"errors": rep.errors, "warnings": rep.warnings}, indent=2))
    else:
        for w in rep.warnings:
            print("warning:", w)
        for e in rep.errors:
            print("error:", e)
        print(f"{len(rep.errors)} errors, {len(rep.warnings)} warnings")
    return 1 if rep.errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
