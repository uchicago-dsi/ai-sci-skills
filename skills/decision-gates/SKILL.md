---
name: decision-gates
description: "Decide when a scientific choice needs approval, apply agreed thresholds, and explain what a result rules out. Use when choosing or interpreting criteria for stopping, promotion or retirement."
---

# Decision gates

A gate is a rule that commits the project to an action based on a result.
First check what the user has already decided or delegated.

## Before deciding from a trained model

Require the reviewed stopping decision from `training-run-hygiene` for
each trained arm being judged. Missing evidence, a fixed budget or an
unresolved learning-rate warning leaves the comparison provisional. You
can stop spending without claiming a method failed or a model won.

## Act within the agreed scope

- Handle routine checks, repairs and retries within the authorized budget.
  Pause work that would propagate a known error. Continue independent work.
- Finish at an agreed endpoint and apply approved rules without asking again.
  When a comparison is inconclusive, keep the best valid baseline and report
  the uncertainty. You can recommend spending the next budget elsewhere
  without declaring a method ineffective or starting another experiment.
- For exploratory work, name what would change your recommendation. A
  descriptive comparison can be useful without a numerical pass threshold.

## Ask before making a new commitment

Unless already authorized, ask before adopting or changing a binding
scientific rule, replacing the project baseline, abandoning a research
direction, changing eligibility or opening reserved data, or exceeding
the agreed budget. A general request to explore leaves these choices open.
A technical check that determines scientific promotion counts as a gate.

Lead with the decision, your recommendation and the cost of getting it
wrong. Give the user enough to answer in one message. For a threshold,
include the metric, comparison, independent units, aggregation, timing,
cutoff and consequence on each side. Record the agreed rule once with
the experiment. Keep the original result under that rule if a later
interpretation changes. Label choices made after seeing results.

## Check feasibility where it could change the choice

Use existing evidence first. If the available independent units can't
meet the required count, say how many are available and needed before
building the analysis. Check reference coverage when setting a quality
threshold. Check whether different parameter settings can produce the
same observation before treating an estimate as uniquely determined.
When several requirements must hold together, rank only candidates that
meet all of them.

## Report the consequence

Lead with any error that invalidates a result. Say which conclusion is
affected, what can still be used and when a replacement is expected if
known. A failed measurement leaves the scientific question open.

For a valid comparison, give the effect against the baseline, uncertainty
and the action taken. Apply any agreed rule exactly. A missed target
limits the claim to the version and use tested. Record promising secondary
findings as exploratory. Investigate another use only when the answer
could change a live decision.
