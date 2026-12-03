# Iteration 3: retest on the live-system path and the first walkthrough

| Eval | Kind | check.py | Browser check | Rounds | Values |
| --- | --- | --- | --- | --- | --- |
| 7 Flink hot key | incident | 0 errors | 0 problems | 4 | all illustrative, Flink facts from the stable docs |
| 0b textwrap (rerun of eval 0) | code-walkthrough | 0 errors, 0 warnings | 0 problems | 3 (was 5 in iteration 1) | real run, loop state from `--watch` (iteration 1 had to write its own tracer) |

Fixes from eval 7: `incident` now covers any live system that slows down or backs up, not only
postmortems; parallel subtasks are peer boxes in one column; a box's `sub` must agree with its `busy` or
`backpressured`; the browser check writes one contact sheet per diagram (`sheet-diagramN.png`) so the
whole sequence is reviewed in one image instead of a dozen.

Fixes from eval 0b: a term marked later in the same sentence no longer counts as an unmarked first use;
several excerpts of one file get tabs named by their lines; `trace_py.py` records the caller's file;
guidance on release tags for standard-library code, long excerpts (warning over 80 lines), cutting long
lists in payloads, and which move a step's wire describes; docs now agree on 3 columns beside code and up
to 12 steps for a walkthrough.

The iteration-1 git rebase output now fails the width check: that is the clipped diagram the iteration-1
checks missed, caught as intended.
