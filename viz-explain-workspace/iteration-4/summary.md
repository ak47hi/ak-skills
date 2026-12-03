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
