---
name: viz-explain
description: "Builds a standalone, animated HTML explainer page (one file, opens anywhere, no build to view) that teaches by stepping through a diagram with real example data. Use it to walk one concrete input through real code (a pull request, a function, a service or request flow) with a call-flow diagram, the exact source lines with links, the data at each step as JSON, and the final output; to explain a topic, new or familiar, concrete-first; or to show an algorithm on one input, a request crossing services, a before-and-after of a change, a side-by-side comparison, or an incident timeline. Triggers: \"explain this PR visually\", \"walk me through this function with an example\", \"trace this request through the code\", \"visualize how X works\", \"animated explainer\", \"step-through diagram\", \"teach me X with a diagram\", \"make an interactive explainer page\". Do NOT use for static architecture diagrams (Mermaid, PlantUML), slide decks, dashboards of live data, or plain written docs with no step-through picture."
license: MIT
compatibility: "Needs Python 3.8+ (standard library only). Optional: Node 18+ with Playwright for the browser check."
---

# viz-explain

Turn code or a topic into one self-contained HTML page: a diagram the reader steps through, short text
beside each step, the data on the wire, and for code the exact lines that run. You write a JSON spec; the
bundled scripts check it against the teaching rules and build the page. Never hand-write HTML, CSS or
JavaScript: `assets/template.html` draws everything, and the checks only understand the spec.

Paths below are relative to this skill's folder: run the scripts by their full path from wherever you
work (`python3 <skill folder>/scripts/build.py ...`). Every script prints its options with `--help`.

## Workflow

1. **Pick the kind**, then read only its part of `references/kinds.md` (what one step is, what to
   gather, the section plan):

   | Kind | For |
   | --- | --- |
   | `code-walkthrough` | one input through real code or a script |
   | `pr-change` | the same input on the base code, then the head code |
   | `topic` | a concept, concrete case first |
   | `algorithm` | a data structure changing on one small input |
   | `system-flow` | one request across services, queues and stores |
   | `comparison` | two or three options on the same example |
   | `incident` | a postmortem, or any live system slowing down or backing up |

2. **Gather real facts before writing.** Pick one small, realistic input and record the values a real run
   produces:

   | Code | Tool |
   | --- | --- |
   | Python | `scripts/trace_py.py module:function --args '[...]' --path DIR` (`--watch file.py:A-B` for loop state) |
   | Bash | `scripts/trace_bash.py script.sh ARGS --cwd THROWAWAY --watch i,n` |
   | Java, Kotlin, Rust, Go, JS and others | `@viz` probe lines in a copy, run through `scripts/probes.py -- COMMAND` |

   A value you did not observe is marked `"illustrative": true` on its wire. Topic facts and numbers come
   from official docs only, listed in `sources`.

3. **Scaffold**: `python3 scripts/new.py KIND OUT.json --title "..."`. Point code at the real file with
   `"from"` (and `"rev"` for a commit); the build copies the exact lines, so never retype code.

4. **Write the spec.** Format: `references/spec.md`. Rules for the words and pictures:
   `references/writing.md` (short; read it every time). Copy the shape of the nearest example in
   `examples/`: `code-walkthrough`, `java-`, `kotlin-`, `rust-` and `bash-walkthrough`, `pr-change`,
   `topic`, `algorithm`, `system-flow`, `comparison`, `incident` (a Flink operator turning red and
   backpressure spreading upstream). All of them build with no errors; a warning is advice.

5. **Build until clean**: `python3 scripts/build.py OUT.json -o OUT.html`. It runs every check first and
   says what to change. Fix all of it and rebuild until it exits 0. A refused build leaves the old HTML, so
   never review or deliver after one. Change the text, never the rule.

6. **Look at it**: `node scripts/check_render.mjs OUT.html --shots shots/` opens the page at 1440, 1280
   and 390 px, dark and light, steps through every step, and fails on overflow, overlap, unreadable text,
   broken keys or term boxes. Then open `shots/sheet-diagramN*.png` (four steps to an image, light theme at 1440 px) and ask of
   each step: does the picture show the one thing the text says, and does the wire match? If Playwright is
   missing the script prints the one-time install; if you cannot install it, say the check was skipped.

7. **Deliver** the `.html` file. Say which values came from a real run, which are illustrative, and any
   fact stated without an official source.

## Gotchas

- Small example: 3 to 6 boxes, one record type, round numbers the reader can check in their head.
- One relationship per scene: 2 to 8 steps, up to 12 for a code or algorithm run. More is a second scene.
- `col` and `row` are the layout; peers line up by themselves. About 3 columns fit beside the step text.
- Code `lines` are the file's real line numbers; `"16-17,20-21"` leaves out a branch that did not run.
- Link code at a commit sha, not a branch. A loose file with no repository gets no `url`.
- No questions between steps; 2 to 4 optional ones at the end that apply the idea to a new case.
- Mark a term with `{{term}}` on its first use in each section, never inside backticks.
- No secrets in payloads: use made-up values of the same shape, marked illustrative.
