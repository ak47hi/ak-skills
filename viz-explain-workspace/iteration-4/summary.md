# Iteration 4: Java, Kotlin, Rust and Bash walkthroughs

New tools: `scripts/trace_bash.py` runs a script under Bash's own trace (commands as run, variables
expanded, line, function, and `--watch` variables) without editing it; `scripts/probes.py` collects `@viz`
probe lines from any program run, for Java, Kotlin, Rust, Go, C# and JavaScript. Code panels now colour
Java, Kotlin, Rust, Go and Bash with their own keywords, annotations, Rust lifetimes, macros and primitive
types, Kotlin and Java text blocks, and Bash variables, `$(...)` and heredocs.

| Eval | Language | check.py | Browser check | Rounds | Values |
| --- | --- | --- | --- | --- | --- |
| 8 `OrderTotal.total()` | Java | 0 errors | 0 problems | 2 | `probes.py`, `java File.java` |
| 9 `retry()` backoff | Kotlin | 0 errors | 0 problems | 2 | `probes.py`, kotlinc + java |
| 10 `Ring::push` | Rust | 0 errors | 0 problems | 3 | `probes.py`, rustc |
| 11 `rotate.sh` | Bash | 0 errors | 0 problems | 3 | `trace_bash.py --watch i,keep` in a throwaway folder |

All four ran on a Haiku-class model reading only the skill, and became `examples/<language>-walkthrough/`.
Fixes that followed: guidance for scripts (files as stores, the state afterwards as the output), loops of
repeated calls, keeping line numbers when adding probes, function inputs, formula results that were not
run, doc versions, loose files with no repository; contact sheets split four steps to an image so the
words stay readable; a clearer block-label error; consistent box limits across the docs.

## Two review loops

Loop 1 (own review of the pages and the skill): a term written inside backticks showed as raw `{{...}}` text,
so the check now refuses it; `lines` takes lists (`"16-17,20-21"`) so a branch that did not run is not
marked; flowing records pause while their diagram is off screen; SKILL.md cut to tables and short steps;
dead code removed.

Loop 2 (an independent critic, given the pages and the files, not our conclusions), and what changed:
on phones the diagram is turned to run top to bottom so it fits at a readable size, and the code panel
comes before the wire; the diagram frame no longer stretches with the text column; the previous step's
lines are a bar, not a fill that looked like the current lines; the placeholder check no longer fires on
`TODO` inside real source code or traces; an unmarked glossary word is a warning, not an error;
contact sheets start clean on every run and number their parts; a `comparison` example added; docs say how
to run the scripts from any folder and no longer claim examples have no warnings.
