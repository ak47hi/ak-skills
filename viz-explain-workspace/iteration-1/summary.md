# Iteration 1: four unseen tasks on the cheapest model

Each eval in `../../viz-explain/evals/evals.json` was run once by a Haiku-class subagent that read only
`SKILL.md` and the files it points to. The skill was not edited during a run. Screenshots (`shots/`) are
gitignored; the specs and built pages are kept.

| Eval | Kind | check.py | Browser check | Rounds | Values |
| --- | --- | --- | --- | --- | --- |
| 0 `textwrap.wrap` | code-walkthrough | 0 errors | 0 problems | 5 | real run of the stdlib |
| 1 `git rebase main` | topic | 0 errors then | 0 problems, but a box was clipped | 3 | real hashes from a throwaway repo |
| 2 binary search | algorithm | 0 errors | 0 problems | 3 | real run |
| 3 clicking Pay | system-flow | 0 errors | 0 problems | 4 | all marked illustrative |

All four produced a working page with real or honestly marked data, no autoplay, no questions between steps,
and official-only references. Assertions in `evals.json` held for all four, except eval 1, whose diagram was
wider than its frame (the checks then missed it; see below).

## What the runs found, and what changed

| Finding | Fix in the skill |
| --- | --- |
| A diagram wider than its frame passed both checks and hid a box | `check.py` estimates the drawn width and names the label that sets it; the browser check fails when the diagram overflows at 1280 px and up; the runtime scrolls the focused boxes into view |
| `trace_py.py` saw calls only, not loop state | `--watch FILE:A-B` records locals on those lines without editing the code |
| Algorithm index variables had to be faked with a state box | one-row tables take `pointers` (`lo`, `hi`, `mid`) moved by `set` |
| A 3-pass algorithm needs more than 8 steps | code and algorithm scenes may run to 12 steps |
| Text on tinted tables turned white on a light page; index under the active cell invisible | fixed in the runtime; the browser check fails on a cell whose text is wider than the cell |
| Moving record label covered the edge label | an edge's label hides while a record travels it |
| No example for algorithm or system-flow | eval 2 and eval 3 outputs adopted (with pointers) as `examples/algorithm` and `examples/system-flow` |
| Placeholder URLs from `new.py` passed | any "TODO" anywhere in the spec is an error |
| Unclear: wire with nothing moving, word counting, sources form, reference count per kind, status meanings, code outside a repository, values derived from observed ones, unrunnable systems, facts with no doc | each answered in `references/spec.md`, `writing.md` or `kinds.md` |
| A refused build left stale HTML that was then checked | `SKILL.md` step 5: never check or deliver after a failed build |
| Screenshots only at one width | also saved at the phone width, named by width |

## Description routing

The 20 queries in `../../viz-explain/evals/trigger-eval.json` (10 should trigger, 10 near-misses) were given
once to a Haiku-class model with a catalog of 12 neighbouring skill descriptions (PlantUML, Mermaid,
diagram design, SVG and motion animation, learning, documentation, slides, data viz, code review). It chose
`viz-explain` for all 10 that should trigger and for none of the 10 near-misses: 20 of 20. This is a
simulated routing check, not skill-creator's 3-runs-per-query loop against a live agent; run that before
changing the description.
