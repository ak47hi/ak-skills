# The kinds of explainer

Read only the part for the kind you picked, plus "Getting real data" for any kind that shows code. Every
kind uses the same spec, runtime and checks; they differ in what one step is, what you gather first, and
how the sections are laid out (`scripts/new.py KIND` writes that plan for you).

## Contents

- code-walkthrough
- pr-change
- topic
- algorithm
- system-flow
- comparison
- incident
- Getting real data

## code-walkthrough

**For:** "walk me through this function", "trace this request through the code", "how does this service
handle X", and scripts ("what does this Bash script do to my files"). **One step:** one call, return or
decision the example input meets, with its lines; in a script, one command that changes something.

For a script, draw the files or resources it touches as `store` boxes and set their `sub` as they change
(`app.log.2: "old copy one"`), and make `trace.output` the state afterwards (`{"app.log": "empty",
"app.log.1": "2 lines"}`) with what it printed in `outputNote`. Example input files you made and then ran
the real script on are observed values, not illustrative: say in `inputNote` that you made them.

Gather first:
1. Find the entry point (the handler, the public function, the CLI command) and read the path the input
   takes, end to end, including the helpers it calls. Note each function's file and line range.
2. Choose one input that takes the interesting path. Small: 1 to 5 fields, a list of 3, not 1,000.
3. Run it and capture the value after each step (see "Getting real data"). Keep the final output.
4. Link the docs for the version you ran (`java -version`, `rustc --version`), or the project's
   current stable docs if versioned pages do not exist, and say the version in `outputNote`.
5. Find the repository URL and the commit sha (`git rev-parse HEAD`) for the code links. For a standard
   library or an installed package, the folder may sit inside some other repository (Homebrew's, a
   virtualenv's): use the project's own release tag for the installed version instead
   (`python3 -c "import sys; print(sys.version)"`, `pip show <package>`).

A loop that repeats one call (six pushes, ten requests): give the first call its full steps (call, the
line that decides, return), then one step to each later call that takes a different path or changes the
state in a new way, and say in the text what the skipped ones did ("30 and 40 fill slots 2 and 3 the same
way"). The user's input stays as given; only the steps are chosen.

Plan: usually one section, "The input through <entry point>", with two blocks (what the code does, why the
path matters) and one scene of 4 to 12 steps. A second section is for a second path worth seeing (the
error path, the cache hit), with its own short scene. `trace` is required.

Diagram: the caller on the left (`actor`), the entry function, then the helpers and services it calls,
stores on the right. Data goes out along an edge and comes back along it as a `reply`.

## pr-change

**For:** "explain this PR", "what does this change do". **One step:** one call or decision, shown on the old
code and then on the new.

Gather first:
1. `git diff BASE...HEAD --stat`, then the diff of the files that change behaviour. Skip renames, formatting
   and tests unless they are the point.
2. Find the one input whose path the change alters (the case the PR fixes, or the new feature's input).
3. Run it on the base commit and on the head commit if you can; capture both outputs. Without touching the
   repository: `git show BASE:path/file.py > harness/old/file.py` and the same for HEAD into
   `harness/new/`, then trace each with `--path harness/old` and `--path harness/new`. Code that reads
   the clock, the network or randomness needs a small driver module in `harness/` that builds the object
   with a fake clock or a fixed seed and calls it; trace the driver. If you cannot run it, read both
   versions carefully and mark the wires `illustrative`.

Plan: section 1 "Before: <input> on the old code" (scene with the base version, `"rev": "<base sha>"`),
section 2 "After: what the change does differently" (scene with the head version). Put the steps that
differ at the same step numbers in both scenes so the reader can compare them. In `trace`, show the input
and the new output, and the old output in `trace.before` (drawn as "What came out before the
change"). The misconception to name is the old behaviour ("a burst at a window edge can pass twice the
limit").

## topic

**Topic or another kind?** A process that is not code still fits `topic` when the reader asks "what does X
do" (what `git rebase` does to commits). Use `system-flow` when the parts are separate running programs, and
`algorithm` when the reader should follow a data structure changing.

**For:** "explain X", "how does X work", "teach me X". **One step:** one cause and its effect on the running
example.

Gather first:
1. The official docs pages for the topic (the project's own documentation, the language reference, the RFC
   or the standard). List their prefixes in `sources`. Take numbers and defaults from them.
2. One running example a newcomer has met: a slow page, a hot key, a full disk. Keep its values the same
   everywhere. When the topic can be run safely (a CLI in a throwaway folder, a local database, a small
   script), run it and use the real output, as for code. Otherwise make the values up and mark those wires
   `illustrative`.
3. The one or two misconceptions people have about it.

Plan: 2 to 4 sections in this order: the case the reader has met, the mechanism behind it, what to do about
it in code or config (often a section with blocks and no scene). Each section's scene shows one
relationship.

## algorithm

**For:** "visualize binary search", "show how this DP fills". **One step:** one comparison, move or write.

Gather first: the code, one small input (6 to 10 elements) that exercises the interesting case, and a run
that records the state after each step: `trace_py.py ... --watch file.py:A-B` records the loop's variables
on every pass without editing the code.

Plan: section 1 gives the idea in one picture (3 or 4 steps); section 2 runs the algorithm on the input
with the code beside it. Arrays, stacks, hash maps and grids are table nodes (`cells`). Index variables
(`lo`, `hi`, `mid`, `i`, `j`) are `pointers` under the cells; tints say what each cell is now (`active`
for the cell read now, `window` for the range in play, `off` for ruled out, `good` for found). One step is
one pass or one comparison; a scene may run to 12 steps, and a longer run splits into scenes by phase.
`trace` is required.

## system-flow

**For:** "how does a request go through our services", "what happens when I click checkout". **One step:**
one hop: a request, a message, a write.

Gather first: the services, queues and stores on the path (from the code, the config or the deploy
manifests), the protocol of each hop, and one request with realistic fields. Each box's `sub` names what
runs it ("2 pods", "managed Postgres").

No real system to run (a "typical" shop, a design proposal)? Make the values up with realistic shapes,
mark every wire `illustrative`, say so in `example` ("all values are made up"), and write design choices
as choices ("in a typical shop the API waits for the database to confirm the insert"), not as facts about
every system. For a concept with no single owner (idempotency keys), cite the standard (an RFC) or the
official docs of one well-known implementation, and say "for example".

Plan: section 1 the request end to end; section 2 what happens when one part is slow or fails (a `failed`
move, a retry, a queue filling up with `sub` showing its depth).

## comparison

**For:** "X vs Y", "when should I use A or B". **One step:** the same example at the same point, in each
option.

Gather first: one shared example small enough to run both ways (two users, one row); a run of each
option on it where you can; the official docs page for each option; and the one case that flips the
choice. The check requires the option scenes to have the same boxes in the same places and the same
number of steps.

Plan: one section per option, each with a scene of the same nodes in the same places and the same number
of steps, so step 3 of A lines up with step 3 of B. A last section without a scene says which to choose and
when, as blocks (what it costs, when it wins).

## incident

**For:** "explain what happened in the outage", a postmortem, and any live system that slows down, backs
up or recovers ("why does a hot key turn this operator red"). **One step:** one moment, in time order, with
its timestamp in the lead.

Gather first: the timeline (alerts, deploys, logs, graphs), the system's diagram, and the root cause.
Never put customer data, tokens or internal hostnames on the page; replace them with values of the same
shape and mark them illustrative.

For a system that slows down or backs up, map what happens to the live-system fields:

| What happens | Field |
| --- | --- |
| A part works flat out | `busy` near 100 on its box (red) |
| A part waits on the next one | `backpressured` on its box (dark, LOW/HIGH badge) |
| A backlog grows (queue depth, lag, memory) | `fill` on the queue or store box, with `limit` at the alarm or cap, and the real number in `sub` |
| Room between two parts runs out | `of` and `buffer` slots on the edge |
| A part is refused or cut off | `status: "failed"` and a `failed` move |
| How it creeps up over time | a `chart` with one value per step |

Times in the leads ("09:20.") count as words, and in a made-up incident they are made up too: say so in
`example` ("all times and numbers are made up"). For the official docs of a product, look for its own
`/docs` site (rabbitmq.com/docs, kafka.apache.org/documentation, kubernetes.io/docs) and link the page that
states the number, not an overview.

An operator that runs as several parallel subtasks is drawn as peer boxes in one column (`Window [0]`,
`Window [1]`, `Window [2]`); say in the text that the Flink web UI colours the operator by its busiest
subtask. Keep a box's `sub` (`busy 92%`) the same as its `busy`; the check compares them.

Use the live-system fields (`busy`, `backpressured`, buffers,
`flow`, a `chart`): see `references/spec.md` and `examples/incident/`, a Flink operator turning red and
backpressure spreading to the operator before it.

Plan: section 1 what users saw; section 2 the cause, in order (each step a moment: `set` a box `failed`, a
queue's `sub` growing); section 3 the fix and what prevents a repeat (blocks). Blameless: name systems
and decisions, not people.

## Getting real data

A value on the page is either observed or marked `"illustrative": true`. Ways to observe it, cheapest
first:

- **Python:** `python3 scripts/trace_py.py pkg.module:function --args '[...]' --path <repo root>` prints
  every call into the repository's code with its arguments and return value, as JSON. Use those values.
  For the state inside a loop, add `--watch module.py:40-62`: it records the local variables every time
  one of those lines runs, without editing the code (this works for the standard library too; give
  `--root` the library's folder to record its calls).
- **A test that already exists:** run it with a print or log line added at each step, then remove the
  lines. Most repositories have a test whose input is close to the example you want.
- **Bash:** `python3 scripts/trace_bash.py script.sh ARG ... --cwd <throwaway folder> --watch i,keep` runs
  the script under Bash's own trace and returns every command as it ran, with variables expanded
  (`mv app.log.2 app.log.3`, not `mv "$log.$i" ...`), its line and function, and the watched variables
  before each command. Nothing in the script is edited. Make the example's files in the throwaway folder
  first; never point it at real data. Values inside a `for ((...))` header lag by one command.
- **Java, Kotlin, Rust, Go, C#, JavaScript and the rest:** add probe lines and run through
  `python3 scripts/probes.py --cwd <harness> -- <command>`. A probe is one line that starts with `@viz `, a
  step name, then the value; `probes.py` returns them in order as JSON and strips them from the output.
  Print every probe to stderr so they stay in one order:

  | Language | Probe | Run a single file | Run inside a project |
  | --- | --- | --- | --- |
  | Java | `System.err.println("@viz total " + afterDiscount);` | `java OrderTotal.java` (Java 11+ runs a source file directly) | `mvn -q test -Dtest=OrderTotalTest` or `./gradlew test --tests OrderTotalTest -i` |
  | Kotlin | `System.err.println("@viz wait $wait")` | `kotlinc Retry.kt -include-runtime -d r.jar && java -jar r.jar` | `./gradlew test --tests RetryTest -i` |
  | Rust | `eprintln!("@viz push {:?}", self.slots);` | `rustc ring.rs -o ring && ./ring` | `cargo test --quiet ring_push -- --nocapture` |
  | Go | `fmt.Fprintf(os.Stderr, "@viz req %+v\n", req)` | `go run main.go` | `go test -run TestX -v ./pkg/...` |
  | JS/TS | `console.error("@viz parse " + JSON.stringify(v))` | `node file.js` | `npx vitest run file.test.ts` |

  Put probes in a copy, never in the user's working tree: for one file, copy it into a `harness/` folder
  next to your outputs; for a project, `git clone --quiet --local <repo> <tmp>/clone` and edit the clone.
  Probe the values at the step boundaries you will draw, and print a whole small object (a record's
  `toString`, a Kotlin data class, a Rust `{:?}`): the page shows it as text with the language's colours.
  A value printed in JSON form (`{"total":2412}`) becomes JSON on the page; a Debug or `toString` print
  (`Some(10)`, `Attempt(number=1, ...)`) is shown as text, which is fine. Keep the copy's line numbers the
  same as the original by adding each probe to the end of an existing line (`let old = ...; eprintln!(...);`),
  and put a probe in every branch whose value you will show.
- **HTTP services:** send the example request with `curl -v` against a local or test instance and keep the
  request and response bodies. Never send it to production.
- **SQL:** run the query on a local or seed database and keep the rows.
- **Command-line tools** (git, docker, kubectl against a local cluster): run the commands in a throwaway
  folder under your output folder and keep their output, such as real commit hashes.

If you can only run a stand-in (SQLite for a page about PostgreSQL, a local mock for a cloud service),
keep the values the stand-in shares with the real system as observed, mark the steps where the two behave
differently `illustrative`, and say in the text which system the run used.

Before running anything, read what it does: only run code you trust, with inputs that cause no side effects
outside the machine (no payments, no emails, no writes to shared systems). If you cannot run the code,
read it carefully, work the values out by hand, and mark every wire illustrative.
