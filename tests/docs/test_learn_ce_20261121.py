"""Guards for the Learn CE tutorial (2026-11-21).

Learn CE is a seven-chapter tutorial built from the existing concept pages. Each
chapter keeps one canonical page and shares one frame (goals, prerequisites, the
software, check-yourself questions, next chapter); the frame is maintained by
``scripts/docs/learn_ce_chapters.py``. Disputed alternative-explanation terms stay
undefined (PO decisions G-6/G-7), and user-facing chapters use the project's
terminology: "Venn–Abers" and "probabilistic regression".
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"
CHAPTERS = [
    "what-is-ce",
    "get-started/ce-tasks-and-modes",
    "foundations/concepts/ce_workflow",
    "foundations/concepts/calibration_methods",
    "foundations/concepts/alternatives",
    "foundations/concepts/calibrated_interval_semantics",
    "compare",
]


def _text(rel: str) -> str:
    return (DOCS / f"{rel}.md").read_text(encoding="utf-8").replace("\r\n", "\n")


def _prose(text: str) -> str:
    """The page without fenced code blocks (raw HTML and directives are kept)."""
    return re.sub(r"```(?!\{raw\})[^\n]*\n.*?\n```", "", text, flags=re.S)


def test_hub_lists_the_chapters_in_order_in_the_sidebar() -> None:
    hub = _text("sections/understand-ce")
    toctree = hub.split("```{toctree}", 1)[1].split("```", 1)[0]
    targets = re.findall(r"<\.\./([^>]+)>", toctree)
    assert targets[: len(CHAPTERS)] == CHAPTERS
    labels = re.findall(r"^(\d)\. ", toctree, flags=re.MULTILINE)
    assert labels == [str(n) for n in range(1, len(CHAPTERS) + 1)]


@pytest.mark.parametrize(("n", "page"), list(enumerate(CHAPTERS, start=1)))
def test_every_chapter_carries_the_shared_frame(n: int, page: str) -> None:
    text = _text(page)
    assert text.count("<!-- learn-ce:top -->") == 1 and text.count("<!-- learn-ce:bottom -->") == 1
    assert f'aria-label="Learn CE, chapter {n} of {len(CHAPTERS)}"' in text
    assert text.count('aria-current="step"') == 1
    assert ":::{admonition} In this chapter" in text and "**Before you start:**" in text
    assert f"(learn-ce-ch{n}-in-the-software)=" in text
    assert f"(learn-ce-ch{n}-check-yourself)=" in text
    if n < len(CHAPTERS):
        assert f"**Next chapter ({n + 1} of {len(CHAPTERS)}):**" in text
    else:
        assert "**You have finished Learn CE.**" in text
    # The frame sits inside the page: goals near the top, software and questions near the end.
    assert text.index("<!-- learn-ce:top -->") < text.index("<!-- learn-ce:bottom -->")


def test_chapter_one_absorbs_why_ce_and_adds_the_research_history() -> None:
    text = _text("what-is-ce")
    for label in ("wic-problem", "wic-calibration", "wic-adds", "wic-example", "wic-history", "wic-guarantees", "wic-fit"):
        assert f"({label})=" in text, label
    for paper in ("Expert Systems with Applications", "*Machine Learning*", "*xAI 2024*", "arXiv preprint"):
        assert paper in text, paper


def test_why_ce_is_a_bridge_that_keeps_its_anchors() -> None:
    text = _text("get-started/why-ce")
    assert text.startswith("---\norphan: true\n---")
    for anchor in ("what-a-conventional-workflow-leaves-open", "the-four-ideas-behind-it", "what-ce-needs-from-you"):
        assert f'<span id="{anchor}">' in text
    for target in ("wic-problem", "wic-adds", "wic-fit"):
        assert f"<{target}>`" in text


def test_disputed_alternative_terms_are_described_as_filters_not_defined() -> None:
    text = _text("foundations/concepts/alternatives")
    assert "(alternative-kinds)=" in text
    assert "await a ruling\nby the CE authors" in text
    for name in ("semi_explanations()", "counter_explanations()", "super_explanations()"):
        assert name in text
    glossary = (DOCS / "glossary/science.md").read_text(encoding="utf-8")
    for term in ("Semi-factual", "Super-factual", "Counterfactual explanation"):
        assert f"\n{term}\n" not in glossary


@pytest.mark.parametrize("page", CHAPTERS)
def test_chapters_use_the_project_terminology(page: str) -> None:
    prose = _prose(_text(page))
    assert "Venn-Abers" not in prose, page
    # "thresholded regression" may only name the old term, never the mode itself.
    for match in re.finditer(r"[Tt]hresholded regression", prose):
        window = prose[max(0, match.start() - 120): match.end() + 120]
        assert "span id" in window or "another name" in window or "terminology" in window, (page, window)
