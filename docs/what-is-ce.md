# Why CE was developed

<!-- learn-ce:top -->

```{raw} html
<nav class="ce-journey ce-chapters" aria-label="Learn CE, chapter 1 of 7"><ol><li aria-current="step"><a href="what-is-ce.html"><span class="ce-journey-n">1</span>Why CE</a></li><li><a href="get-started/ce-tasks-and-modes.html"><span class="ce-journey-n">2</span>Tasks &amp; modes</a></li><li><a href="foundations/concepts/ce_workflow.html"><span class="ce-journey-n">3</span>Workflow</a></li><li><a href="foundations/concepts/calibration_methods.html"><span class="ce-journey-n">4</span>Calibration</a></li><li><a href="foundations/concepts/alternatives.html"><span class="ce-journey-n">5</span>Explanations</a></li><li><a href="foundations/concepts/calibrated_interval_semantics.html"><span class="ce-journey-n">6</span>Guarantees</a></li><li><a href="compare.html"><span class="ce-journey-n">7</span>Other methods</a></li></ol></nav>
```

**{doc}`Learn CE <sections/understand-ce>`, chapter 1 of 7: Why CE was developed · about 15 minutes.**

:::{admonition} In this chapter
:class: ce-chapter-goals

You will be able to:

- explain why a model score, and an explanation of that score, are not enough when someone acts on one prediction;
- distinguish calibration from accuracy;
- name what CE adds to a trained model and when it fits a task;
- place CE in the research it comes from.

**Before you start:** No prerequisites. If *feature*, *target* or *test set* are new, read {doc}`Machine-learning essentials <get-started/ml-foundations>` first.
:::

<!-- /learn-ce:top -->




<span id="what-ce-is-and-what-it-adds"></span>

**Calibrated Explanations (CE)** is an open-source Python library that adds two
things to a trained prediction model: **calibrated predictions, with lower and
upper bounds available on request**, and **explanations of each prediction with
an uncertainty range for every feature's weight**. It works with models that have a
scikit-learn-style classification or regression interface.

This chapter explains the problem CE was developed to solve, what it adds to a
model, and the research it comes from. No mathematics is needed; later
chapters develop the methods. To see CE's outputs before reading on, take the
{doc}`Quick Start <get-started/try-in-browser>`.

(wic-problem)=

## The problem: a prediction and an explanation are not enough

In a conventional supervised workflow, labelled data are split into a training
set and a test set; the model is trained, predicts, and is evaluated on the test
set. That evaluation says how good the model is **on average**. When someone
has to act on **one** prediction, three questions remain open.

1. **Does the number mean what it says?** Many models produce scores that look
   like probabilities but are not *calibrated*: among all the cases a model
   scores at 0.9, far more or far fewer than 90% may turn out positive.
   Tree-based models trained without a calibration step are a common example.
2. **How certain is this prediction?** A single 0.9 says nothing about how well
   the data support it. Two cases with the same score can rest on very different
   amounts of evidence.
3. **Why this prediction, and how firm is that reason?** Feature-attribution
   methods such as LIME and SHAP explain the model's own output and give one
   number per feature, without saying how certain that number is. An
   explanation of a raw output does not calibrate the output either.

CE was developed to answer all three for each prediction: calibrate the output
first, then explain the calibrated output, and report uncertainty for both.
{doc}`Chapter 7 <compare>` compares the questions each method family answers,
without ranking the methods.

(wic-calibration)=

## Calibration is not accuracy

**Accuracy** asks how often the predicted class is right. **Calibration** asks
whether the probabilities mean what they say: among the cases given about 0.7,
about 70% should turn out positive. The two are different properties.

- A model can be **accurate but miscalibrated**: it picks the right class most
  of the time, while its probabilities are too extreme or too cautious. Modern
  neural networks are a well-documented example (Guo et al., 2017).
- A model can be **calibrated but of little use**: a model that gives every
  case the overall share of positives as its probability is calibrated, yet it
  cannot tell one case from another.

Calibration concerns probability forecasts over many cases and says nothing
about whether one individual prediction is correct. It does not guarantee
improved accuracy. {doc}`Chapter 4 <foundations/concepts/calibration_methods>`
explains how CE calibrates.

(wic-adds)=

## What CE adds

CE changes the order of the work: it **calibrates first, then explains the
calibrated output**. Four ideas carry the whole library.

- **Calibration on held-out data.** Part of the labelled data becomes a
  *calibration set* that the model never trains on, so CE can learn how the
  model's outputs relate to real outcomes on unseen cases. Classification uses
  Venn–Abers predictors; regression uses conformal predictive systems. CE wraps
  the trained model; it does not change or retrain it.
- **Uncertainty for every prediction.** Request lower and upper values with
  `uq_interval=True`. What they mean depends on the task: bounds for a
  probability in classification, a prediction interval for a numeric target in
  regression.
- **Factual explanations.** For each feature, a rule that holds for the case
  (such as `worst concave points > 0.14`) and a *feature weight*: how much the
  calibrated prediction differs when the feature is in the other range, with an
  uncertainty interval for that weight.
- **Alternative explanations.** For a condition the case does not meet, the
  calibrated prediction CE would report if it held instead, with its own
  uncertainty interval.

CE offers three output modes for two prediction tasks: classification (binary
and multiclass), interval regression ("where will the value fall?") and
probabilistic regression ("how likely is the value to be at or below a
threshold?"). {doc}`Chapter 2 <get-started/ce-tasks-and-modes>` helps you choose.

(wic-example)=

### One example

A model flags breast-tumour samples as *malignant* or *benign* from 30
measurements of cell nuclei. (This is an educational example on a public
dataset, not clinical decision support.) For one sample, the random forest's raw
score that the case is benign is 0.16. After calibration, CE reports a
probability of 0.286 with the range [0.167, 0.333], so the predicted class is
malignant. Rounded, here is what the model alone gives, and what CE adds.

:::{div} ce-table-compact
| Question | The model alone | With CE |
|---|---|---|
| What is predicted? | *malignant* | *malignant*, with a calibrated probability of *benign* of 0.29, between 0.17 and 0.33 |
| Why? | — | The strongest reason is `worst concave points > 0.14`: with typical values below 0.14 instead, the calibrated probability of *benign* would be about 0.19 higher |
| What would change it? | — | If `worst concave points` were below 0.14, the calibrated probability of *benign* would be about 0.48 |
:::

```{raw} html
<figure class="ce-figure ce-figure--compact">
  <a href="_static/figures/ce-reading-an-output.svg" title="Open the figure at full size">
    <img src="_static/figures/ce-reading-an-output.svg" width="480" height="572" alt="Three panels. 1, calibrated prediction: the calibrated probability of benign is 0.29, with a range from 0.17 to 0.33, all below 0.5, so the label is malignant. 2, factual rule worst concave points greater than 0.14: weight minus 0.19, with a range from minus 0.31 to minus 0.05, all below 0, so this condition lowers the probability of benign. 3, alternative worst concave points below 0.14: the calibrated probability of benign would be 0.48, with a range from 0.33 to 0.60, instead of 0.29 now; this describes how the model would respond, not a recommended action.">
  </a>
  <figcaption>Reading a CE output for the example case: the prediction, one factual rule and one alternative, each with its uncertainty interval.</figcaption>
</figure>
```

Read the panels from top to bottom. Panel 1 places the probability of *benign*
on a 0-to-1 scale; its estimate and interval lie below the 0.5 decision
boundary. Panel 2 switches to a weight scale centred on zero: the negative
weight and interval describe a condition associated with a lower calibrated
probability of *benign*. Panel 3 returns to the probability scale for the
opposite condition; its interval crosses 0.5 even though its estimate does not.
None of this is causal: it describes how the **model** responds.
{doc}`CE by example <get-started/ce-by-example>` follows this case step by step
without code; the {doc}`Python walkthrough <get-started/quickstart_walkthrough>`
produces the same numbers with code.

(wic-history)=

## How CE was developed

CE grew out of a research question: does calibrating a model improve the
quality of its explanations? The originating study (Löfström et al.,
*Annals of Mathematics and Artificial Intelligence*, first published online in
2023) and the doctoral dissertation *Trustworthy explanations* (H. Löfström,
2023) led to the method and the library. Each later step added a capability that
is now part of the software:

:::{div} ce-table-compact
| Step | Publication | What it added |
|---|---|---|
| Classification | Löfström et al. (2024), *Expert Systems with Applications* | Calibrated factual explanations with uncertainty for binary classification, and alternative explanations ("counterfactuals" in the title) |
| Regression | Löfström et al. (2025), *Machine Learning* | Interval regression with conformal predictive systems, and probabilistic regression for threshold events |
| Multiclass | Löfström, Löfström and Johansson (2024), *COPA*; Hanna and Löfström (2026), *COPA* | Explanations for more than two classes |
| Conditional | Löfström and Löfström (2024), *xAI 2024* | Mondrian (conditional) calibration for groups |
| Ensured | Löfström, Löfström and Hallberg Szabadváry (2024), arXiv preprint | Alternatives that reduce epistemic uncertainty |
| Fast | Löfström et al. (2026), *xAI 2025* | A faster explanation algorithm |
| Guarded | Löfström, Hjort and Löfström (2026), *COPA* | Conformal-style filtering of rule conditions to the data distribution |
:::

Full references, reproduction material and the survey of uncertainty-aware
explainable AI (Löfström et al., 2026) are on the {doc}`citation page <citing>`.

(wic-guarantees)=

## What CE guarantees, and what it does not

CE's guarantees are **statistical**, depend on **stated assumptions**, and
differ by mode. The central assumption is that the calibration cases and the
new cases are *exchangeable*: reordering them leaves their joint distribution
unchanged, as with independent draws from one stable population.

CE does **not** provide:

- A guarantee for any single individual case: a narrow interval does not make
  a prediction correct.
- Guarantees after the data change (drift, a new population, a new period):
  recalibrate on recent data.
- Causal statements: explanations describe the **model**, not what would
  happen if the world changed.
- Formal per-feature guarantees for explanation ranges.

{doc}`Chapter 6 <foundations/concepts/calibrated_interval_semantics>` is the
canonical statement of all guarantees, assumptions and non-guarantees, mode by
mode, including the wording still under review by the CE authors.

(wic-fit)=

## When CE is a good fit

The list below describes situations where CE's outputs can be used. It is not
a list of demonstrated benefits: the published evaluations are on the
{doc}`citation page <citing>`, and whether CE helps in your own setting is
something to measure ({doc}`practitioner/evaluate_ce`).

CE fits when:

- decisions are made about **individual cases** and someone needs to judge how
  far to trust each prediction;
- you can set aside **labelled data the model was not trained on** for
  calibration, with the same features as new cases;
- the model has a scikit-learn-style interface (`fit`, `predict`, and
  `predict_proba` for classification);
- the people using the predictions need **reasons** they can check against
  their own knowledge, with an indication of how firm those reasons are.

Points to plan for:

- **Calibration data.** Labelled data must be held out from training, so less
  data is left for training the model itself.
- **Computation.** An explanation asks the calibrated model for many extra
  predictions per explained case (one set per feature), so explaining many
  cases takes longer than predicting them; see
  [performance tuning](foundations/how-to/tune_runtime_performance.md).
- **Data that change over time.** If the population or process changes, the
  calibration may no longer apply; recalibrate on recent data.
- **Not a replacement for evaluation.** CE does not make a weak model accurate
  or tell you whether it is accurate enough; evaluate that separately.

(wic-compare)=

## How CE relates to other methods

Feature-attribution methods such as SHAP and LIME explain a model's own output;
conformal prediction packages give prediction sets or intervals without
feature-level explanations; CE gives calibrated predictions and rule-based
explanations, each with uncertainty. These are differences in **purpose**, not
in performance. {doc}`Chapter 7 <compare>` sets them side by side.

<span id="where-to-go-next"></span><span id="interpreting-a-concrete-ce-output"></span>




<!-- learn-ce:bottom -->

(learn-ce-ch1-in-the-software)=
## In the software

Every CE workflow starts from one wrapper, `WrapCalibratedExplainer`: `fit` (or wrap an already fitted model), `calibrate` on held-out labelled data, then `predict_proba` or `predict` with `uq_interval=True`, `explain_factual` and `explore_alternatives`.

See the calls side by side in the {doc}`Quick API <get-started/quick_api>`, or run them in {doc}`Your first CE explanation in Python <get-started/first-explanation-python>`.

(learn-ce-ch1-check-yourself)=
## Check yourself

:::{dropdown} A classifier is right 95 % of the time. Are its probabilities calibrated?
Not necessarily. Accuracy counts correct labels; calibration asks whether, among cases given probability 0.7, about 70 % turn out positive. A model can be accurate and miscalibrated.
:::

:::{dropdown} Why must the calibration data be held out from training?
The model has already fitted the training data, so its outputs there are optimistic. Only cases the model has not seen show how its outputs relate to real outcomes.
:::

:::{dropdown} Does a narrow range mean the prediction is correct?
No. A range is a statement about many cases under stated assumptions; a case with a narrow range can still turn out differently.
:::

**Next chapter (2 of 7):** {doc}`Tasks, data roles and modes <get-started/ce-tasks-and-modes>`.

<!-- /learn-ce:bottom -->

## References

- Guo, C., Pleiss, G., Sun, Y., and Weinberger, K. Q. (2017).
  [On calibration of modern neural networks](https://proceedings.mlr.press/v70/guo17a.html).
  *Proceedings of the 34th International Conference on Machine Learning*,
  PMLR 70, 1321–1330.
- Löfström, H., Löfström, T., Johansson, U., and Sönströd, C. (2024).
  [Calibrated explanations: with uncertainty information and counterfactuals](https://doi.org/10.1016/j.eswa.2024.123154).
  *Expert Systems with Applications*, 246, 123154.
- Löfström, T., Löfström, H., Johansson, U., Sönströd, C., and Matela, R.
  (2025). [Calibrated explanations for regression](https://doi.org/10.1007/s10994-024-06642-8).
  *Machine Learning*, 114, 100.
- Vovk, V., and Petej, I. (2014). Venn–Abers predictors. *Proceedings of the
  30th Conference on Uncertainty in Artificial Intelligence*.
  [arXiv:1211.0025](https://arxiv.org/abs/1211.0025).
- Vovk, V., Shen, J., Manokhin, V., and Xie, M. (2019). Nonparametric
  predictive distributions based on conformal prediction. *Machine Learning*,
  108, 445–474. [doi:10.1007/s10994-018-5755-8](https://doi.org/10.1007/s10994-018-5755-8).
