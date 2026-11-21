# Learn CE

<span id="understand-ce"></span><span id="context-and-foundations"></span><span id="id1"></span><span id="id2"></span>

**Learn CE** is a tutorial in seven chapters. It teaches why Calibrated
Explanations was developed, the concepts and theory behind it, and how each
idea appears in the software. Read it in order the first time; afterwards, each
chapter is the one reference page for its topic, and the rest of the
documentation links to it rather than repeating it.

Every chapter has the same shape:

- **In this chapter** — what you will be able to do, and what to read first;
- **the concept and the theory**, with real CE output;
- **In the software** — the calls that implement the idea, and the
  {doc}`Use CE <in-practice>` user-guide pages that apply it;
- **Check yourself** — short questions with answers;
- **Next chapter**.

New to CE and short of time? Take the {doc}`Quick Start <../get-started/try-in-browser>`
first: it shows the whole workflow on two worked cases in about 20 minutes,
then come back here for the reasons behind it.

(ce-what-why)=
## Part 1: what CE is for

| Chapter | You will learn | Time |
|---|---|---|
| 1. {doc}`Why CE was developed <../what-is-ce>` | The problem with model scores and explanations of them; calibration versus accuracy; what CE adds; the research behind it | 15 min |
| 2. {doc}`Tasks, data roles and modes <../get-started/ce-tasks-and-modes>` | Classification and regression; the three CE modes; proper training, calibration and test data | 15 min |

(how-ce-works)=
## Part 2: how CE works

Every CE output can be traced along one chain:
**task → CE mode → statistical method → output and what its range means →
assumptions and guarantees**. Chapters 2 to 6 follow that chain.

{ref}`Which method CE uses for each task <ce-workflow-methods>` shows the chain
for the three modes in one table, the
{ref}`worked construction <ce-workflow-explanations>` builds a factual weight
step by step, and {ref}`What the guarantees rest on <ce-workflow-guarantees>`
separates the assumptions from what they do and do not give you.

| Chapter | You will learn | Time |
|---|---|---|
| 3. {doc}`The CE workflow <../foundations/concepts/ce_workflow>` | From fitting to calibration to explanation; how a factual weight is built | 20 min |
| 4. {doc}`How CE calibrates <../foundations/concepts/calibration_methods>` | Venn–Abers predictors and conformal predictive systems, with the formal statements and exercises | 40 min |
| 5. {doc}`Factual and alternative explanations <../foundations/concepts/alternatives>` | Feature weights and their uncertainty intervals; alternatives, the filters that select kinds of alternative, and potential and ensured alternatives | 20 min |

## Part 3: what CE's outputs can and cannot claim

| Chapter | You will learn | Time |
|---|---|---|
| 6. {doc}`Guarantees, assumptions and limits <../foundations/concepts/calibrated_interval_semantics>` | What each mode guarantees, under exchangeability; what no mode guarantees; open questions for the CE authors | 20 min |
| 7. {doc}`CE and other methods <../compare>` | Which question SHAP, LIME, counterfactual methods, conformal prediction and CE are designed to answer | 10 min |

## Background and further concepts

- {doc}`Machine-learning essentials <../get-started/ml-foundations>`: models,
  features, targets and the roles of data sets, for readers new to machine
  learning (before chapter 2).
- {doc}`Further concepts <../foundations/concepts/index>`: probabilistic
  regression in depth, guarded explanations and the structure of explanation
  objects.
- Short definitions: the {doc}`Scientific & Theoretical Glossary <../glossary/science>`.
- Regulation: the {doc}`EU AI Act context <../practitioner/playbooks/eu-ai-act-compliance>`
  playbook examines how CE outputs relate to transparency and human oversight.
  It is not evidence of compliance, and its compliance wording remains under
  review.

Software components and execution flow are described separately, under
{doc}`Software Architecture & Integration <software-integration>`.

**Next section:** {doc}`Use CE <in-practice>`, the user guide: apply each
chapter's ideas to your own model and data.

```{toctree}
:hidden:
:maxdepth: 2

1. Why CE Was Developed <../what-is-ce>
2. Tasks, Data Roles and Modes <../get-started/ce-tasks-and-modes>
3. The CE Workflow <../foundations/concepts/ce_workflow>
4. How CE Calibrates <../foundations/concepts/calibration_methods>
5. Factual and Alternative Explanations <../foundations/concepts/alternatives>
6. Guarantees, Assumptions and Limits <../foundations/concepts/calibrated_interval_semantics>
7. CE and Other Methods <../compare>
Background and Further Concepts <../foundations/index>
```
