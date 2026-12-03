# Writing the words and the pictures

These rules are what makes the page teach rather than decorate. Most are checked by `scripts/check.py`;
the rest are for you to look for in the screenshots. Each says why, so you can judge a case it does not
name. The evidence behind them is summarised in `references/evidence.md`.

## The reader

Write for a capable newcomer to this code or topic: a developer who could use it but has not seen inside
it. Start from what they already see (a function they call, an error they get, a config key they set) and
then show what happens underneath.

## The example: small, crisp, one point

The example is the smallest case that still shows the effect. A big example makes the reader parse the
example instead of the idea.

- 3 to 6 boxes in a scene; the check warns above 6 and refuses more than 8. Leave out every part the relationship does not
  need, and name it in the text if the reader will ask.
- One record type, 2 to 4 fields, short ids (`o-5512`, `u-1307`).
- Round numbers that make the arithmetic visible: 200 orders a second, 2 ms a lookup, 400 ms busy. The
  reader should be able to check the number in their head.
- One cause per incident, one change per PR, one path per walkthrough. A second cause is a second scene.
- Buffers and queues are drawn as a few slots that stand for the real count; say the real count in words.

## The page

1. **Concrete before abstract.** Open with one real case, run it through the picture, and name the
   mechanism after the reader has watched it work. One running example for the whole page.
2. **One relationship per scene.** A scene shows one cause and its effect in 2 to 8 steps. The whole
   system in one animation is the answer in prettier clothes; the reader just watches.
3. **The reader sets the pace.** Nothing plays by itself. Back, Next, the numbered dots and the arrow keys
   move one step; the page remembers the step in its address so a link opens it.
4. **Words beside the picture, at the same moment.** Each step's text sits next to the diagram and lights
   up the boxes it is about. Text that only repeats the picture is cut.
5. **Show the data, not dots.** Every moving record is labelled with a real value from the example, and
   every step's wire says what moves, its form, what carries it and the payload. This is what lets a
   reader check their understanding against the page instead of trusting it.
6. **A visible reading order.** A section of two or more blocks opens with a numbered path of the blocks'
   labels. The sections themselves are numbered in the contents.
7. **Name the misconception.** Where people often go wrong, say so outright, then show why on the
   example ("adding replicas does not fix a hot key: all its records still go to one of them").
8. **Questions only at the end.** No question, "predict" or "pause and think" between steps. End with 2
   to 4 optional questions that ask the reader to apply the idea to a new case.
9. **Few references, official only.** 1 to 5 links to the official docs, each to the section that matters.
   No blogs, tutorials or Q&A sites. Code walkthroughs link the code instead, at a pinned commit.

## The words

- **Room per place** (the check enforces it): a step's lead at most 16 words, 3 points of 28 words, a
  takeaway of 24; a block's lead 20 words, 5 points of 40, a takeaway of 40; block labels 2 to 4 words. A
  code chip counts as one word. Write the lead first as the one thing the step shows, then cut.
- **Say what happens, to what, and why.** Not "it smooths throughput" but what the reader would see:
  "the receiver always has a buffer to read, so it keeps writing 50,000 records a second". The check
  rejects vague words (smooth, seamless, leverage, efficient, robust, under the hood, simply ...) and
  says what to write instead.
- **Facts come from the official docs or from a run you did.** A fact that is neither (general knowledge
  you are sure of) may go on the page without a source, but list it in your delivery note so the reader can
  check it.
- **A formula applied to cases you did not run** ("attempt 4 would wait 800 ms") is stated as the formula's
  result in the text ("by the formula"), never shown on a wire as if observed.
- **Give the number** when there is one, with its unit, and say where it comes from. A made-up number is
  marked: "say, 20 seconds", or `illustrative` on the wire.
- **Shortest common word.** "use", not "utilize". Define a term the first time it appears, through its
  `{{term}}` box, and write the box in one or two sentences that use the running example.
- **Mark the terms a newcomer may not know**, not every noun. Once a term is in the glossary, mark it on its
  first use in every section that uses it (blocks, step text and wires count; questions and references do
  not, though marking there is allowed), so its box is where the reader meets it.
- **Real names.** The function, class, message and config names the code and docs use, in code chips. The
  check warns at 4 or more chips in one point; that is advice. Accept it when the names are the point,
  otherwise split the point.
- **No placeholders** (TODO, TBD, lorem ipsum) and no em dashes; split the sentence instead.
- **Titles name the topic** the way a reader would search for it ("Retries: why a slow call is sent
  twice"), not a teaser ("Why it slows down").

## The pictures

- **Fit the frame.** A diagram must fit about 800 px wide, beside the step text on a 1280 px screen; the
  check estimates the width and says when it does not. Three columns of boxes with short record labels fit;
  stack the rest in rows, or drop the box the relationship does not need (often the sink or the caller). Wider diagrams scroll inside their frame, which hides boxes.
- **Lay out on the grid.** `col` runs left to right in the order data flows; `row` stacks things that
  happen side by side or at another layer (callers on the left, stores on the right, helpers above and
  below the function that calls them). Keep it to 3 columns when the scene has code beside it, and record labels to about 12 characters.
- **Peers are one size and in line.** The runtime draws every plain box in a scene the same size, so put
  siblings (replica 1 and replica 2, three helper functions) in one column or one row.
- **No edge through a box.** The check refuses a straight edge that crosses a third box: move a box.
- **A hue always means something.** Box colour is the kind (service, store, queue, state, actor,
  external), each in the legend. A moving record is amber, a reply cyan, a failure coral. Do not use a
  kind for decoration; leave a box `plain` when none fits.
- **Name the process boundary.** A box that is a process says what runs it in its `sub`: "one JVM", "one
  pod", "browser tab", "same thread". Without it a reader cannot tell a process from a machine or a call.
- **Light is for what moves.** Focus lights at most the two or three boxes a step is about; the rest stay
  at rest, or are dimmed when they distract.

## Code walkthroughs

- **One input, the whole way.** Pick a small, realistic input that goes down the interesting path (the
  branch the pull request changed, the retry, the cache miss). Show it in `trace.input`, follow it step by
  step, and end with the real `trace.output`.
- **The step is the line that runs.** Every step names its `code.lines`; the panel marks them and keeps the
  previous step's lines faintly marked. A step covers one call or one decision, not a whole function,
  unless the function is three lines.
- **Data at each step as it really is.** The wire's payload is the value at that point, from a real run.
  Show the fields that matter and elide the rest with `"...": "4 more"`.
- **The diagram is the call flow.** Boxes are the functions, services and stores the input touches, in
  call order left to right; a return travels back along the same edge as a `reply`.
- **Exact source, linked.** Code comes from the file (`from`), never retyped, and links to the repository
  at a commit sha so the line anchors stay right after the branch moves.
