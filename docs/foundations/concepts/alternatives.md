# Factual and alternative explanations

<!-- learn-ce:top -->

```{raw} html
<nav class="ce-journey ce-chapters" aria-label="Learn CE, chapter 5 of 7"><ol><li><a href="../../what-is-ce.html"><span class="ce-journey-n">1</span>Why CE</a></li><li><a href="../../get-started/ce-tasks-and-modes.html"><span class="ce-journey-n">2</span>Tasks &amp; modes</a></li><li><a href="ce_workflow.html"><span class="ce-journey-n">3</span>Workflow</a></li><li><a href="calibration_methods.html"><span class="ce-journey-n">4</span>Calibration</a></li><li aria-current="step"><a href="alternatives.html"><span class="ce-journey-n">5</span>Explanations</a></li><li><a href="calibrated_interval_semantics.html"><span class="ce-journey-n">6</span>Guarantees</a></li><li><a href="../../compare.html"><span class="ce-journey-n">7</span>Other methods</a></li></ol></nav>
```

**{doc}`Learn CE <../../sections/understand-ce>`, chapter 5 of 7: Factual and alternative explanations · about 20 minutes.**

:::{admonition} In this chapter
:class: ce-chapter-goals

You will be able to:

- read a factual explanation: rule, feature weight and its uncertainty interval;
- read an alternative explanation: rule, prediction and its uncertainty interval;
- select kinds of alternative with the library's filters, and recognise potential and ensured alternatives;
- say what neither kind of explanation establishes.

**Before you start:** Chapter 3.
:::

<!-- /learn-ce:top -->

<span id="alternative-explanations-and-ensured-filters"></span>




CE explains one prediction in two complementary ways. A **factual
explanation** says *which of this case's own feature values move the
calibrated prediction, and by how much*. An **alternative explanation** asks
*what would the calibrated prediction be if one feature had a value in a
different range?* Both are local: they describe one case. Both are computed
from the calibrated model, and both report an uncertainty interval.

Semantics and non-guarantees are defined in
{doc}`chapter 6 <calibrated_interval_semantics>`.

(factual-explanations)=
## Factual explanations

A factual explanation is a list of **rules**, one per feature, each with a
**feature weight** and an **uncertainty interval** for that weight.

- **Rule.** A condition that is true for the case, such as
  `worst concave points > 0.14`. CE derives the split points from the
  calibration data.
- **Feature weight.** The difference between the case's calibrated prediction
  and the calibrated prediction obtained when typical calibration values from
  the other side of the condition are substituted for the case's value. A
  positive weight means the condition raises the calibrated prediction (the
  probability of the explained class, the event probability, or the predicted
  value); a negative weight lowers it.
- **Uncertainty interval of the weight.** The lower and upper weight, derived
  from the lower and upper calibrated predictions. If the interval crosses 0,
  not even the direction of the condition is established.

{ref}`Chapter 3 <ce-workflow-explanations>` builds one weight step by step:
for the breast-tumour case, 0.286 − 0.476 = −0.190.

Three properties distinguish CE's weights from feature attributions such as
SHAP values:

1. **Not additive.** The weights compare calibrated predictions under
   different conditions; they do not sum to the prediction.
2. **Calibrated.** They are computed from the calibrated model, not from the
   raw model score.
3. **With uncertainty.** Each weight has an interval. These intervals are
   derived from calibrated outputs; they do not inherit a formal guarantee.

Like alternatives, factual explanations describe the **model**: a weight is not
the causal effect of the feature on the outcome. Every field of a factual
record and plot is explained in
{doc}`How to read CE explanations <../how-to/interpret_explanations>`.

## What an alternative is

For each feature, CE splits the feature's values into ranges using the
calibration data. For classification, alternatives use finer ranges than
factual rules: a small entropy-based decision tree gives up to eight ranges
per feature. For every range the case is **not** in, CE substitutes typical
calibration values from that range into the case, asks the calibrated model
again, and reports the resulting calibrated prediction with its lower and
upper value. Each such row is one alternative: a condition, such as
`worst concave points < 0.14`, and the prediction the model would give under
it.

Alternatives can move the prediction in either direction. They describe the
**model's** behaviour in a different scenario; they do not say that changing
the real-world quantity would change the outcome.

## Generate and read alternatives

The example is the case followed in the
{doc}`Quick Start walkthrough <../../get-started/quickstart_walkthrough>`:
a random forest classifying breast-tumour samples, with the probability of
*benign* as the calibrated output.

```python
import warnings

import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

from calibrated_explanations import WrapCalibratedExplainer

warnings.simplefilter("ignore")
data = load_breast_cancer()
X_train, X_test, y_train, y_test = train_test_split(
    data.data, data.target, test_size=0.2, stratify=data.target, random_state=42
)
X_proper, X_cal, y_proper, y_cal = train_test_split(
    X_train, y_train, test_size=0.25, stratify=y_train, random_state=42
)
explainer = WrapCalibratedExplainer(RandomForestClassifier(n_estimators=100, random_state=42))
explainer.fit(X_proper, y_proper)
explainer.calibrate(X_cal, y_cal, feature_names=list(data.feature_names))

alternatives = explainer.explore_alternatives(X_test[2:3])
alt0 = alternatives[0]
rules = alt0.get_rules()
base = alt0.prediction["predict"]
order = np.argsort(-np.abs(np.asarray(rules["predict"], dtype=float) - base))[:3]
print(f"Current calibrated P(benign): {base:.3f}")
for i in order:
    print(f"{rules['rule'][i]:<30} {rules['predict'][i]:.3f}  "
          f"[{rules['predict_low'][i]:.3f}, {rules['predict_high'][i]:.3f}]")
```

```text
Current calibrated P(benign): 0.286
worst concave points < 0.14    0.476  [0.333, 0.600]
worst area > 853.50            0.143  [0.000, 0.167]
worst concavity > 0.35         0.151  [0.000, 0.178]
```

**Reading it.**

- The case's calibrated probability of *benign* is 0.286, so the model
  predicts *malignant*.
- If `worst concave points` were below 0.14, the calibrated probability would
  be 0.476, with a range of 0.333 to 0.600. The estimate stays below 0.5, but
  the range spans 0.5: in that scenario the output would no longer clearly
  favour either class.
- The next two alternatives **lower** the probability: they show conditions
  under which the model would be even more inclined towards *malignant*.

**The link to the factual explanation.** The factual weight of
`worst concave points > 0.14` for this case is −0.190, which is
0.286 − 0.476: the factual weight compares the case with typical values from
the other side of the split, which is exactly the first alternative here.

**The ranges shown for scenarios** are averages of Venn–Abers bounds over the
substituted values. They are not the calibrated range of the case itself and
do not carry its guarantee.

For probabilistic regression, pass the same `threshold` as for prediction:

```{code-block} python
alternatives = explainer.explore_alternatives(X_query, threshold=150.0)
```

<span id="ensured-filters"></span>

(alternative-kinds)=
## Selecting kinds of alternative

CE's alternative objects provide filters that select alternatives by how they
relate to the current prediction. The table describes what each filter
selects, as stated in the library's docstrings
(`calibrated_explanations.explanations`).

:::{div} ce-table-compact
| Filter | Classification and probabilistic regression | Interval regression |
|---|---|---|
| `semi_explanations()` | Rules that still support the predicted class, with a lower probability | Rules with a lower predicted value |
| `counter_explanations()` | Rules that do not support the predicted class | Rules with a lower predicted value (the same set as `semi_explanations()`) |
| `super_explanations()` | Rules that support the predicted class with a higher probability | Rules with a higher predicted value |
:::

*The names of these kinds of explanation and their definitions await a ruling
by the CE authors*, so these pages describe the filters but do not yet define
the terms (semi-, counter- and super-explanations, and Pareto explanations)
in the glossary.

Two further properties cut across these filters:

- **Potential.** The alternative's uncertainty interval spans the decision
  boundary (classification and probabilistic regression) or covers the
  current prediction (interval regression), so its relation to the current
  prediction is not settled. The filters include potential alternatives by
  default (`include_potential=True`).
- **Ensured.** The alternative's uncertainty interval is no wider than that of
  the current prediction: under that condition, the model would be no more
  uncertain. `ensured_explanations()` selects them, and each kind's filter
  accepts `only_ensured=True`. Ensured explanations come from Löfström,
  Löfström and Hallberg Szabadváry (2024), *Ensured: explanations for
  decreasing the epistemic uncertainty in predictions*.

`pareto_explanations()` keeps the alternatives on the Pareto frontier of
predicted output and, by default, uncertainty-interval width. The
{doc}`ensured explanations playbook <../../practitioner/playbooks/ensured-explanations>`
shows how to use the filters together.

## Plotting and conjunctions

```python
alt0.add_conjunctions(n_top_features=5, max_rule_size=2)
alt0.plot(style="triangular", show=False)
```

`add_conjunctions` adds rules that combine conditions on more than one
feature. Their values are computed differently from single-feature rules:
compare conjunctions with each other, not with single rules. *How to read
them is under review by the CE authors.*

## What alternatives do not tell you

- They are not causal: they describe how the model responds to a changed
  input, not what would happen if the case changed in reality.
- They are not recommendations: a scenario may be impossible or undesirable
  in practice.
- They say nothing about other cases; each set of alternatives belongs to one
  case.

## Related pages

- {doc}`../../practitioner/playbooks/ensured-explanations`
- {doc}`../how-to/interpret_explanations`
- {doc}`guarded_explanations`
- Löfström, H., Löfström, T., Johansson, U., and Sönströd, C. (2024).
  [Calibrated explanations: with uncertainty information and counterfactuals](https://doi.org/10.1016/j.eswa.2024.123154).
  *Expert Systems with Applications*, 246, 123154.

<!-- learn-ce:bottom -->

(learn-ce-ch5-in-the-software)=
## In the software

`explain_factual(x)` and `explore_alternatives(x)` return explanation collections; `get_rules()` gives each rule's values, and `plot()` draws them. Alternatives can be filtered with `semi_explanations()`, `counter_explanations()`, `super_explanations()` and `ensured_explanations()`.

Recipes: {doc}`plot explanations <../how-to/plot_with_plotspec>`, {doc}`turn them into text <../how-to/to_narrative>`, {doc}`export them <../how-to/export_explanations>`; field by field: {doc}`How to read CE explanations <../how-to/interpret_explanations>`.

(learn-ce-ch5-check-yourself)=
## Check yourself

:::{dropdown} Which filter selects alternatives that still support the predicted class, but with a lower probability?
`semi_explanations()`. `super_explanations()` selects those with a higher probability, and `counter_explanations()` those that no longer support the predicted class.
:::

:::{dropdown} What makes an alternative *potential*?
Its uncertainty interval spans the decision boundary (classification and probabilistic regression), or covers the base prediction (interval regression), so its direction relative to the current prediction is not settled.
:::

:::{dropdown} A factual weight's interval crosses 0. What can you conclude?
Not even the direction of that condition's effect on the calibrated prediction is established.
:::

**Next chapter (6 of 7):** {doc}`Guarantees, assumptions and limits <calibrated_interval_semantics>`.

<!-- /learn-ce:bottom -->
