"""Insert or refresh the "Learn CE" chapter frame on the seven chapter pages.

Every chapter of the Learn CE tutorial shares one frame, so the tutorial reads as
one sequence while each concept keeps a single canonical page:

- top: a chapter bar (``nav.ce-journey``), "In this chapter" goals and
  "Before you start";
- bottom: "In the software" (the calls and the user-guide pages that apply the
  chapter), "Check yourself" questions with answers, and the next chapter.

The frame is delimited by HTML comments, so running the script again replaces it
instead of adding a second copy. Run from the repository root::

    python scripts/docs/learn_ce_chapters.py
"""

from __future__ import annotations

import posixpath
import re
from html import escape
from pathlib import Path

DOCS = Path(__file__).resolve().parents[2] / "docs"
TOP_START, TOP_END = "<!-- learn-ce:top -->", "<!-- /learn-ce:top -->"
BOTTOM_START, BOTTOM_END = "<!-- learn-ce:bottom -->", "<!-- /learn-ce:bottom -->"

CHAPTERS = [
    {
        "page": "what-is-ce",
        "short": "Why CE",
        "title": "Why CE was developed",
        "minutes": 15,
        "goals": [
            "explain why a model score, and an explanation of that score, are not enough when someone acts on one prediction;",
            "distinguish calibration from accuracy;",
            "name what CE adds to a trained model and when it fits a task;",
            "place CE in the research it comes from.",
        ],
        "before": "No prerequisites. If *feature*, *target* or *test set* are new, read {doc}`Machine-learning essentials <get-started/ml-foundations>` first.",
        "software": [
            "Every CE workflow starts from one wrapper, `WrapCalibratedExplainer`: `fit` (or wrap an already fitted model), `calibrate` on held-out labelled data, then `predict_proba` or `predict` with `uq_interval=True`, `explain_factual` and `explore_alternatives`.",
            "See the calls side by side in the {doc}`Quick API <get-started/quick_api>`, or run them in {doc}`Your first CE explanation in Python <get-started/first-explanation-python>`.",
        ],
        "check": [
            ("A classifier is right 95 % of the time. Are its probabilities calibrated?",
             "Not necessarily. Accuracy counts correct labels; calibration asks whether, among cases given probability 0.7, about 70 % turn out positive. A model can be accurate and miscalibrated."),
            ("Why must the calibration data be held out from training?",
             "The model has already fitted the training data, so its outputs there are optimistic. Only cases the model has not seen show how its outputs relate to real outcomes."),
            ("Does a narrow range mean the prediction is correct?",
             "No. A range is a statement about many cases under stated assumptions; a case with a narrow range can still turn out differently."),
        ],
    },
    {
        "page": "get-started/ce-tasks-and-modes",
        "short": "Tasks & modes",
        "title": "Tasks, data roles and modes",
        "minutes": 15,
        "goals": [
            "tell a classification task from a regression task;",
            "choose the CE mode for your question: classification, interval regression or probabilistic regression;",
            "keep the roles of the proper training, calibration and test data apart;",
            "find which capabilities each mode supports.",
        ],
        "before": "Chapter 1. Readers new to machine learning can take {doc}`Machine-learning essentials <ml-foundations>`, which this chapter builds on.",
        "software": [
            "Classification: `predict_proba(x, uq_interval=True)`. Interval regression: `predict(x, uq_interval=True)`, with `low_high_percentiles` to choose the interval. Probabilistic regression: `predict_proba(x, threshold=t, uq_interval=True)`, with `t` in the target's units.",
            "Worked code for each mode: the {doc}`classification tutorial <quickstart_classification>` and the {doc}`regression tutorial <quickstart_regression>`.",
        ],
        "check": [
            ("A model predicts house prices. You need the probability that a price is at most $300,000. Which mode?",
             "Probabilistic regression: the same regression model, queried with a threshold `t` in the target's units, returns a calibrated event probability P(Y ≤ t) with bounds."),
            ("Is probabilistic regression a different kind of model?",
             "No. Only the question asked of the regression model changes, by passing `threshold`."),
            ("Which data set may the model be trained on?",
             "Only the proper training set. Calibration data and test data must stay unseen by the model, and the test data must also stay unused by calibration."),
        ],
    },
    {
        "page": "foundations/concepts/ce_workflow",
        "short": "Workflow",
        "title": "The CE workflow",
        "minutes": 20,
        "goals": [
            "trace a prediction from fitting through calibration to explanation;",
            "say which statistical method CE uses for each mode;",
            "construct a factual feature weight from two calibrated predictions;",
            "state what the reported ranges rest on.",
        ],
        "before": "Chapters 1 and 2.",
        "software": [
            "The workflow maps onto four calls: `fit`, `calibrate`, a prediction call and an explanation call. An explanation call computes its own calibrated prediction; it does not need a prediction call first.",
            "Apply the workflow to your own data with {doc}`Apply CE to your own data <../../get-started/apply-to-your-data>`; inside a scikit-learn pipeline, use {doc}`Integrate with pipelines <../how-to/integrate_with_pipelines>`.",
        ],
        "check": [
            ("In the worked example the calibrated probability of *benign* is 0.286, and 0.476 with `worst concave points` in the other range. What is the factual weight?",
             "0.286 − 0.476 = −0.190: the condition lowers the calibrated probability of *benign* by about 0.19."),
            ("Does a factual weight describe a cause?",
             "No. It compares the model's calibrated responses with the feature in different ranges; it describes the model, not the world."),
        ],
    },
    {
        "page": "foundations/concepts/calibration_methods",
        "short": "Calibration",
        "title": "How CE calibrates",
        "minutes": 40,
        "goals": [
            "explain how a Venn–Abers predictor turns a classifier's scores into a pair of probabilities and one merged probability;",
            "explain how a conformal predictive system turns regression residuals into a predictive distribution;",
            "follow how probabilistic regression combines the two;",
            "state the assumptions each method needs.",
        ],
        "before": "Chapters 2 and 3. Basic probability (frequencies, quantiles) helps; the notation is defined at the start.",
        "software": [
            "Calibration happens in `calibrate`. Options that change it: `bins` for Mondrian (conditional) calibration and a difficulty estimator for regression; see the {doc}`parameter reference <parameter-reference>`, {doc}`conditional calibration <../how-to/conditional_calibration>` and {doc}`normalisation and difficulty estimation <../../practitioner/advanced/normalization-guide>`.",
            "To check calibration on your own held-out data, use {doc}`Evaluate CE <../../practitioner/evaluate_ce>`.",
        ],
        "check": None,  # the page has its own Exercises section
        "check_note": "Work through the {ref}`exercises at the end of this chapter <calibration-methods-exercises>`.",
    },
    {
        "page": "foundations/concepts/alternatives",
        "short": "Explanations",
        "title": "Factual and alternative explanations",
        "minutes": 20,
        "goals": [
            "read a factual explanation: rule, feature weight and its uncertainty interval;",
            "read an alternative explanation: rule, prediction and its uncertainty interval;",
            "select kinds of alternative with the library's filters, and recognise potential and ensured alternatives;",
            "say what neither kind of explanation establishes.",
        ],
        "before": "Chapter 3.",
        "software": [
            "`explain_factual(x)` and `explore_alternatives(x)` return explanation collections; `get_rules()` gives each rule's values, and `plot()` draws them. Alternatives can be filtered with `semi_explanations()`, `counter_explanations()`, `super_explanations()` and `ensured_explanations()`.",
            "Recipes: {doc}`plot explanations <../how-to/plot_with_plotspec>`, {doc}`turn them into text <../how-to/to_narrative>`, {doc}`export them <../how-to/export_explanations>`; field by field: {doc}`How to read CE explanations <../how-to/interpret_explanations>`.",
        ],
        "check": [
            ("Which filter selects alternatives that still support the predicted class, but with a lower probability?",
             "`semi_explanations()`. `super_explanations()` selects those with a higher probability, and `counter_explanations()` those that no longer support the predicted class."),
            ("What makes an alternative *potential*?",
             "Its uncertainty interval spans the decision boundary (classification and probabilistic regression), or covers the base prediction (interval regression), so its direction relative to the current prediction is not settled."),
            ("A factual weight's interval crosses 0. What can you conclude?",
             "Not even the direction of that condition's effect on the calibrated prediction is established."),
        ],
    },
    {
        "page": "foundations/concepts/calibrated_interval_semantics",
        "short": "Guarantees",
        "title": "Guarantees, assumptions and limits",
        "minutes": 20,
        "goals": [
            "state what CE's output means in each mode, and under which assumptions it holds;",
            "list what CE does not guarantee, in every mode;",
            "recognise statements whose exact wording is still under review by the CE authors.",
        ],
        "before": "Chapters 2 to 5. Chapter 4 gives the methods these statements refer to.",
        "software": [
            "Assumptions are not checked by the library. Check calibration on your own held-out data with {doc}`Evaluate CE <../../practitioner/evaluate_ce>`; for groups with different behaviour, use {doc}`Mondrian calibration <../../practitioner/playbooks/mondrian-calibration>`; recalibrate when the data change.",
        ],
        "check": [
            ("Does CE's calibration still hold after the population changes?",
             "Not necessarily. The statements assume the calibration cases and new cases are exchangeable; after drift or a new population, recalibrate on recent data."),
            ("Do feature-weight intervals carry the same guarantee as prediction intervals?",
             "No. They are derived from calibrated outputs and do not inherit a formal per-feature guarantee."),
        ],
    },
    {
        "page": "compare",
        "short": "Other methods",
        "title": "CE and other methods",
        "minutes": 10,
        "goals": [
            "match a question to the kind of method designed to answer it;",
            "say how CE differs in purpose from SHAP, LIME, counterfactual methods and conformal prediction.",
        ],
        "before": "Chapters 1 and 5.",
        "software": [
            "Moving from SHAP or LIME? {doc}`Coming from SHAP or LIME <get-started/coming-from-shap-lime>` maps each familiar step to the CE call.",
        ],
        "check": [
            ("Do CE's factual weights add up to the prediction, as SHAP values do?",
             "No. CE weights compare calibrated predictions under different feature ranges; they are not an additive decomposition."),
        ],
    },
]


def rel(src_page: str, dst_page: str, ext: str = ".html") -> str:
    """Relative URL from one docs page to another."""
    return posixpath.relpath(dst_page + ext, posixpath.dirname(src_page) or ".")


def chapter_bar(n: int) -> str:
    src = CHAPTERS[n - 1]["page"]
    items = []
    for i, ch in enumerate(CHAPTERS, start=1):
        current = ' aria-current="step"' if i == n else ""
        items.append(
            f'<li{current}><a href="{rel(src, ch["page"])}"><span class="ce-journey-n">{i}</span>{escape(ch["short"])}</a></li>'
        )
    return (
        "```{raw} html\n"
        f'<nav class="ce-journey ce-chapters" aria-label="Learn CE, chapter {n} of {len(CHAPTERS)}"><ol>'
        + "".join(items)
        + "</ol></nav>\n```\n"
    )


def top_frame(n: int) -> str:
    ch = CHAPTERS[n - 1]
    hub = rel(ch["page"], "sections/understand-ce", "")
    goals = "\n".join(f"- {g}" for g in ch["goals"])
    return (
        f"{TOP_START}\n\n{chapter_bar(n)}\n"
        f"**{{doc}}`Learn CE <{hub}>`, chapter {n} of {len(CHAPTERS)}: {ch['title']} · about {ch['minutes']} minutes.**\n\n"
        f":::{{admonition}} In this chapter\n:class: ce-chapter-goals\n\nYou will be able to:\n\n{goals}\n\n"
        f"**Before you start:** {ch['before']}\n:::\n\n{TOP_END}\n"
    )


def bottom_frame(n: int) -> str:
    ch = CHAPTERS[n - 1]
    slug = f"learn-ce-ch{n}"
    parts = [f"{BOTTOM_START}\n\n({slug}-in-the-software)=\n## In the software\n\n"]
    parts.append("\n\n".join(ch["software"]) + "\n")
    parts.append(f"\n({slug}-check-yourself)=\n## Check yourself\n")
    if ch["check"]:
        for q, a in ch["check"]:
            parts.append(f"\n:::{{dropdown}} {q}\n{a}\n:::\n")
    else:
        parts.append(f"\n{ch['check_note']}\n")
    if n < len(CHAPTERS):
        nxt = CHAPTERS[n]
        parts.append(
            f"\n**Next chapter ({n + 1} of {len(CHAPTERS)}):** "
            f"{{doc}}`{nxt['title']} <{rel(ch['page'], nxt['page'], '')}>`.\n"
        )
    else:
        hub = rel(ch["page"], "sections/understand-ce", "")
        use = rel(ch["page"], "sections/in-practice", "")
        parts.append(
            f"\n**You have finished Learn CE.** Apply it with the user guide in "
            f"{{doc}}`Use CE <{use}>`, or return to the {{doc}}`chapter overview <{hub}>`.\n"
        )
    parts.append(f"\n{BOTTOM_END}\n")
    return "".join(parts)


def strip_frames(text: str) -> str:
    for start, end in ((TOP_START, TOP_END), (BOTTOM_START, BOTTOM_END)):
        text = re.sub(re.escape(start) + r".*?" + re.escape(end) + r"\n?", "", text, flags=re.S)
    return text


def insert(text: str, n: int) -> str:
    text = strip_frames(text)
    lines = text.split("\n")
    h1 = next(i for i, line in enumerate(lines) if line.startswith("# "))
    lines.insert(h1 + 1, "\n" + top_frame(n).rstrip("\n"))
    text = "\n".join(lines)
    # Bottom frame: before "## References" or a trailing toctree, else at the end.
    for marker in ("\n## References\n", "\n```{toctree}"):
        idx = text.rfind(marker)
        if idx != -1 and (marker != "\n```{toctree}" or text[idx:].count("\n## ") == 0):
            return text[:idx] + "\n" + bottom_frame(n) + text[idx:]
    return text.rstrip("\n") + "\n\n" + bottom_frame(n)


def main() -> None:
    for n, ch in enumerate(CHAPTERS, start=1):
        path = DOCS / f"{ch['page']}.md"
        path.write_text(insert(path.read_text(encoding="utf-8"), n), encoding="utf-8", newline="\n")
        print("framed", path.relative_to(DOCS))


if __name__ == "__main__":
    main()
