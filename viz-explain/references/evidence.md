# Why the rules are what they are

Read this only when a rule seems wrong for your case and you need to judge it. Effect sizes from Mayer's
own lab are upper bounds; an independent meta-analysis of that work found an overall g = 0.37.

| Rule | Evidence |
| --- | --- |
| The reader steps; nothing autoplays | Segmenting into learner-paced parts, d = 0.67 (Mayer 2023), holds up independently (Rey et al. 2019, 88 comparisons). Animation drops what was just shown while the learner still needs it (transient information; Castro-Alonso et al. 2021). WCAG 2.2.2 requires a way to stop anything moving for more than 5 seconds, so the edge animation stops by itself. |
| Text beside the picture, changing with it | Temporal contiguity d = 1.31, spatial contiguity d = 0.82 (Mayer 2023). Printed text is right here: modality and redundancy effects weaken or reverse for learner-paced lessons full of technical terms. |
| One relationship per scene, no decoration | Coherence d = 0.86, signaling d = 0.70 (Mayer 2023). Signaling works best when sparse: one "now" highlight, one "just changed" mark. |
| Animation only where the change is the content | Animation beats static pictures by d = 0.37 (Höffler and Leutner 2007) and g = 0.23 (Berney and Bétrancourt 2016), mostly when the change itself must be learned. |
| Terms explained where they appear | Pre-training on the names and parts, d = 0.78 (Mayer 2023). WCAG 1.4.13: the box opens on focus as well as hover, stays while the pointer is on it, and closes with Esc. |
| Concrete case first, rule after | Concreteness fading (Fyfe et al. 2014). |
| Name the misconception | Refutation texts, g = 0.41 (Schroeder and Kucera 2022). |
| Comparison kind lines the options up step for step | Contrasting cases, d = 0.50 (Alfieri et al. 2013). |
| Real data on every step, earlier values kept visible | Program visualization works through engagement with real state, not watching (Hundhausen et al. 2002; Sorva et al. 2013). Python Tutor marks the line about to run and the one just run, shows "Step k of N", keeps objects where they are, and links to a step (Guo 2013). Bret Victor: show the data, not the reader's mental simulation of it (Learnable Programming, 2012). |
| Questions only at the end, optional | Retrieval practice beats rereading (Adesope et al. 2017). Questions between steps also help (Szpunar et al. 2013), but they break the stepping; this skill keeps the stepping uninterrupted and puts 2 to 4 applied questions at the end. If you want the benefit of in-flow questions, write the step's lead as the question the step answers. |
| Keyboard, contrast, reduced motion | WCAG 2.2: keyboard operation, 4.5:1 text and 3:1 graphics contrast, `prefers-reduced-motion` (2.3.3), never colour alone. |

Sources: Mayer, "Research-based principles for designing multimedia instruction" (2023); Rey et al.,
"A meta-analysis of the segmenting effect", Educational Psychology Review (2019); Castro-Alonso, de Koning,
Fiorella and Paas, "Five strategies for optimizing instructional materials" (2021); Höffler and Leutner,
"Instructional animation versus static pictures: a meta-analysis", Learning and Instruction (2007); Berney
and Bétrancourt (2016); Fyfe, McNeil, Son and Goldstone, "Concreteness fading in mathematics and science
instruction", Educational Psychology Review (2014); Schroeder and Kucera, "Refutation text facilitates
learning: a meta-analysis", Educational Psychology Review (2022); Alfieri, Nokes-Malach and Schunn,
"Learning through case comparisons", Educational Psychologist (2013); Hundhausen, Douglas and Stasko, "A
meta-study of algorithm visualization effectiveness", Journal of Visual Languages and Computing (2002);
Sorva, Karavirta and Malmi, "A review of generic program visualization systems for introductory programming
education", ACM TOCE (2013); Guo, "Online Python Tutor", SIGCSE (2013); Victor, "Learnable Programming"
(2012); Adesope, Trevisan and Sundararajan, "Rethinking the use of tests", Review of Educational Research
(2017); Szpunar, Khan and Schacter, PNAS (2013); W3C, WCAG 2.2.

## Animation for live systems

| Rule | Evidence |
| --- | --- |
| Busy and backpressure colours follow the Flink web UI | The UI blends idle blue toward busy red by the busy share, then toward grey by the backpressured share, and draws a black border when backpressured; the back pressure tab rates waiting time OK up to 10%, LOW up to 50%, HIGH above (Flink docs, "Monitoring back pressure", and the web UI source). This runtime uses darker steps of the same model so white labels stay readable, and adds the OK/LOW/HIGH word so colour never carries the meaning alone. |
| Queues are a few slots; stalled records wait visibly | Sam Rose's visual essays on queueing and load balancing draw a queue as a row of slots and show what waits and what is dropped; they moved their simulations to SVG, which handles this many moving dots. |
| One small diagram per idea, built up one mechanic at a time | Red Blob Games (Amit Patel) and Nicky Case's explorables. |
| A Pause motion button, still dots under reduced motion | WCAG 2.2.2 requires a way to pause anything that moves on its own for more than 5 seconds; 2.3.3 covers reduced motion. |
| Native Web Animations and SVG, no library | The Web Animations API, `color-mix()` and same-document View Transitions are Baseline in current browsers; a library adds size and licence questions without adding what this runtime needs. |
