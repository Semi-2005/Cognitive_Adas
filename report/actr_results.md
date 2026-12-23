# ACT-R side of the project: model, procedure and results

Material for the final report, in the order of the course template. Every number
comes from a file in `results/summary/`, named under each table. The Soar model is
not part of this document; places that need its results are marked **[Soar pending]**.

## 1. Theoretical framework: the ACT-R account

### 1.1 Why ACT-R answers the question

The project asks how a deliberate decision becomes automatic with practice. ACT-R
(Anderson et al., 2004) explains this with three mechanisms that work at the same time.

- **Production compilation** (Taatgen & Lee, 2003). When two rules fire in a row, they
  are merged into one. If the first rule requested a fact and the second used it, the
  fact is built into the new rule and the retrieval disappears. The new rule starts
  with utility 0, so it does not take over at once.
- **Utility learning.** Each rule has a utility *U*. After each decision,
  *U ← U + α (R − U)*, where *R* is the reward minus the time that passed since the
  rule fired. When several rules match, the one with the highest noisy utility fires.
  Each time a compiled rule is created again, its utility moves one step of size α
  towards the utility of the rule it came from.
- **Base-level learning.** The activation of a fact grows with use and decays with
  time: *B = ln(n / (1 − d)) − d ln(L)* for *n* uses over a lifetime of *L* seconds
  (the approximation that ACT-R uses by default).
  Retrieval takes *F · e^(−A)* seconds, so practised facts are retrieved faster.

### 1.2 ACT-R column of the comparison table

| Criterion | ACT-R model |
| --- | --- |
| Representation | Symbolic chunks (situation, facts) and production rules, with subsymbolic activation and utility |
| Memory and retrieval | One fact at a time through the retrieval buffer; time and success depend on activation and noise |
| Learning and updating | Compilation after every pair of successive rules; utilities updated by reward; activation updated by use and time |
| Control and action | The matching rule with the highest noisy utility fires, one rule per 50 ms |
| Explanatory coverage | Choice, response time, gradual speed-up, trial-to-trial variability, occasional recall errors |
| Assumptions and limits | Perfect perception of symbolic cues; prior knowledge of the facts is assumed; parameters are not fitted to people |

### 1.3 CoALA map

CoALA (Sumers et al., 2024) was proposed for language agents. This model has no
language model: the framework is used only to name the memories, actions and cycle.

| CoALA element | In the ACT-R model | Information |
| --- | --- | --- |
| Working memory | `imaginal`, `goal` and `retrieval` buffers | Six cues; control state and result of the first evaluation; the fact just retrieved |
| Episodic memory | Not used | Single trials are not stored; their effect remains only in activations and utilities |
| Semantic memory | Declarative memory, 27 facts | 18 stopping facts (speed, surface, distance) and 9 clearing facts (distance, speed) |
| Procedural memory | 12 hand-written rules plus compiled rules | When to retrieve, how to decide, what to do if recall fails |
| Internal actions | Retrieval request, buffer updates, learning | Fetch a fact, record "stopping is unsafe", compile rules, update utility and activation |
| External actions | Key press through the `manual` buffer | `g` = go, `s` = stop, `y` = yield |
| Decision cycle | Match → select by utility → fire → update | Ends with the key press; the reward follows |

![Information flow](../results/figures/figB_actr_model.png)

**Model diagram.** Blue: one decision. Orange, dashed: learning.

## 2. Model

### 2.1 Inputs, outputs and representation

The input is six symbolic cues, assumed to be perceived without error: `light`,
`distance`, `speed`, `surface`, `follower`, `pedestrian`. The output is `go`, `stop`
or `yield`. For each decision the model records the response time in ms (stimulus to
key press), the number of rules fired and the number of retrieval requests.

The stopping and clearing facts are computed from the same formulas, in
`env/knowledge.py`, from which the Soar rules are to be generated as well: stopping is
safe if *v · 1.0 s + v² / 2a* fits into the distance (a = 3.0 m/s² dry, 2.0 m/s² wet),
clearing is safe if *v · 3.0 s* covers it. The form follows Gazis, Herman and Maradudin
(1960); the numbers are assumptions of this project.

### 2.2 Decision rules

| Situation | Rules that fire | Retrievals |
| --- | --- | --- |
| Pedestrian crossing | `pedestrian-yield` | 0 |
| Red, green or unknown light | `red-stop`, `green-go`, `unknown-light-stop` | 0 |
| Yellow light (conflict) | `yellow-retrieve-stop` → `harvest-stop-request-go` → one of `decide-stop`, `decide-go`, `decide-dilemma-go`, `decide-dilemma-stop` | 2 |
| A fact cannot be recalled | `stop-fact-forgotten` or `clear-fact-forgotten` → stop | 1–2 |

In the dilemma zone neither stopping nor clearing is safe. Only there does the
following car matter: go if it is close, otherwise stop.

### 2.3 Parameters

None of these values was fitted to data.

| Parameter | Learning off | Learning on | Status |
| --- | --- | --- | --- |
| `:epl` production compilation | off | on | experimental factor |
| `:ul` utility learning | off | on | experimental factor |
| `:bll` base-level decay *d* | off | 0.5 | experimental factor |
| `:alpha` utility learning rate α | – | 0.2 | ACT-R default |
| `:ans` activation noise | 0.25 | 0.25 | project choice |
| `:egs` utility noise | 0.5 | 0.5 | project choice |
| `:lf` latency factor *F* | 0.5 | 0.5 | project choice |
| `:rt` retrieval threshold | −2 | −2 | project choice |
| `:iu`, `:nu`, `:tt`, `:dat` | 0, 0, 2.0, 0.05 | same | ACT-R default |
| Reward | 10 correct, 0 wrong | same | project choice |
| Pause between trials | 2 s | 2 s | project choice |
| Earlier uses of each fact | fixed activation −0.46 | 10 uses in 1000 s | assumption (see 5.2) |

Noise is on in both conditions, so learning and variability are not confounded. With
learning off, activation is fixed at the value it has when a learning-on session starts.

### 2.4 Worked example

Yellow light, near, medium speed, dry road, no follower, no pedestrian. First encounter:

| Step | Time (ms) | Observed input / state | Retrieved information | Action and rationale | Resulting state |
| --- | --- | --- | --- | --- | --- |
| 1 | 50 | Yellow, near, mid, dry | – | `yellow-retrieve-stop`: cues conflict, so ask whether stopping is possible | Retrieval requested |
| 2 | 596 | Checking stop | `stop-mid-dry-near`: unsafe | Retrieval ends after 546 ms | Fact in buffer |
| 3 | 646 | Checking stop | – | `harvest-stop-request-go`: note the result, ask whether clearing is possible | `stop-eval` = unsafe |
| 4 | 2165 | Checking clear | `clear-near-mid`: safe | Retrieval ends after 1519 ms | Fact in buffer |
| 5 | 2215 | Checking clear | – | `decide-go`: stopping unsafe, clearing safe | Key `g` requested |
| 6 | 2615 | Done | – | Hand movement | **Go** (correct) |

The same situation repeated without interruption is answered by one compiled rule at
the 17th encounter, in 200 ms and without any retrieval:

| Step | Time (ms) | Observed input / state | Retrieved information | Action and rationale | Resulting state |
| --- | --- | --- | --- | --- | --- |
| 1 | 50 | Yellow, near, mid, dry, no pedestrian | – | `production2`, compiled: these cues → press `g` | Key `g` requested |
| 2 | 200 | Done | – | Hand movement | **Go** (correct) |

Part of the difference (250 ms) is motor preparation, which ACT-R skips when the same
key is pressed again. The compiled rule does not mention the following car, so it also
covers the situation with a car close behind.

**Boundary case.** Medium distance, medium speed, dry road and a close follower: both
facts are "unsafe", and `decide-dilemma-go` answers go (2614 ms).

**Failure case.** Learning off, seed 3, block 6, trial 33: the clearing fact is not
found, `clear-fact-forgotten` answers stop although go was correct (5159 ms).

*Source: `actr_traces.txt`, with the full ACT-R traces and the compiled rule.*

## 3. Implementation and procedure

The model runs in the official ACT-R 7.27.7, built from its source code with SBCL
2.6.11 in the single-threaded version. Python sends each situation to the Lisp process
and reads the answer. To check the build, the letter model of the Week 7 coursework was
run 18 times; its event times were the same as in the coursework trace every time.

- **Design:** learning off and on, 10 runs each (seeds 0–9). Each run has 10 practice
  blocks of 40 decisions on the dry road. Both conditions see the same trials.
- **Trials:** half have a yellow light; this share is a design choice. They are drawn
  from shuffled decks, so nothing repeats before the deck is used up. Of the 36 yellow
  configurations, the 18 without a pedestrian need deliberation ("conflict trials"),
  about a quarter of all trials.
- **Transfer:** with learning on, an eleventh block follows on the wet road.
- **Commands:** see `README.md`.

The rules of criteria K1–K6 were set before any run. How each is calculated was fixed
before the learning-on runs (`analysis/criteria.py`). All of them are internal checks
of the model, not tests against human data.

## 4. Results

### 4.1 Evaluation against the criteria

| Criterion | Rule | Learning off | Learning on | Outcome |
| --- | --- | --- | --- | --- |
| K1 Accuracy | ≥ 95% correct | 99.95% (2 errors in 4000) | 100% (0 in 4000) | Met |
| K2 Practice | off: within ±10%; on: block 10 ≤ 60% of block 1 | 95.0% | **72.6%** | Off met, **on not met** |
| K3 Speed of automatisation | ACT-R median later than Soar median | – | Never reached within 5–6 encounters per configuration | **[Soar pending]** |
| K4 Variability | ACT-R > 0, Soar = 0 | SD 167 ms | SD 158 ms | Met for ACT-R; **[Soar pending]** |
| K5 Transfer | Descriptive | – | Wet block at 102.9% of block 1 | See 4.4 |
| K6 Inspectability | Descriptive | – | 32.2 rules per run | See 4.5 |

*Source: `criteria.csv`, `k1_accuracy.csv`, `k2_relative_cost.csv`, `k4_variability.csv`.*

Both errors were recall failures that led to the default answer "stop". K4 is a weak
test for ACT-R, because noise is part of the model. It also includes motor preparation;
for the decision time alone the SD is 99 ms (off) and 90 ms (on).

### 4.2 Practice makes decisions faster, but less than expected

![Practice curve](../results/figures/fig1_practice_curve.png)

**Figure 1.** Decision cost per block relative to block 1. Bands: ±1 SD over 10 runs.

With learning on, cost falls to 72.6% in block 10. With learning off, it stays between
93% and 109%. The effect has the predicted direction, but misses the 60% target.

A small part of the drop is not learning: block 10 happens to contain fewer conflict
trials than block 1 (93 instead of 101). With the same share as in block 1, block 10
would be at 75.5% with learning on and at 99.8% with learning off. This check was added
after the main results and does not change K2. *Source: `k2_same_mix.csv`.*

Only the conflict trials change. The other trials take one rule and about 300 ms from
the start. For conflict trials with learning on:

| Block | Response time (ms) | Decision time (ms) | Retrievals per trial | Without any retrieval |
| --- | --- | --- | --- | --- |
| 1 | 2144 | 1896 | 2.00 | 0% |
| 10 | 1417 | 1179 | 1.69 | 0% |
| 11 (wet) | 2230 | 1977 | 1.81 | 0% |

*Decision time ends when the key press is requested, so it excludes the hand movement.
Source: `conflict_trials_by_block.csv`.*

**Where the gain comes from.** In block 10, 64 of the 93 conflict trials still used both
retrievals, but took 1364 ms instead of 1871 ms: the facts had become easier to
retrieve. In 28 trials (30%) a compiled rule had replaced one of the two retrievals,
and these took 622 ms (first one skipped) or 739 ms (second one skipped). One trial
was a recall failure. So at this amount of practice, a large part of the gain is faster
retrieval, not the removal of deliberation. *Source: `speedup_sources.csv`.*

### 4.3 The model did not become fully automatic (K3)

No conflict configuration was answered without a retrieval within the 5–6 encounters
that each one gets. Counting situations instead, where the following car is ignored if
it cannot matter (5–12 encounters), gives the same result.

The mechanism explains this. A rule that needs no retrieval is built in two stages:
first a rule that skips one retrieval must exist and be used, and only then can it be
compiled again. At each stage the new rule starts at utility 0 and closes a fraction
α = 0.2 of the gap each time it is created again. After 5 times it has 1 − 0.8⁵ = 67%
of its parent's utility, after 10 times 89%, and until then it rarely wins.

![Single situation](../results/figures/fig2_single_situation.png)

**Figure 2.** Response time over encounters with one situation (yellow, near, medium
speed, dry). Thick line: mean of all runs, while all runs have data.

Figure 2 shows a gradual, noisy decrease (1997 ms to 1509 ms) and no single step.
Whether Soar shows the step that H2 predicts is **[Soar pending]**.

### 4.4 Transfer to the wet road (K5)

On the wet road the cost returns to 102.9% of block 1. Two things explain it.

| Retrieval of a stopping fact | n | Mean (ms) | SD (ms) |
| --- | --- | --- | --- |
| Dry fact, first use | 90 | 911 | 470 |
| Dry fact, last practice block | 74 | 639 | 298 |
| Wet fact, first use in the wet block | 72 | 1245 | 518 |
| Wet fact, later uses in the wet block | 28 | 1419 | 807 |

*Source: `k5_fact_times.csv`.*

First, rules that skip the stopping fact contain the road surface, so they do not match
on the wet road. Second, the wet facts were not used during practice and their
activation has decayed: they are slower than the dry facts were at the start. Transfer
is not zero. In 17 of 103 wet conflict trials the *second* retrieval was still skipped,
because clearing does not depend on the surface. Later uses of a wet fact were not
faster than the first one. This was not expected, but rests on 28 values with a large SD.

### 4.5 Learned rules (K6)

| Kind of rule | Mean per run | Range | Share |
| --- | --- | --- | --- |
| Skips the first retrieval | 14.8 | 12–17 | 46% |
| Skips the second retrieval | 11.1 | 10–12 | 34% |
| Maps the cues directly to an action | 6.3 | 4–8 | 20% |
| All | 32.2 | 27–37 | 100% |

*Counted after the wet block; 7.1 rules per run apply only to the wet road.
Source: `k6_learned_rules.csv`.*

The direct cue → action rules exist, but none was selected in the main experiment.
Learning a rule and using it are separate steps in ACT-R. All rules can be read as text.

## 5. Exploratory analyses

These were run **after** the main results were known, to understand them. They do not
change the outcome of any criterion.

### 5.1 Longer practice

![Long practice](../results/figures/figA_long_practice.png)

**Figure 3.** Forty practice blocks instead of ten.

| Block | Relative cost | No retrieval | One retrieval | Two retrievals |
| --- | --- | --- | --- | --- |
| 10 | 72.6% | 0% | 31% | 69% |
| 20 | 67.6% | 0% | 68% | 32% |
| 30 | 58.8% | 13% | 67% | 20% |
| 40 | 55.5% | 28% | 61% | 11% |

*Shares of conflict trials. Source: `exploratory_long_practice.csv`.*

The model passes through the two stages described in 4.3, and even after 1600 decisions
only part of the conflict trials are automatic.

### 5.2 Dependence on the assumptions

| Variant | Block 10 relative cost |
| --- | --- |
| Main model | 72.6% |
| Prior knowledge: 5 / 20 earlier uses (main: 10) | 58.5% / 88.1% |
| Utility learning rate α: 0.1 / 0.4 (main: 0.2) | 80.7% / 64.4% |
| Utility noise: 0.1 / 0.25 (main: 0.5) | 77.4% / 79.0% |
| Initial utility of the hand-written rules: 5 (main: 0) | 72.6% |

*Source: `exploratory_sensitivity.csv`.*

**The outcome of K2 depends on how well the facts are assumed to be known beforehand.**
With 5 earlier uses the target would be met, with 20 it would be missed by far. The main
value stays 10, because it was chosen before the results. The direction of the effect is
the same in every variant.

## 6. Interpretation and limits

**Hypotheses, ACT-R side.**

- **H1 (speed-up): partly supported.** Cost falls only when learning is on, but by 27%
  instead of the required 40%.
- **H2 (shape): consistent so far.** ACT-R improves gradually and does not switch at one
  point. The hypothesis is about the difference to Soar: **[Soar pending]**.
- **H3 (variability): partly supported.** Response times vary between runs. The expected
  early errors did not appear: there were none with learning on, and the two with
  learning off fell in blocks 6 and 8.
- **H4 (limited transfer): supported descriptively.** The model deliberates again on the
  wet road and retrieves unused facts more slowly.

**What the results show.** Compilation, utility learning and base-level learning
together can produce a gradual shift from deliberate to faster decisions. In this model
"automatic" is a matter of degree: retrievals first get faster, then disappear one by
one, and a compiled rule keeps competing with deliberation.

**What they do not show.** No human data were collected or compared. The response times
follow from assumed parameters and must not be read as driver reaction times. The model
cannot say anything about perception, continuous control or other road users.

**Limitations and possible improvements.**

- The amount of prior knowledge decides whether K2 is met. Estimating it from published
  data on practised facts would remove this freedom.
- Ten blocks are too few for full compilation. A comparison with Soar over 40 blocks
  would show the later stages as well.
- Cues are given as error-free symbols, so perceptual uncertainty cannot cause errors.
- The utility noise and reward are not fitted, although they control how often a
  compiled rule wins.

## 7. References

Check every entry against the original before submission.

- Anderson, J. R., Bothell, D., Byrne, M. D., Douglass, S., Lebiere, C., & Qin, Y. (2004).
  An integrated theory of the mind. *Psychological Review, 111*(4), 1036–1060.
  https://doi.org/10.1037/0033-295X.111.4.1036
- Gazis, D., Herman, R., & Maradudin, A. (1960). The problem of the amber signal light in
  traffic flow. *Operations Research, 8*(1), 112–132. https://doi.org/10.1287/opre.8.1.112
- Sumers, T. R., Yao, S., Narasimhan, K., & Griffiths, T. L. (2024). Cognitive
  architectures for language agents. *Transactions on Machine Learning Research*.
  https://arxiv.org/abs/2309.02427
- Taatgen, N. A., & Lee, F. J. (2003). Production compilation: A simple mechanism to model
  complex skill acquisition. *Human Factors, 45*(1), 61–76.
  https://doi.org/10.1518/hfes.45.1.61.27224
- ACT-R 7.27.7 [Computer software]. http://act-r.psy.cmu.edu/software/

## 8. Use of generative AI

*Adapt to the instructor's directions.* The ACT-R model, the experiment and analysis
code and a first version of this text were written with Claude Code (Anthropic) from the
team's design document. The team must check the code, the numbers and the references,
and be able to explain all of them.
