---
name: viz-explain
description: "Builds a standalone, animated HTML explainer page (one file, opens anywhere, no build to view) that teaches by stepping through a diagram with real example data. Use it to walk one concrete input through real code (a pull request, a function, a service or request flow) with a call-flow diagram, the exact source lines with links, the data at each step as JSON, and the final output; to explain a topic, new or familiar, concrete-first; or to show an algorithm on one input, a request crossing services, a before-and-after of a change, a side-by-side comparison, or an incident timeline. Triggers: \"explain this PR visually\", \"walk me through this function with an example\", \"trace this request through the code\", \"visualize how X works\", \"animated explainer\", \"step-through diagram\", \"teach me X with a diagram\", \"make an interactive explainer page\". Do NOT use for static architecture diagrams (Mermaid, PlantUML), slide decks, dashboards of live data, or plain written docs with no step-through picture."
license: MIT
compatibility: "Needs Python 3.8+ (standard library only). Optional: Node 18+ with Playwright for the browser check."
---

# viz-explain

Turn code or a topic into one self-contained HTML page: a diagram the reader steps through, each step with
short text beside it, the data on the wire, and (for code) the exact lines that run. You write a JSON spec;
the bundled scripts check it against the teaching rules and build the page. Do not hand-write HTML, CSS or
JavaScript: the runtime in `assets/template.html` already draws everything, and the checks only understand
the spec.

All paths below are relative to this skill's folder. Run scripts with `python3 scripts/<name>.py --help` to
see their options.

## Workflow

1. **Pick the kind.** `code-walkthrough` (one input through real code), `pr-change` (a pull request: the
   old path, then the new one), `topic`, `algorithm`, `system-flow`, `comparison` or `incident` (a postmortem, or any live system
   slowing down or backing up). If the ask
   fits two, pick the one whose step is the thing the reader came to see. Read `references/kinds.md` for
   the chosen kind only: what one step is, what to gather, and the section plan.
2. **Gather real facts before writing.**
   - Code: read the code path end to end. Pick one small, realistic input. Run it and record the values
     (`python3 scripts/trace_py.py module:function --args '[...]' --path <folder to import from>` for Python, plus
     `--watch file.py:40-62` for the variables inside a loop; `scripts/trace_bash.py` for Bash;
     `scripts/probes.py` with `@viz` probe lines for Java, Kotlin, Rust, Go and the rest: see
     `references/kinds.md`, "Getting real data"). A value computed by code from observed values counts as
     observed. A value you could not observe is marked
     `"illustrative": true` on its wire, never passed off as real.
   - Topics: take facts and numbers from the official docs only, and list their prefixes in `sources`.
3. **Scaffold.** `python3 scripts/new.py KIND OUT.json --title "..."` writes a spec with every field in
   place. Point code files at the real source with `"from"` (and `"rev"` for a commit); the build copies
   the exact lines, so never retype code.
4. **Write the spec.** The format is in `references/spec.md`. The rules for the words and the pictures
   are in `references/writing.md`; read it once per page, it is short. The worked examples in `examples/`
   pass every check; copy the shape of the one nearest your kind: `code-walkthrough/` (real code, real
   trace), `topic/`, `algorithm/` (a table with pointers, the code beside it), `system-flow/` (no system to
   run, so every value is marked illustrative), `incident/` (a bottleneck turning red and backpressure
   spreading upstream, with flowing records, filling buffers and a chart), `pr-change/` (one input on the
   base code, then the head code), and one walkthrough each for `java-`, `kotlin-`, `rust-` and
   `bash-walkthrough/` (values from `probes.py` and `trace_bash.py`).
5. **Check and build until clean.**
   `python3 scripts/build.py OUT.json -o OUT.html`
   It runs every rule first and prints each problem with what to write instead. Fix them all and run it
   again until it exits 0; a refused build leaves the old HTML in place, so never check or deliver after a
   failed build. Never loosen a rule to get a page through; change the text.
6. **Look at it.** If Node and Playwright are available:
   `node scripts/check_render.mjs OUT.html --shots shots/`
   It opens the page at 1440, 1280 and 390 px in dark and light, steps through every step, and fails on
   overflow, overlapping boxes, unreadable text, broken keyboard stepping or term boxes. Then open
   `shots/sheet-diagramN.png` (or `-a`, `-b`, ... for more than four steps), four steps to an image, and ask of each step: does this step show the one thing its text says, and does its wire
   match its text? The checks test geometry, not whether the picture teaches. Playwright is looked for in
   the current folder, `~/.cache/viz-explain` and the global npm folder; if it is missing, the script prints
   the one-time install command. If you cannot install it, say the browser check was skipped.
7. **Deliver** the `.html` file. Say which values came from a real run and which are illustrative, and
   any fact stated without an official source.

## Gotchas

- Keep the example small: 3 to 6 boxes (the check warns above 6 and refuses above 8), one record type, round numbers the reader can check in their
  head. One running example for the whole page. Every moving record carries a real value from it as its label
  (`u-1307`, `3 rows`, `gp6kx6`), not a blank dot.
- One relationship per scene, 2 to 8 steps (12 for a code or algorithm run). More means a second scene.
- Grid placement (`col`, `row`) is the layout. Boxes are drawn one size, so peers line up by themselves. An
  edge may not pass through a third box: move a box to another row instead.
- Code `lines` are the file's real line numbers, inside the excerpt you gave in `"lines"` on the file.
- Link code to the repository at a commit sha, not a branch, so line anchors stay right. A loose file
  with no repository gets no `url`; accept that warning.
- No questions between steps. 2 to 4 optional questions go at the end, and they ask the reader to apply the
  idea to a new case.
- Mark a term on its first use in every section that uses it: `{{term}}` or `{{term|shown form}}`, and explain it in
  `glossary` in one or two sentences that use the running example.
- Payloads: at most 16 lines of 64 characters (JSON is laid out at 48). Show the fields that matter and write `"...": "3 more"`.
- Keep secrets out: no tokens, keys, customer data or internal hostnames in payloads. Use made-up values of
  the same shape and mark them illustrative.
