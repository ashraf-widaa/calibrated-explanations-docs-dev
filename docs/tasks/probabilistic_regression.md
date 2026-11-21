# Probabilistic (Thresholded) Regression

Probabilistic regression allows you to ask probability questions about a real-valued target (e.g., "What is the probability the house price <= 5 million?").

This is technically implemented as **Thresholded Regression**: you supply a `threshold`, and CE returns the calibrated probability that the outcome satisfies that threshold condition.

<span id="probabilistic-or-thresholded-regression-semantics-note"></span>

## Probabilistic regression semantics note

- **Calibration prerequisites**: fit on `x_proper, y_proper` and calibrate on held-out `x_cal, y_cal`.
- **Mode-specific guarantees**: threshold queries return event probabilities and ranges from CPS scores followed by Venn–Abers; the exact validity statement remains under author review (SR-15).
- **Calibration split**: threshold queries randomly split the calibration set into two
  halves (seeded). One half fits the CPS that scores the threshold event; the other half
  calibrates those scores with Venn–Abers. Each step therefore uses about half of the
  calibration cases, and with Mondrian `bins` each group's cases are divided at random
  between the two halves. Interval regression uses the full calibration set.
- **Assumptions**: exchangeability under the method-specific calibration protocol; the alternative distribution-match wording remains under author review (SR-01).
- **Explicit non-guarantees**: no guarantee under drift or causal actionability from threshold probabilities.
- **Explanation-envelope limits**: feature-level probability shifts summarize model behavior under perturbation.
- **Formal semantics**: {doc}`../foundations/concepts/calibrated_interval_semantics`.
- **How CE computes these outputs**: {doc}`../foundations/concepts/calibration_methods`.

## Supported signatures

| Method | Description |
| :--- | :--- |
| `predict_proba(x, threshold=t)` | Threshold probability P(y <= t) |
| `predict_proba(x, threshold=(low, high))` | Interval event probability P(low < y <= high) |
| `predict_proba(x, uq_interval=True, ...)` | Probability + uncertainty interval |
| `explain_factual(x, threshold=...)` | Explains why the specific threshold condition is met |

> Note: Returns P(y <= t) for scalar thresholds and P(low < y <= high) for interval thresholds.

## Examples

### 1. Threshold probability (Scalar threshold)

```python
# Probability that y is at or below 150
probs, (low_p, high_p) = explainer.predict_proba(
    x_test,
    threshold=150,
    uq_interval=True
)
print(f"P(y <= 150): {probs[0, 1]}  Confidence: [{low_p[0]}, {high_p[0]}]")
```

`predict_proba(..., threshold=...)` returns an `(n, 2)` probability array. Column `1`
contains the queried event probability and column `0` contains its complement.

### 2. Interval event probability (Range threshold)

Calculate the probability that the true value lies **inside** a specific user-defined range.

```python
# Probability that y is between 100 and 200
probs, (low_p, high_p) = explainer.predict_proba(
    x_test,
    threshold=(100, 200),
    uq_interval=True
)
print(f"P(100 < y <= 200): {probs[0, 1]}")
```

### 3. Explaining the probability

You can generate feature rules explaining exactly why the probability is high or low for your chosen threshold.

```python
# Why is P(y <= 150) so high (or low)?
explanation = explainer.explain_factual(
    x_test,
    threshold=150,
)
```

## Key parameters

- **`threshold`**:
  - Scalar `t`: the event *y ≤ t*; its calibrated probability is in column 1 of the result.
  - Tuple `(low, high)`: treated as an interval containment query.
- **`uq_interval`**: Also returns lower and upper bounds for the calibrated event
  probability. *How to describe the source of this uncertainty (aleatoric or
  epistemic) is under review by the CE authors.*

## Go further

- Executable demo: [demo_probabilistic_regression.ipynb](https://github.com/Moffran/calibrated_explanations/blob/main/notebooks/core_demos/demo_probabilistic_regression.ipynb) (ran without errors with CE 1.1.0.dev0, this Beta's source, on 2026-11-16)
- Full signatures: {doc}`WrapCalibratedExplainer API reference <../_autosummary/calibrated_explanations.core.WrapCalibratedExplainer>`
- Check CE on your own data: {doc}`../practitioner/evaluate_ce`
