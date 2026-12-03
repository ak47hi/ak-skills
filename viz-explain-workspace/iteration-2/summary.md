# Iteration 2: live systems, and the kinds not yet run

Asked for richer animation (a Flink operator creeping into busy red and backpressure spreading upstream,
as the Flink web UI shows it) and small, crisp examples. Researched native browser animation and the Flink
web UI's own colour model (`../research-report.md` and the notes behind it), then added to the runtime:
busy and backpressure heat with Flink's blend and OK/LOW/HIGH badges, meters, input-buffer slots, steady
flows of records that stall at full buffers, numbers that count up, a pulse on a jump, and a chart that
grows one point per step. All native SVG and Web Animations; no library. A Pause motion button and still
frames under reduced motion. New `examples/incident/`.

Three runs on a Haiku-class model, each reading only the skill:

| Eval | Kind | check.py | Browser check | Rounds | Values |
| --- | --- | --- | --- | --- | --- |
| 4 rate limiter fix | pr-change | 0 errors | 0 problems, after two defects it missed | 4 | real runs of base and head |
| 5 optimistic vs pessimistic locking | comparison | 0 errors | 0 problems | 3 | SQLite run; Postgres-only steps illustrative |
| 6 RabbitMQ backlog and memory alarm | incident | 0 errors | 0 problems | 3 | all illustrative |

Fixes that followed: records sharing one edge spread apart and an overlap check; tables sized for the
largest cells any step gives them; a "before the change" card for `pr-change`; comparison scenes must share
boxes, places and step count; a failed box keeps its colour in focus; a backlog level with a limit line for
queues and stores; an incident field map (busy, waiting, backlog, room, refused, over time); guidance for
stand-in systems, running base and head without touching the repository, injected clocks, local repos
with no remote, and summary steps; `trace_py.py` leaves no `__pycache__`; chart tones restricted to known
values. The pr-change output became `examples/pr-change/`.
