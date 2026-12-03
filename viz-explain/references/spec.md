# The spec format

One JSON file describes the whole page. `scripts/build.py` turns it into one HTML file; `scripts/check.py`
checks it. Fields not listed here are ignored. `examples/code-walkthrough/spec.json` and
`examples/topic/spec.json` are complete, passing specs.

## Contents

- Top level
- Text: leads, points, takeaways, inline marks
- Sections and blocks
- Scenes: nodes, edges, code, steps
- Live systems: busy and backpressure heat, buffers, flow, a chart
- Steps: focus, move, set, code, wire
- End matter: questions and references

## Top level

| Field | Required | What it is |
| --- | --- | --- |
| `kind` | yes | `code-walkthrough`, `pr-change`, `topic`, `algorithm`, `system-flow`, `comparison` or `incident` |
| `title` | yes | At most 12 words, named the way a reader would search for it |
| `summary` | yes | One sentence: what the reader will understand at the end |
| `example` | no | The running example in one line, shown under the summary |
| `trace` | for `code-walkthrough`, `pr-change`, `algorithm` (an input that is a function or callback is described as a string: `"call": "returns null for attempts 1 and 2"`) | `{ "input": ..., "output": ..., "inputNote": "...", "outputNote": "..." }`, drawn as "What goes in" and "What comes out" cards. A `pr-change` adds `before` (and `beforeNote`): what the base commit returned. Values may be JSON or a string (then give `inputLang`/`outputLang`, such as `"text"` or `"sql"`) |
| `sources` | when there are references (an unused entry is harmless) | URLs the references and block sources must start with: a docs site prefix such as `["https://docs.python.org/3/"]`, or whole page URLs |
| `glossary` | yes, in practice | `{ "term": "one or two plain sentences, at most 40 words" }`. Keys are matched without case |
| `sections` | yes | The page, in reading order |
| `questions` | yes | 2 to 4 `{ "q": "...", "a": "..." }`, folded at the end |
| `references` | 1 to 5; 0 to 5 for `code-walkthrough`, `pr-change` and `incident`, which link code or the timeline instead | `{ "title": "...", "url": "https://...", "note": "..." }` |
| `base` | no | Folder that code `from` paths are relative to (default: the spec's folder) |
| `notes` | no | Your own notes; never shown, never built into the page |

## Text

Every reader-facing text is a string with four inline marks:

- `` `code` `` draws a code chip. Use it for anything the reader would type: `keyBy()`, `max_retries=3`.
- `{{term}}` or `{{term|terms}}` marks a glossary term; the dotted underline opens its box on hover,
  focus or tap. The key must be in `glossary`.
- `**bold**` for the one phrase that matters, rarely.
- `[text](https://...)` for a link.

The limits below are what `check.py` enforces; when a prose example elsewhere is longer, the check wins.

A text group is `{ "lead": "...", "points": ["...", "..."], "takeaway": "..." }`. Limits (words; a code
chip counts as one word, and a term counts as the words it shows):

| Where | Lead | Points | Words per point | Takeaway |
| --- | --- | --- | --- | --- |
| A step, beside the diagram | 16 | 3 | 28 | 24 |
| A block, in the reading column | 20 | 5 | 40 | 40 |

## Sections and blocks

```json
{ "id": "one-link", "title": "One link through shorten()",
  "blocks": [ { "label": "What it does", "lead": "...", "points": ["..."] },
              { "label": "Why it matters", "lead": "...", "takeaway": "..." } ],
  "scene": { ... } }
```

- `id` is the anchor (`#one-link`, and `#one-link/3` opens step 3). Defaults to the title as a slug.
- A section with two or more blocks shows a numbered reading path: every block needs a `label` of 2 to 4
  words, no two alike. Order blocks as the reader needs them: what it is, what it costs or why it
  matters, what to do about it.
- A block may carry `"source": { "title": "...", "url": "..." }`, a link under its text to the exact
  official page it draws on.

## Scenes

```json
"scene": {
  "title": "One link, four functions",
  "nodes": [ { "id": "api", "label": "orders-api", "sub": "one pod", "kind": "service", "col": 1, "row": 0 } ],
  "edges": [ { "from": "client", "to": "api", "label": "POST /orders" } ],
  "code":  { "from": "src/orders/api.py", "lines": "20-64", "url": "https://github.com/o/r/blob/<sha>/src/orders/api.py" },
  "steps": [ ... ]
}
```

**Nodes.** Every plain box in a scene is as wide as the widest label or sub any box has at any step, and
every gap as wide as the longest record label or edge label; the width error names the text that sets
each, so shorten that one. `id`, `label` (at most 4 words, 28 characters), optional `sub` (a second line in mono, at most 30
characters: a line number, "one JVM", a row count), `kind`, `col` and `row` (whole numbers from 0). The diagram
must fit about 800 px wide, about 3 columns of boxes: stack the rest in rows. Every plain box in a scene is drawn the same size, so boxes in one row or column line up. Kinds,
each with its own colour and a legend entry, so a colour always means something:

| kind | for |
| --- | --- |
| `service` | a function, process, service or job that does work |
| `store` | a database, cache, file or dictionary that holds data |
| `queue` | a queue, topic, stream or buffer that data waits in |
| `state` | state kept in memory between calls |
| `actor` | a person or the caller |
| `external` | a system outside the one explained (dashed outline) |
| `plain` (default) | anything else; its label says what it is |

A node with `cells` is a table: `["2", "7", "11"]` is an array drawn with its indexes, and
`[["1", "ana"], ["2", "bo"]]` is rows. Use it for arrays, stacks, hash maps, DP grids and result rows. A
node with `"hidden": true` is not drawn until a step sets `"hidden": false` (it still takes its grid cell).
A one-row table may carry `pointers`, named markers under its cells such as `{ "lo": 0, "hi": 6 }`; a step
moves them with `set`, and `null` removes one. A table may also start with a `tint`. Each scene starts from
its own nodes as declared; nothing carries over from the scene before.

**Edges.** `from`, `to`, optional `label` (at most 4 words), `async: true` (dashed, for a message that is
not waited on), `both: true` (arrowheads at both ends). Draw an edge once; records may travel it in either
direction.

**Code.** One file: `{ "from": "path", "lines": "20-64", "url": "..." }`, or several:
`{ "files": [ { "id": "api", "from": "...", ... }, { "id": "repo", "from": "...", ... } ] }`. The build reads
`from` (an absolute path, or relative to the spec, or to `base`; `lines` on the file is the excerpt shown, and
left out it shows the whole file) and shows those lines with their real numbers. Add
`"rev": "<commit>"` to read the file at that commit, which is how a `pr-change` shows the old and the new
version side by side as two files. The same file may appear several times with different `id`s and `lines`, one tab per excerpt (one
function each), which keeps each tab short. `path` (the tab name) defaults to the file name, and `lang` to its
extension. Give `text` instead of `from` only for code that is not in a file. `url` is the file's page in
the repository, pinned to a commit; the page adds `#L20-L24` for the step's lines (GitHub style, or GitLab's
when the url contains "gitlab"). For code that is not in your repository (a standard library, a
dependency), link the project's own source at the release tag that matches the installed version, such as
`https://github.com/python/cpython/blob/v3.14.6/Lib/textwrap.py`; if there is none (a local repository with no remote, a
scratch file), leave `url` out and accept the warning.

## Steps

```json
{
  "lead": "`normalize()` trims the text and lowercases the scheme and host.",
  "points": ["..."],
  "takeaway": "...",
  "focus": ["normalize"],
  "dim": ["store"],
  "move": [ { "from": "normalize", "to": "shorten", "label": "clean link", "reply": true } ],
  "set": { "store": { "sub": "1 entry: gp6kx6", "status": "done" },
           "arr": { "cells": ["2", "7"], "tint": { "1": "active" } } },
  "code": { "file": "api", "lines": "9-15" },
  "wire": { ... }
}
```

- `focus`: the boxes this step is about, drawn lit. Usually one or two.
- `dim`: boxes that do not matter in this step, drawn faint.
- `move`: records travelling an edge in this step, each with a `label` holding a real value (at most 22
  characters). `reply: true` colours a return value or response; `failed: true` colours a rejected or lost
  one. Several moves in one step leave one after another.
- `set`: changes that last from this step on, until a later step changes them again: a node's `sub`, its
  `status` (`"failed"`: broken, timed out, rejected; `"done"`: finished or settled, such as a row committed;
  `""`: back to normal), `hidden`, a table's `cells`, and `tint` for table cells. A cell
  is named by its index (`"3"`) in a one-row table and by `"row,col"` (`"1,0"`) otherwise. Tints: `active`
  (read or written now), `window` (inside the range in play), `good` (settled, matched), `bad`
  (rejected), `off` (ruled out), `""` (back to normal). `pointers` moves named markers on a one-row table:
  `{ "mid": 3, "lo": 4 }`; the others stay where they were.
- `code`: the lines this step runs: `"9-15"`, or `"16-17,20-21"` to leave out a branch that did not run. `file` names a code file's `id` or `path` (default: the first). The
  lines the step before ran stay faintly marked, so the reader sees where control came from.
- `wire` (required on every step): what is on the wire right now.

### The wire

| Field | Required | What it says |
| --- | --- | --- |
| `from`, `to` | when something moves | node ids joined by an edge, for the move this step is about when it has several; drawn as two chips with an arrow. Leave both out on a step where nothing moves |
| `moving` | yes | what, and how much: "1 HTTP request, 312 bytes", "3 rows" |
| `form` | yes | what it looks like at this moment: a Python `dict`, JSON text, serialized bytes, a row in a table |
| `carriedBy` | yes | the mechanism: a function call in the same thread, HTTP over TCP, the Kafka client, a JDBC call, a `return` |
| `payload` | yes | the example itself. Cut a long list with a string element: `["The", " ", "quick", "... 11 more"]`. JSON values are laid out like Prettier at 48 columns (at most 16 lines of 64 characters); a string needs `lang` (`text`, `sql`, `yaml`, `bash`, `python` ...) |
| `illustrative` | when made up | `true` shows an "Illustrative" badge. Use it for every value not observed in a real run or stated in the docs |

When nothing moves, the wire still says so, and shows what sits where: queue depths, a held lock, an empty
buffer. In a walkthrough, a closing summary step points its `code` at the line that produced the final
output (the last `return`).

One move per edge per step reads best. Several moves on one edge are spread across it, side by side, but
a request and its reply are clearer as two steps.

A table that grows (`set` gives it more cells later) is drawn at its largest size from the first step.

## Live systems: busy and backpressure heat, buffers, flow, a chart

For a running system that slows down, backs up or recovers (a stream job, a queue consumer, a service
under load). Each of these is set on a node or edge as its starting value, and changed by steps.

| Field | On | What it draws |
| --- | --- | --- |
| `busy` | node, or a step's `set` | 0 to 100: the share of each second the box spends working. The box goes from blue (idle) to red (100), as the Flink web UI colours busy operators, with a meter along its bottom |
| `backpressured` | node, or a step's `set` | 0 to 100: the share of each second it spends waiting for the next box. Wins over `busy` and turns the box dark, with a hatched meter |
| `fill`, `limit` | node (`limit` on the node only), `fill` also in a step's `set` | `fill` 0 to 100: a backlog drawn as a level rising inside the box (a queue's depth, a disk or memory in use). `limit` draws a dashed line where an alarm or cap sits; the level turns red at or past it. Say the real numbers in `sub` (`"18,000 msgs"`) |
| `of`, `buffer` | edge, or a step's `edges` | `of` slots (at most 8) beside the receiving end, `buffer` of them full. Stand-ins for the real count: say the real number in the text |
| `flow` | edge, or a step's `edges` | 0 to 1: a steady stream of dots along the edge, faster for a higher rate; 0 stops it. The stage gets a Pause motion button, and reduced motion shows still dots |
| `chart` | scene | `{ "title", "unit", "max", "series": [ { "name", "tone", "values": [one per step] } ] }`, 1 to 3 series. Drawn beside the step text, growing one point per step, so a value creeping up is seen creeping up. Tones: `busy`, `backpressured`, `record`, `accent`, `ok`, `fail`, `state` |

A step's `edges` is keyed `"from>to"`: `"edges": { "source>enrich": { "buffer": 4, "flow": 0.4 } }`. Like
`set`, these last until a later step changes them. A node's `sub` that keeps its shape (`"lag 0"` to
`"lag 12,000"`) counts up as the step plays, and a box whose status or heat jumps gets a short pulse.
`examples/incident/` uses all of it.

## End matter

- `questions`: 2 to 4, folded shut under "Check yourself". Each asks the reader to apply the idea to a new
  case (what happens if, which line fails, which would you choose), and its answer says why in one or two
  sentences. Not definitions.
- `references`: the main official pages only, each linked to the section that matters. A blog, tutorial
  or Q&A site is refused by the check.
