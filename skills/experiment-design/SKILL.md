---
name: experiment-design
description: "Decide whether existing evidence is enough and design the smallest comparison that could change a research or engineering decision. Use when proposing experiments, ablations, sweeps, benchmarks or debugging runs."
---

# Experiment design

## Before recommending a clinical study

Ask what would change for a patient or clinician if the prediction were
perfect. Name who decides, when, what they already know, what they do today
and which result could change that action. Consider the harm if the model
is wrong. Compare against the best information available at that moment.
If a routine test already answers the question, identify a specific gap
in timing, availability or accuracy before proposing a replacement.

Check the workflow behind any claim of saving effort. Are the proposed
inputs actually easier to obtain for the intended patients? Distinguish
data used for training, local adaptation, evaluation and clinical use.
Check existing counts and reasons for missing outcomes before assuming a
label shortage. A patient who never received a treatment has no observed
response to it.

If the value is scientific or operational, state that goal directly.
Predicting response under one treatment alone cannot establish who would
benefit more from an alternative. Surface the one assumption that could
change the recommendation. These questions need no extra approval step.

## Start with what we can say today

For a paper, ask what we can publish with the evidence we have. For a
technical decision, ask what we'd do today. Check the relevant notebook
entry and saved results for work that already answers the question.

Name the strongest defensible claim and its main limitation. Would resolving
that limitation change the conclusion or the next action? If either outcome
leaves us saying and doing the same thing, report the limitation and finish.
When the user has already requested a comparison, carry it out and use this
question to decide whether to propose more work.

Distinguish two kinds of gaps.

- **The comparison could be wrong.** Fix problems such as patient overlap,
  mismatched outcomes or a broken baseline before relying on the result.
  If a fix is unavailable, withdraw the affected claim.
- **The claim has limits.** A small subgroup, one site or an uncertain
  mechanism can still support a useful observation. Give the denominator
  and uncertainty. Explain what remains unknown. Independent replication
  can be future work when the claim is explicitly exploratory.

## Choose the least work that answers the question

A short paragraph usually suffices. Say what decision is open, what you'll
compare against the best valid baseline, and how the possible results
would change the recommendation. Include the cost when it affects the choice.
Use a table only when several comparisons need explaining.

- Try saved predictions, measurements or checkpoints first. Reuse a baseline
  when the inputs, population and endpoint match the question.
- Prefer one targeted change. If several things changed together, report the
  effect of the combination. Isolate components only when attribution matters.
- Choose a primary readout tied to the actual goal before running. Add a
  visual check when it can reveal a specific failure the metric misses.
- Give a comparison a natural endpoint. For iterative training, use
  `training-run-hygiene` and its shared validation stopper. Specify the
  development metric, learning-rate schedule and compute ceiling before
  launch. A fixed budget alone leaves convergence unverified. Preserve
  frozen protocols. Follow `decision-gates` for scientific thresholds.

## Keep the evidence credible

Use the full eligible cohort by default for scientific comparisons, including
training. Reduce the number of variants first. Respect access limits, group
splits and reserved confirmation data. Ask before shrinking an agreed cohort
for resource reasons.

For fresh splits, follow [leakage-and-splits](../leakage-and-splits/SKILL.md).
Prevent current leakage first, then prioritize stratification over preserving
assignments from unrelated runs.

For an unverified path, use one small check of the specific behavior at risk,
then proceed directly to the planned comparison. A few examples can expose a
bug. Their scores can't establish a winner. Reuse successful checks unless a
relevant input or code path changed or a discrepancy calls them into question.
Avoid adding a new validation system for a comparison the existing tools cover.

Report the paired difference when measurements share subjects, with uncertainty
at the independent unit where appropriate. Identify choices made after seeing
results. Show the relevant alternatives that were tried, including losses.
Repeating a fit on the same people measures sensitivity to training choices.
It doesn't provide independent confirmation.

## Finish the comparison

Report what changed, what remains uncertain and what to do next. Keep the
best valid baseline if the candidate falls short. An inconclusive result can
be a reasonable place to stop. Spending the next budget elsewhere leaves the
broader scientific question open.

Before adding another run, name a plausible result that would change the
decision and explain why the existing evidence can't settle it. If the only
way to strengthen the claim requires unavailable data, state the narrower
claim and move on.

See [examples](references/templates.md) for short proposals and stopping decisions.
