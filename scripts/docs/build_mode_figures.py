"""Build the three mode figures in ``docs/_static/figures``.

Writes, for each output mode (classification, interval, event), a desktop figure
``ce-mode-<mode>.svg`` and a phone figure ``ce-mode-<mode>-narrow.svg``. They are
shown under "Step 2: pick the mode" in ``docs/get-started/ce-tasks-and-modes.md``.
Adapted from the workflow figure family of the ce_doc_beta review version, with the
threshold t placed in the query: CE calibrates P(Y <= t) for the requested t.

Layout rules, so the figures stay readable:

- The query (new-case features, plus the threshold or percentiles where the mode
  needs one) flows *into* the calibrated system; prediction information and
  explanations both flow *out* of it. In CE the threshold ``t`` and the interval
  percentiles are arguments of the prediction or explanation call, so they belong
  to the query, not to calibration.
- No two connections share a line segment unless they end at the same box.
- Every arrow and border stays at least 4 units inside the viewBox, and each
  figure ends where its content ends.

Blue boxes are conventional steps and inputs; orange boxes are added by CE. The
background is transparent.

Run from the repository root::

    python scripts/docs/build_mode_figures.py
"""

from __future__ import annotations

from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "docs" / "_static" / "figures"

BLUE = {"fill": "#dbeafe", "stroke": "#2563eb", "text": "#1e3a8a"}
ORANGE = {"fill": "#ffedd5", "stroke": "#ea580c", "text": "#7c2d12"}
GREY_LINE = "#64748b"
ORANGE_LINE = "#ea580c"
FONT = "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"

DEFS = (
    '<defs>'
    '<marker id="b" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
    f'<path d="M0 0L10 5L0 10Z" fill="{GREY_LINE}"/></marker>'
    '<marker id="o" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
    f'<path d="M0 0L10 5L0 10Z" fill="{ORANGE_LINE}"/></marker>'
    '</defs>'
)

# Mode content: (title, alt-style description, boxes). Each box is (heading, lines).
MODES = {
    "classification": {
        "title": "Classification workflow",
        "desc": (
            "Classification. A fitted classifier and separate labelled calibration data "
            "feed Venn–Abers calibration. A query with new-case features, and no target, "
            "goes to the calibrated system, which returns the class with probability "
            "bounds and factual or alternative explanations in class-probability terms."
        ),
        "data": ("Classifier + calibration data", ["Class labels; fixed fitted model."]),
        "method": ("Venn–Abers calibration", ["Calibrated class probabilities."]),
        "query": ("Query: new-case features", ["No target is needed."]),
        "pred": ("Class + probability bounds", ["Probability scale, 0 to 1.", "Not a target-value interval."]),
        "expl": ("Factual and alternatives", ["Factual: class-probability weights.", "Alternatives: class probabilities", "with bounds."]),
        "m_pred": (["Class +", "probability bounds"], ["Probability scale,", "0 to 1."]),
        "m_expl": (["Factual and", "alternatives"], ["Weights and", "probabilities,", "with ranges."]),
    },
    "interval": {
        "title": "Interval regression workflow",
        "desc": (
            "Interval regression. A fitted regressor and separate labelled calibration data "
            "feed a conformal predictive system. A query with new-case features and the "
            "requested percentiles goes to the calibrated system, which returns a value with "
            "a prediction interval in the target's units and factual or alternative "
            "explanations in the same units."
        ),
        "data": ("Regressor + calibration data", ["Numeric target; fixed fitted model."]),
        "method": ("Conformal predictive system", ["Calibrated predictive distribution."]),
        "query": ("Query: new-case features", ["+ percentiles, for example 5 and 95."]),
        "pred": ("Value + prediction interval", ["In the target's units.", "Coverage needs stated conditions."]),
        "expl": ("Factual and alternatives", ["Factual: weights in target units.", "Alternatives: values with", "intervals."]),
        "m_pred": (["Value + prediction", "interval"], ["In the target's", "units."]),
        "m_expl": (["Factual and", "alternatives"], ["Weights and", "values, in", "target units."]),
    },
    "event": {
        "title": "Event-probability regression workflow",
        "desc": (
            "Event-probability regression. A fitted regressor and separate labelled "
            "calibration data are calibrated with a conformal predictive system. A query "
            "with new-case features and a threshold t, in the target's units, goes to the "
            "calibrated system; for that threshold, CE turns the conformal scores into a "
            "Venn–Abers-calibrated probability P(Y ≤ t) with bounds, and explains it with "
            "event-probability weights and alternatives."
        ),
        "data": ("Regressor + calibration data", ["Numeric target; fixed fitted model."]),
        "method": ("CPS → Venn–Abers", ["Calibrated for the query's t."]),
        "query": ("Query: features + t", ["Threshold t in the target's units."]),
        "pred": ("P(Y ≤ t) + probability bounds", ["Probability scale, 0 to 1.", "Not in the target's units."]),
        "expl": ("Factual and alternatives", ["Factual: event-probability weights.", "Alternatives: event probabilities", "with bounds."]),
        "m_pred": (["P(Y ≤ t) +", "probability bounds"], ["Probability scale,", "0 to 1."]),
        "m_expl": (["Factual and", "alternatives"], ["Weights and event", "probabilities,", "with ranges."]),
    },
}


def box(x, y, w, h, colours, heading, lines, *, size=20, small=16, gap=27):
    """A rounded box with a bold heading (str or list of str) and body lines."""
    headings = [heading] if isinstance(heading, str) else heading
    cx = x + w / 2
    parts = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{colours["fill"]}" '
        f'stroke="{colours["stroke"]}" stroke-width="2"/>'
    ]
    ty = y + size + 12
    for text in headings:
        parts.append(
            f'<text x="{cx:.1f}" y="{ty}" text-anchor="middle" font-family="{FONT}" '
            f'font-size="{size}" font-weight="bold" fill="{colours["text"]}">{escape(text)}</text>'
        )
        ty += size + 4
    ty += gap - size - 4 + 4
    for text in lines:
        parts.append(
            f'<text x="{cx:.1f}" y="{ty}" text-anchor="middle" font-family="{FONT}" '
            f'font-size="{small}" fill="{colours["text"]}">{escape(text)}</text>'
        )
        ty += small + 7
    return "".join(parts)


def arrow(d, colour="grey", head=True):
    line = GREY_LINE if colour == "grey" else ORANGE_LINE
    marker = f' marker-end="url(#{"b" if colour == "grey" else "o"})"' if head else ""
    return (
        f'<path d="{d}" fill="none" stroke="{line}" stroke-width="2.5" '
        f'stroke-linejoin="round"{marker}/>'
    )


def svg(width, height, title, desc, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" '
        f'aria-labelledby="title desc"><title id="title">{escape(title)}</title>'
        f'<desc id="desc">{escape(desc)} Transparent background.</desc>{DEFS}{body}</svg>\n'
    )


def mode_desktop(m):
    # Inputs on the left and below; the calibrated system in the middle; outputs right.
    body = [
        arrow("M310 105H350"),                      # calibration data -> method
        arrow("M500 290V175"),                      # query -> calibrated system
        arrow("M645 95H685", "orange"),             # system -> prediction
        arrow("M645 135H667V365H685", "orange"),    # system -> explanations
        box(20, 40, 290, 130, BLUE, *m["data"]),
        box(355, 40, 290, 130, ORANGE, *m["method"]),
        box(355, 290, 290, 120, BLUE, *m["query"]),
        box(690, 40, 290, 130, ORANGE, *m["pred"]),
        box(690, 290, 290, 150, ORANGE, *m["expl"]),
    ]
    return svg(1000, 460, m["title"], m["desc"], "".join(body))


def mode_narrow(m):
    s = {"size": 17, "small": 14, "gap": 24}
    n = {"size": 15, "small": 13, "gap": 22}
    body = [
        arrow("M180 116V161"),
        arrow("M180 262V307"),
        arrow("M180 418V440H97V465", "orange"),
        arrow("M180 440H262V465", "orange"),
        box(20, 20, 320, 96, BLUE, *m["data"], **s),
        box(20, 166, 320, 96, ORANGE, *m["method"], **s),
        box(20, 312, 320, 106, BLUE, *m["query"], **s),
        box(20, 470, 155, 160, ORANGE, *m["m_pred"], **n),
        box(185, 470, 155, 160, ORANGE, *m["m_expl"], **n),
    ]
    return svg(360, 650, m["title"], m["desc"], "".join(body))


def main() -> None:
    for name, mode in MODES.items():
        (OUT / f"ce-mode-{name}.svg").write_text(mode_desktop(mode), encoding="utf-8", newline="\n")
        (OUT / f"ce-mode-{name}-narrow.svg").write_text(mode_narrow(mode), encoding="utf-8", newline="\n")
    print("wrote 6 figures to", OUT)


if __name__ == "__main__":
    main()
