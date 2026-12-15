# Examples of proportionate experiment design

## When the existing evidence is enough

Changing image conversion reversed the model ranking on the same scans.
We can report that observation for this scanner and show results for all
scanners tested. We can't yet say which tissue features caused the reversal.
That question can wait unless the paper makes a claim about those features.

## When one comparison earns its cost

Two training recipes also used different image crops. To see whether the
crop affects the deployed model, rescore one saved checkpoint with the
alternative crop. Keep the images, conversion and endpoint fixed. Reuse
the original scores for the paired comparison. A large shift would show
sensitivity to the crop. A small, precise difference would weaken that
explanation for this checkpoint. Neither result isolates the effect of
cropping during training.

## When a check is necessary

A candidate appears to win, but the baseline excluded failed conversions.
Count those exclusions and compare the models on the same eligible exams.
Report coverage alongside performance. If the scores can't be matched,
show separate estimates and drop the claim that one model beat the other.

## When to stop spending

A subgroup estimate favors the candidate but has a wide interval. Another
training seed would reuse the same few participants. Report the uncertainty
and keep the baseline. If the decision requires more independent events,
identify a possible source and leave replication as follow-up work.
