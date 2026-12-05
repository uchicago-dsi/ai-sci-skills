---
name: training-run-hygiene
description: "Make scientific training visible and recoverable through scale-free loss histories, validation/task curves, early stopping, experiment-tracker metrics/QC and full-cohort health checks. Use when launching, resuming, monitoring or reviewing a scientific training run, or publishing its saved outputs to an experiment tracker."
---

# Training Run Hygiene

A completed run is not a healthy one. Every rule here exists to make "this model
is not learning" visible while the run is still cheap to stop. Terminal-state
sweeps and gates asserting that a loss is finite and a gradient nonzero all pass
for a run that trained to a constant: nonzero is not decreasing and finite is not
improving. On each monitoring pass, read the scale-free loss against its no-skill
reference and the spread of any latent or parameter field, and report a run that
is not learning as a failure even though nothing crashed. Detecting this is the
agent's job, not the user's.

The requirements below are defaults for new training pipelines. A project's own
rules on tracking, validation or QC take precedence where they differ.

## Publish To The Project's Experiment Tracker

Use the project's experiment tracker (MLflow, Weights & Biases or similar) when
it has one, and publish scale-free loss histories, validation and task curves,
and saved QC there so a reader can judge a run without opening its directory.
The experiment's output directory stays authoritative: the tracker is a derived
index, and an outage must not lose results or fail a recoverable job.

- Keep metric names stable across runs and procedures, so comparable runs overlay
  on one chart; change a name only when the measured quantity, population,
  preprocessing or aggregation actually differs.
- Use line plots for learning histories and tables for counts, singleton
  summaries and categorical readouts.
- Label a missing score pending, failed or unavailable; never substitute zero.
  Say when a validation split also selects checkpoints.
- Keep credentials out of code, notes and agent mail, and apply the project's
  privacy rules to exported images, captions, configs and metric names.
- Verify real saved values and representative images through the tracker before
  calling a run published.

Server, exporter, naming and onboarding details belong in the project's site
notes.

## Save Training And Validation Together

Every experiment involving learning runs validation and automatically saves a
training-and-validation curve in its canonical output directory, with the README
and reproduction bundle that `run-provenance` requires before launch.
Asynchronous readouts and QC belong under the same experiment root.

Declare the validation owner, fixed readout recipe, first evaluation and refresh
cadence in the run config before launch. Plot training and validation as distinct
labeled series in one figure, using separate panels when they measure different
quantities. For self-supervised pretraining, show the training objective alongside
regular downstream validation, at least a fixed linear evaluation; a falling SSL
loss alone does not satisfy this requirement. Keep the probe settings fixed
across checkpoints.

Write the curve automatically from the first recorded update, refresh it after
training-history and completed validation updates at the configured cadence, and
retain it when the experiment stops or resumes. Show optimizer updates and actual
training examples seen or eligible-set coverage. If validation has not completed,
label it pending and show the latest completed validation checkpoint; never imply
that a training-only curve or stale readout is current validation. Before calling
monitoring ready, inspect the saved figure after an actual update, including the
single-point case. Singleton traces need a visible mark, and aggregation blocks
must reveal early learning at the experiment's update cadence. Verify that both
sources are bound to the intended experiment. Include the output-directory link in every update.

### Keep One Canonical Curve

Keep one canonical learning-curve figure per experiment at its output root, such
as `learning_curve.png`, containing the optimization loss and the same task
metric on training and validation data on separate axes. For segmentation, show
training and validation Dice beside the loss; patch objectives alone are not
segmentation validation. Use the same deterministic inference recipe,
aggregation and fixed eligible membership for both metric series.
Training-set evaluation is descriptive fit, not evidence of generalization.

Training and asynchronous validation feed one rendering owner, which refreshes
that file atomically. Before validation completes, the figure shows it as
pending; completion fills in the same figure. Do not keep parallel
training-only and training-plus-validation curves, per-epoch snapshots,
evaluator copies or readability revisions. Preserve the numerical histories so
the figure can be regenerated. Additional QC figures must answer a distinct
question. Before calling monitoring complete, confirm in the rendered figure that
task performance is present on both splits. Apply this to new work; do not
rewrite frozen historical artifacts or a live execution checkout to retrofit it.

## Default To Validation-Based Early Stopping

Give new model-training pipelines validation-based early stopping, enabled by
default. Record the monitored metric, optimization direction,
minimum improvement, patience, any warm-up, evaluation cadence and maximum training
budget in the effective config before launch. Express patience in completed eligible
validation evaluations. Follow `decision-gates` when adopting the numerical scientific
stopping rule; this implementation requirement does not choose its thresholds.

Persist the best metric, best checkpoint, patience counter and last consumed
evaluation identity with recovery state so resuming does not reset patience or count
an evaluation twice. Consume asynchronous results in checkpoint order; missing,
pending or failed validation must not count as non-improvement. Coordinate a graceful
stop across distributed ranks at a safe checkpoint boundary. Preserve the selected
best checkpoint, record the stopping reason and triggering checkpoint, and drain
required validation/QC after stopping.

A fixed-duration protocol, such as an exact reproduction or one the project
prescribes, may disable early stopping with its reason recorded in the config. Keep the
implementation available, and preserve already frozen live-run stopping policies.

## Run Validation In A Separate Process And Drain Its Backlog

By default, validation runs in a separate process from training, consuming immutable,
atomically published checkpoints. The training loop publishes durable requests
and continues; it does not run downstream fitting or evaluation inline. Separate
processes may share an allocation when resources permit, but must not duplicate
the scientific validation implementation or change its fixed settings.

Every validation worker is a backlog drainer, not a one-checkpoint job:

- On startup, discover all pending validation work for its experiment, including
  requests left by interrupted workers. Process ready requests in checkpoint
  order, rescan as work completes, and continue until no ready work remains or
  the allocation's safe runtime limit is reached. Do not process only the request
  that triggered the worker or silently discard intermediate checkpoints.
- Use atomic claims/locks and checkpoint/config-bound completion receipts so
  concurrent workers cannot duplicate work. A surplus queued worker exits cleanly
  when no unclaimed work remains. Recover abandoned claims only after confirming
  the owning worker is no longer active.
- Checkpoint the validation workflow after each completed stage. Interrupted work
  resumes from durable progress; failures remain visible and retryable rather
  than being recorded as completed. Report blocked requests without preventing
  independent ready work from progressing.
- Keep pending requests, progress, failures, metrics, receipts and automatically
  refreshed curves under the owning experiment's output directory. Preserve
  checkpoints until their required validation has completed.
- A timer or equivalent automatic dispatcher restarts draining when new work
  arrives or runtime expires; it also drains the final backlog after training
  stops. Expose the newest completed checkpoint and outstanding backlog so stale
  validation is visible. A pending or failed request is never a validation result.

Before training starts, require the validation recipe, cadence, worker/dispatcher
binding, output paths and curve settings in the effective config. Fail before
expensive execution when these are absent. Treat validation and curves as
required for new experiments, including ablations; changing the method must not
bypass this common path.

## Reuse One Base QC Implementation

Apply `research-code-parsimony` before adding any QC: find the existing numerical
producer, plotting owner and actual callers. All experiments use the same shared
implementation for their applicable base QC: input/augmentation examples, combined
training/validation curves, training exposure, representation health and validation
freshness/backlog. Bind that base set in the complete experiment config; make an
inapplicable diagnostic explicit rather than silently omitting it.

Method-specific diagnostics extend this path with thin adapters. Reuse metric
definitions, layout/style helpers and rendering functions; do not copy a renderer
per architecture, trainer, worker or campaign, or recompute metrics independently
for a plot. Training, asynchronous validation and QC workers consume the same
recorded measurements and plotting owners. Keep common readout settings fixed
across checkpoints and ablations.

By default, show example/image QC as grids of one complete batch: inputs, augmentations,
outputs, reconstructions, scores, attention maps and native-detail crops. Include
every batch member and every applicable consumed view and context/reference role,
with clear labels. Use the data loader's grouping and configured batch size;
identify a fixed QC batch explicitly. Save the grids in the experiment output
directory and tracker. Remove superseded single-input panels from active
registration and derived tracker copies; preserve originals required by immutable
receipts. Do not publish individual-image drilldowns. Reuse the shared grid
renderer across experiments. Numerical learning curves remain separate figures.

Save applicable qualitative QC at initialization and the configured cadence,
alongside numerical checks that can reveal failure even when examples look
plausible. Use a fixed, appropriately split QC roster and record selection rules,
source identities, scores and spatial coordinates where applicable. Diagnostic
grouping must preserve complete batch membership. Keep different learned
representations explicitly identified and use their actual outputs for selection.
Save coverage, concentration, diversity and other applicable health measurements
beside the grids, using shared renderers with thin adapters.

When replacing duplicated QC, update current callers and remove the superseded
implementation in the same scoped change. Preserve immutable historical artifacts
and live execution pins. Shared instructions alone do not establish that existing
runtime paths have been consolidated; check callers before claiming coverage.

## Persist A Scale-Free Training History

Every scientific training run must persist an append-only, machine-readable
training history from the first optimizer update through every resume. Record at
minimum:

- update/pass index, total loss, each unweighted loss component and its weighted
  contribution;
- learning rate, gradient norm, elapsed time;
- the exact source/unit coverage of the consumed prefix;
- training and validation observations, labeled by role and checkpoint, for the
  combined curve above.

**Every loss component must also carry, in the same row, the mean square of its
own target over its own element set, and the resulting scale-free ratio, where
`1.0` is what predicting zero scores.** A loss in physical units may never be
reported as evidence that a model fits, because a small absolute error and a small
target are indistinguishable without the denominator: a run whose loss read
`0.0048` in physical units squared, against a target mean square of `0.0061`, had
learned almost nothing and looked healthy for a month.

Render human-readable curves at a predeclared cadence throughout training, not
only at completion, and render them so a failure to learn is visible: plot the
scale-free ratio with its no-skill reference line and a smoothed trend. One point
per update with one source per point is dominated by source-to-source target scale
and hides a trend of tens of percent.

Resume must append without gaps or duplicated steps. The launcher must fail before
heavy training when the history schema, output path, or plotting cadence is absent.

If a frozen live run lacks a true loss history, add only a versioned checkpoint
sidecar and label its metrics as checkpoint QC rather than optimizer-loss curves.
Never reconstruct or imply losses that were never recorded.

## Verify Mechanics, Then Train On The Full Eligible Dataset

Follow `experiment-design` for the full-dataset default and what a mechanics
check may and may not establish. For an unverified training path, the check
covers forward/backward execution, finite gradients, geometry, memory,
checkpoint writing and required diagnostics. During the full run, monitor
learning against matched no-skill and non-learned references.

## Run Predeclared, Outcome-Blind Longitudinal QC

Every scientific training run must also have predeclared, outcome-blind
longitudinal QC from initialization through training, with numerical diagnostics
on the full eligible roster. A fixed selection spanning major source strata may
provide visual illustrations alongside those diagnostics. Run QC at the declared checkpoint
cadence, preserve physical aspect ratio and the full input extent, and include
task-appropriate fidelity and failure-mode diagnostics.

Any model that emits a latent or parameter field must record that field's
distribution at the same cadence: per field a median, a low and a high percentile,
and bound occupancy, computed in the parameterization's own space — log for a
log-parameterized coordinate. **Field collapse is the characteristic failure of a
latent representation and reconstruction error does not reveal it**, because a
field pinned near one value still produces a plausible output. Report a field whose
spread falls below a predeclared factor as a failure rather than leaving it to a
later probe.

The launcher must bind the QC owner, roster, cadence, and output root before
submission.

## Default Heavy QC To An Asynchronous Worker

Default heavy training QC to an asynchronous scheduled worker on a separate
accelerator, consuming immutable, atomically published checkpoints while training
continues.

- Use a real memory/timing check to establish capacity; choose another device only
  when measured requirements justify it.
- Keep cheap numerical, loss-history, and collapse monitoring inside the training
  process.
- Reuse the same scientific QC owners, roster, metrics, and declared cadence,
  including initialization. Do not build a reduced QC implementation for the
  worker.
- Persist checkpoint/config/source-bound pending requests separately from
  completed receipts, expose failures and backlog, and retry idempotently.
- **Pending or failed QC is not passed QC.** Scientific completion and
  checkpoint-based decisions require the corresponding completed and reviewed
  diagnostics. Do not silently skip required checkpoints to catch up.
- Sharing a training accelerator, or blocking all distributed ranks on heavy QC, is
  an exception that needs an explicit resource or safety reason.
- Switch a frozen live run only at a safe, provenance-preserving checkpoint
  boundary; never edit its execution checkout or rewrite historical receipts.

## Write Checkpoints So A Run Can Actually Resume

- Configure recovery and scientific checkpoint cadences separately. Use bounded,
  atomically written rolling recovery saves for interruption protection; frequent
  recovery saves do not each trigger validation or retained checkpoint snapshots.
  Retain immutable checkpoints at initialization, a deliberately sparse configured
  evaluation cadence, final completion and the selected best checkpoint. Choose
  cadence from training duration, evaluation cost and acceptable recovery loss;
  do not inherit an every-update or every-epoch default without justification.
- Never replace or delete a checkpoint referenced by a pending evaluation,
  selection, resume or provenance record. Keep recovery retention bounded only
  after verifying those references. Apply cadence changes at a safe resume boundary
  with explicit provenance; preserve existing historical artifacts.
- Resume paths that map model tensors to an accelerator must explicitly restore CPU
  generator and global RNG state on CPU, and must have a deterministic continuation
  regression.
- Record the split policy in run provenance. Once a run writes train/validation
  manifests, resume must reload those snapshots and fail if the current split code
  would regenerate different membership. Never overwrite a run's split in place.

## Have A Fresh Context Judge Training Health

The author of a run reads its curves through what they hoped to see. When a run
reaches its first few epochs, at later checkpoints you would otherwise wave
through, and before reporting a trained model as working, run the
`training-health-reviewer` subagent (shipped in this skill's `agents/`). It
works only from saved histories, checkpoints and predictions, applies this skill
and `training-audit`, and returns a healthy, suspicious or failing verdict per
run with the smallest check that would settle anything not healthy. It never
edits, resubmits or cancels.
