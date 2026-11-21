# Tasks, modes and capabilities

<!-- learn-ce:top -->

```{raw} html
<nav class="ce-journey ce-chapters" aria-label="Learn CE, chapter 2 of 7"><ol><li><a href="../what-is-ce.html"><span class="ce-journey-n">1</span>Why CE</a></li><li aria-current="step"><a href="ce-tasks-and-modes.html"><span class="ce-journey-n">2</span>Tasks &amp; modes</a></li><li><a href="../foundations/concepts/ce_workflow.html"><span class="ce-journey-n">3</span>Workflow</a></li><li><a href="../foundations/concepts/calibration_methods.html"><span class="ce-journey-n">4</span>Calibration</a></li><li><a href="../foundations/concepts/alternatives.html"><span class="ce-journey-n">5</span>Explanations</a></li><li><a href="../foundations/concepts/calibrated_interval_semantics.html"><span class="ce-journey-n">6</span>Guarantees</a></li><li><a href="../compare.html"><span class="ce-journey-n">7</span>Other methods</a></li></ol></nav>
```

**{doc}`Learn CE <../sections/understand-ce>`, chapter 2 of 7: Tasks, data roles and modes · about 15 minutes.**

:::{admonition} In this chapter
:class: ce-chapter-goals

You will be able to:

- tell a classification task from a regression task;
- choose the CE mode for your question: classification, interval regression or probabilistic regression;
- keep the roles of the proper training, calibration and test data apart;
- find which capabilities each mode supports.

**Before you start:** Chapter 1. Readers new to machine learning can take {doc}`Machine-learning essentials <ml-foundations>`, which this chapter builds on.
:::

<!-- /learn-ce:top -->




*The {doc}`Quick Start <try-in-browser>` introduces tasks, modes and
capabilities in plain language ({ref}`section 2 <qs-task-mode-capability>`);
this page is the full account.*

The prediction task and the question being asked determine which CE output
is meaningful. Classification concerns classes; regression concerns numeric
targets. CE can explain a target prediction or a probability for an event on
that target, so choosing the task and choosing the output mode are distinct.

If terms such as *classification* or *calibration set* are new, start with
{doc}`ml-foundations` and {doc}`Why CE was developed <../what-is-ce>`.

## Choosing your workflow

### Step 1: check that CE fits

1. **Is it a supported task?** CE explains **supervised** models that predict
   a class or a number for one case at a time, from a fixed set of features.
   It is not designed for generative models, unsupervised learning or
   reinforcement learning.
2. **Is the model compatible?** A scikit-learn-style model with `predict`;
   classifiers must also provide `predict_proba` (without it, calibration
   fails with a `ConfigurationError`). The model may already be trained: CE
   detects a fitted model, and you can calibrate it directly.
3. **Do you have calibration data?** Labelled cases with the same features,
   held out from training.

### Step 2: pick the mode

The **mode** follows from what your model predicts and what you want to know
about it.

::::{grid} 1 1 3 3
:gutter: 3

:::{grid-item-card} Your model predicts a **class**
:link: quickstart_classification
:link-type: doc

**Classification** (binary or multiclass)

*How probable is each class?*

Call: `predict_proba` with `uq_interval`.

Calibrated with **Venn–Abers** predictors.
+++
Classification tutorial →
:::

:::{grid-item-card} Your model predicts a **number**, and you want a range
:link: quickstart_regression
:link-type: doc

**Interval regression**

*Where is the value likely to fall?*

Call: `predict` with `uq_interval`.

Calibrated with a **conformal predictive system** (CPS).
+++
Regression tutorial →
:::

:::{grid-item-card} Your model predicts a **number**, and you ask about a threshold
:link: quickstart_regression
:link-type: doc

**Probabilistic regression**

*How likely is the value to be at or below `t`?*

Call: `predict_proba` with `threshold` and `uq_interval`.

**CPS**, then **Venn–Abers**.
+++
Regression tutorial →
:::
::::

(mode-workflow-figures)=
#### The same workflow, mode by mode

Each figure shows where the data and the query enter and what comes out. The
arrows show information flow, not a required order of calls: one query can
return prediction information, explanations or both, and an explanation call
does not need a prediction call first.

::::{tab-set}
:::{tab-item} Classification
:sync: mode-classification

```{raw} html
<figure class="ce-figure">
  <a href="../_static/figures/ce-mode-classification.svg" title="Open the figure at full size">
    <picture>
      <source media="(max-width: 600px)" srcset="../_static/figures/ce-mode-classification-narrow.svg">
      <img src="../_static/figures/ce-mode-classification.svg" width="1000" height="460" alt="Classification workflow. A fitted classifier and separate labelled calibration data feed Venn–Abers calibration. A query with new-case features, and no target, goes to the calibrated system, which returns the class with probability bounds and factual or alternative explanations in class-probability terms.">
    </picture>
  </a>
</figure>
```

Everything is on the probability scale, from 0 to 1. The probability bounds belong to the class probability; each feature weight has its own range. Neither is a target-value interval.
:::

:::{tab-item} Interval regression
:sync: mode-interval

```{raw} html
<figure class="ce-figure">
  <a href="../_static/figures/ce-mode-interval.svg" title="Open the figure at full size">
    <picture>
      <source media="(max-width: 600px)" srcset="../_static/figures/ce-mode-interval-narrow.svg">
      <img src="../_static/figures/ce-mode-interval.svg" width="1000" height="460" alt="Interval regression workflow. A fitted regressor and separate labelled calibration data feed a conformal predictive system. A query with new-case features and the requested percentiles goes to the calibrated system, which returns a value with a prediction interval in the target's units and factual or alternative explanations in the same units.">
    </picture>
  </a>
</figure>
```

The percentiles are part of the query: by default the 5th and 95th, a 90 % interval. The value, its interval and each feature weight are in the target's units; a weight's range is not a prediction interval.
:::

:::{tab-item} Probabilistic regression
:sync: mode-event

```{raw} html
<figure class="ce-figure">
  <a href="../_static/figures/ce-mode-event.svg" title="Open the figure at full size">
    <picture>
      <source media="(max-width: 600px)" srcset="../_static/figures/ce-mode-event-narrow.svg">
      <img src="../_static/figures/ce-mode-event.svg" width="1000" height="460" alt="Probabilistic regression workflow. A fitted regressor and separate labelled calibration data are calibrated with a conformal predictive system. A query with new-case features and a threshold t, in the target's units, goes to the calibrated system; for that threshold, CE turns the conformal scores into a Venn–Abers-calibrated probability P(Y ≤ t) with bounds, and explains it with event-probability weights and alternatives.">
    </picture>
  </a>
</figure>
```

The threshold `t` is part of the query, not of calibration: you pass it when you predict or explain, in the target's units, and CE calibrates the event probability for that threshold. The result, its bounds and each feature weight are on the probability scale.
:::

::::

Exact assumptions, guarantees and non-guarantees for each mode are in
{doc}`Guarantees by mode <../foundations/concepts/calibrated_interval_semantics>`.

In every mode you then explain predictions with `explain_factual` and
`explore_alternatives`; adding `guarded_options` (see
{doc}`quickstart_guarded`) restricts explanations to typical feature values.
Probabilistic regression is not a separate kind of model: the model is the
same regression model, and only the question asked of its predictions changes
when you pass a `threshold`.

## Four terms that are easy to mix up

:::{div} ce-table-compact
| Term | Means | Examples | How you choose it |
|---|---|---|---|
| **Prediction task** | What the model predicts | Classification (a class), regression (a number) | Your problem and your model |
| **CE mode** | Which question CE answers about the prediction, and so how to read the output | Classification; interval regression; probabilistic regression | The model type, and whether you pass a `threshold` |
| **Calibration method** | The statistical procedure CE uses to calibrate the output | Venn–Abers predictors; conformal predictive systems (CPS); CPS followed by Venn–Abers | Set by the mode, not chosen separately |
| **Explanation configuration** | How explanations are produced or constrained | Factual or alternative explanations; guarded explanations; conjunctions; excluded features | Arguments to the explanation calls |
:::

Guarded explanations, for example, are an explanation configuration available
in every mode; they are not a third kind of prediction task.

## What the outputs mean

:::{div} ce-table-compact
| Mode | Output | Read it as |
|---|---|---|
| Classification | Merged class-probability estimate and two Venn–Abers values | An estimate and reported bounds; the pair and merged estimate have different qualifications, explained below |
| Interval regression | Point prediction with a prediction interval (default 5th–95th percentile) | "The outcome is likely to fall in this range" |
| Probabilistic regression | Calibrated probability of `y ≤ t` with lower and upper probability | "The chance the outcome is at or below `t`" |
:::

- **Binary classification** has two classes. CE reports the calibrated
  probability of the positive class, which is class `1` in the label encoding.
- **Multiclass classification** has three or more classes. CE explains the
  predicted class by default; its bounds need care (limitation 1 below).

These three are the **semantic modes** of CE's documentation: a semantic mode
is *how to interpret an output*. It is not an API argument; you select it
through the model type and whether you pass a `threshold`.

### What explanations mean in every mode

Explanations sit on top of the calibrated output:

- A **factual explanation** lists conditions that hold for the case and the
  estimated contribution of each to the calibrated output, with an interval.
- An **alternative explanation** shows what the calibrated output would be if
  one feature were in a different range.
- A **guarded explanation** applies the same ideas but removes candidate
  feature values that look out of distribution relative to the calibration
  data.

Explanations describe the model's behaviour. They are not causal claims about
the world, and acting on an alternative does not guarantee a different real
outcome. The canonical statement of guarantees and non-guarantees for each
mode is {doc}`../foundations/concepts/calibrated_interval_semantics`.

The {doc}`practical workflow <apply-overview>` connects task selection to
data preparation and calibration. The executable
{doc}`Python tutorials <../tutorials/index>` show the calls and their outputs
for each task.

## Capability reference

This table is for looking things up, not for reading straight through. Each
row is something CE can do; each column is a task or mode; each cell records
what was checked for CE 1.1.0-dev by running the call on a fresh explainer
with public datasets. "Runs" means the call completes and returns the
documented object type; it is not a statistical validation.

Columns: binary and multiclass classification; interval and probabilistic
regression.

:::{div} ce-table-compact
| Capability | Binary | Multi­class | Interval | Proba­bilistic |
|---|---|---|---|---|
| Calibrated prediction with interval | Runs | Runs, see limitation 1 | Runs | Runs |
| Factual explanations | Runs | Runs (predicted class) | Runs | Runs |
| Alternative explanations | Runs | Runs | Runs | Runs |
| Conjunctive rules (`add_conjunctions`) | Runs | Runs | Runs | Runs |
| Excluding features (`features_to_ignore`) | Runs | Runs | Runs | Runs |
| Plots (`plot`) | Runs | Runs | Runs | Runs |
| Guarded explanations (`guarded_options`) | Runs | Runs | Runs | Runs |
| All-class explanations (`multi_labels_enabled`) | n/a | Experimental | n/a | n/a |
| JSON export (`to_json`) | Runs | Runs | Runs | Runs |
:::

Go deeper: {doc}`../foundations/how-to/interpret_explanations`,
{doc}`../foundations/concepts/alternatives` and
{doc}`../foundations/concepts/guarded_explanations`.

### Limitations that affect how you read outputs

1. **Multiclass bounds are rescaled by default and are then not
   probabilities.** For a multiclass model, CE calibrates each class against
   all the others, which gives each class its own Venn–Abers pair with the
   same meaning as in binary classification. By default CE then divides every
   class's probability *and* its bounds by the sum of the class probabilities,
   so that the probabilities add up to 1. The rescaled bounds no longer carry
   the raw Venn–Abers interpretation, and an upper bound can exceed 1.
   `normalization="simplex"` preserves the raw per-class pairs and normalizes
   only the point estimates to add up to 1. A normalized estimate can then lie
   outside its own raw pair. Preserving a pair does not establish a joint
   multiclass or predicted-class-selection guarantee. The interpretation of
   rescaled bounds and any cross-class uncertainty comparison remains under
   author review (SR-13).
2. **All-class explanations are experimental.** By default a multiclass
   explanation explains the predicted class only; `multi_labels_enabled=True`
   is not part of the stable interface.
3. **Probabilistic regression splits the calibration set.** CE uses part of
   the calibration data to compute threshold probabilities and the rest to
   calibrate them, so each part is smaller and the bounds can be wider than
   with the same data in classification.

Operational issues, such as errors from specific call orders, are listed in
{doc}`troubleshooting`.

## How the uncertainty differs between modes

The {ref}`three output types, side by side <ce-output-types>`, on the guarantees page show
one real example of each.

The calibration methods require **exchangeability** and the relevant
method-specific calibration protocol. Intuitively, the calibration and new
cases must be comparable without their order carrying information about
their joint distribution. Independent samples from one stable population
satisfy exchangeability; data from before and after a change in practice may
not. The predictive model and fitted scoring components must be fixed at the
stages required by each protocol. The
{doc}`canonical semantics <../foundations/concepts/calibrated_interval_semantics>`
states the qualifications and open author-review questions for each mode.

- **Classification** uses Venn–Abers calibration. It calibrates the model's
  score twice, once assuming the new case belongs to the class and once
  assuming it does not. The two results are the lower and upper probability.
  Under exchangeability, the value that matches the case's true outcome is
  calibrated in the long run; because that outcome is unknown when you
  predict, CE reports both. The single probability CE reports merges the pair
  into one number between them; it is designed to stay close to calibrated
  but does not keep the exact guarantee. The bounds are **not** a
  conventional confidence interval for an unknown true probability.
- **Interval regression** uses conformal prediction, which turns the model's
  errors on the calibration set into intervals (CE uses conformal predictive
  systems). Under exchangeability, intervals contain the true value at the
  requested rate *on average over cases* (marginal coverage), not for every
  individual case. *Wording under review by the CE authors.*
- **Probabilistic regression** combines both: a conformal predictive
  distribution gives the event probability, and Venn–Abers calibrates it.

Go deeper: {doc}`../foundations/concepts/calibration_methods` shows how
Venn–Abers and conformal predictive systems work, with worked examples.

<!-- learn-ce:bottom -->

(learn-ce-ch2-in-the-software)=
## In the software

Classification: `predict_proba(x, uq_interval=True)`. Interval regression: `predict(x, uq_interval=True)`, with `low_high_percentiles` to choose the interval. Probabilistic regression: `predict_proba(x, threshold=t, uq_interval=True)`, with `t` in the target's units.

Worked code for each mode: the {doc}`classification tutorial <quickstart_classification>` and the {doc}`regression tutorial <quickstart_regression>`.

(learn-ce-ch2-check-yourself)=
## Check yourself

:::{dropdown} A model predicts house prices. You need the probability that a price is at most $300,000. Which mode?
Probabilistic regression: the same regression model, queried with a threshold `t` in the target's units, returns a calibrated event probability P(Y ≤ t) with bounds.
:::

:::{dropdown} Is probabilistic regression a different kind of model?
No. Only the question asked of the regression model changes, by passing `threshold`.
:::

:::{dropdown} Which data set may the model be trained on?
Only the proper training set. Calibration data and test data must stay unseen by the model, and the test data must also stay unused by calibration.
:::

**Next chapter (3 of 7):** {doc}`The CE workflow <../foundations/concepts/ce_workflow>`.

<!-- /learn-ce:bottom -->
