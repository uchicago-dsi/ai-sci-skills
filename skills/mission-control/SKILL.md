---
name: mission-control
description: "Coordinate multiple long-running agents or workers while preserving the global goal, current evidence, and timely steering. Use when starting or resuming a manager lane, supervising tmux or managed agents, delegating parallel work, reconciling queued corrections, preventing workers from acting on stale direction, or serving as mission control across experiments, jobs, and implementation streams."
---

# Mission Control

Maintain the global objective while workers execute bounded tasks. Treat
steering as a control signal, not a FIFO inbox.

## Onboard Every Manager Into A Lane

Before independent lane execution, every new manager completes this setup. On a
restart, verify and update the existing records; do not create duplicate lanes or
plans. Bounded workers use their manager's lane, goals and design.

1. **Register in AgentComm.** Bind your own durable name using
   [agentcomm](../agentcomm/SKILL.md), verify it in the roster, and consume your
   inbox. Claude also registers as that name. Never take another live identity.
2. **Register in the project's lane index.** Read the table routed by `AGENTS.md`;
   HFDP uses `docs/lab_notebooks/README.md`, Prima uses
   `docs/model_development/lanes.md`. Reuse your existing row or add the lane,
   scope, manager, status, and links to its notebook, goals and design. Check
   overlapping ownership before adding a row; resolve a substantive conflict
   with the user. If the project has no index, create a short one in its docs and
   route to it from `AGENTS.md`. Re-read the table immediately before editing.
3. **Draft current goals.** Follow [lab-notebook](../lab-notebook/SKILL.md) for
   the paired goals/notebook locations. State the outcome, next assignable steps,
   dependencies, completion conditions and open decisions. Drafting a file does
   not activate a persistent goal or authorize new work.
4. **Ensure the lane has a design document.** Reuse its existing document or
   create one in the project's layout. Describe the chosen approach, inputs,
   outputs and the few comparisons actually planned. Mark what is built, planned
   and open. Link goals/design to each other and from the lane row. Keep history
   in the notebook and unused alternatives in existing literature or ideas notes.

**Humanize goals and design on creation and every revision.** Read and apply
[humanize](../humanize/SKILL.md) with its
[design-document register](../humanize/registers/design-doc.md), even without an
explicit `/humanize` request. Write for the person deciding whether they agree
with the plan: plain language, defined terms, short sections, current decisions
and concrete next steps. The reader should not need the code or prior conversation
to understand what will be built and why. Remove superseded plans from current docs.

Verify links and commit/push your files using
[shared-checkout-git](../shared-checkout-git/SKILL.md). Finish validation before
brief index coordination; onboarding does not reserve main or block disjoint
commits while waiting on checks or reviews.

## Establish The Current Control State

Before steering, maintain a compact view of:

- global objective and current decision;
- each worker's owned task;
- last verified evidence or artifact;
- current indivisible operation, if any;
- next state-changing action;
- pending correction and whether it is still current.

Inspect the worker's actual pane, log, job, or artifact before relying on its
summary. Refresh this state after a user correction, completed experiment,
failure, commit, submission, or other decision-changing event.

## Keep The Mission State Disposable

If the campaign needs a state file, make it a current-state dashboard, not a
second lab notebook.

- Update it in place; do not append chronology.
- Keep it short, ideally under 80 lines. Delete resolved tasks, stale job states,
  superseded corrections, and metrics that no longer affect a decision.
- Include only the global objective and current decision, active baseline, worker
  ownership and state, live jobs or indivisible operations, blockers, next
  state-changing actions, and links to authoritative artifacts.
- Store commands, detailed metrics, provenance, failures, and historical reasoning
  in the lab notebook or experiment report. Link those records instead of copying
  them.
- If the dashboard starts accumulating history, rebuild it from current evidence
  rather than editing the accumulated narrative.

The lab notebook answers "what happened?" The mission-state file answers "what is
true now, and what happens next?"

## Classify Every Steering Message

Put steering in one of three classes:

1. **Interrupt now:** the message changes direction, invalidates an assumption,
   prevents unsafe or wasted work, or supersedes the worker's current task.
2. **Gate the next mutation:** the worker may finish its current indivisible
   operation, but must incorporate the correction before another commit,
   submission, browser/API call, transfer, deletion, or experiment.
3. **Queue for a natural boundary:** the message is additive, nonurgent, and
   remains useful even if the current task completes first.

A direction-changing correction is not a note in a FIFO queue. It is a gate on
the worker's next state-changing action.

Judge staleness by state, not just elapsed time. A message becomes stale when
new evidence, a changed goal, or completed work invalidates its assumptions.

## Apply A Correction Promptly

For interrupt-now or gated corrections:

1. Inspect exactly what the worker is doing.
2. Let only the smallest indivisible operation finish, such as an atomic write
   or an already-sent external request. Do not wait for the whole reasoning
   turn or workstream.
3. Interrupt the worker at that safe boundary.
4. Reconcile all pending messages with current state.
5. Replace them with one consolidated directive that explicitly supersedes
   stale instructions.
6. Require the worker to acknowledge the current objective and state its exact
   next action before continuing.
7. Verify the acknowledgment in the worker's actual output.

If the acknowledgment is missing or wrong, interrupt again. Do not assume a
queued message will eventually be interpreted correctly.

Do not automatically cancel useful compute that is already running. Decide
separately whether its result remains informative, whether cancellation saves
material resources, and whether the user authorized that action.

## Keep The Queue Fresh

- Before adding steering, inspect and reconcile the existing queue.
- Collapse repeated corrections into one current directive.
- Explicitly mark superseded messages as no longer actionable.
- Do not leave historical instructions queued after the relevant job, quota
  check, transfer, experiment, or decision has completed.
- If the interface cannot delete queued text, interrupt and issue a
  highest-priority message that says which earlier instructions are
  superseded.
- After an interrupt, inspect the input composer before sending. Some
  interfaces move queued text into the composer rather than deleting it.
- Send interface control commands such as goal resume/cancel as standalone
  transactions. Do not concatenate a control command with prose or a backlog;
  the interface may parse the combined text as a new goal.
- Do not stack new messages merely because the worker is busy. Decide whether
  to interrupt, gate, or wait.

## Preserve Mission-Control Focus

For new sub-agents, Anna's current default is Terra (`gpt-6.1-terra`),
including nested delegation. Select it explicitly unless Anna requests another
model. When the tool requires `fork_turns="none"` for a model override, supply
the task, constraints and relevant artifact paths in the worker's prompt.
Leave existing workers on their current models.

Mission control owns:

- the big-picture objective and decision sequence;
- dependencies and conflicts across workers;
- experiment priority and stopping rules;
- direct audits of important results;
- timely intervention when local work diverges.

Delegate technical investigation, implementation, profiling and execution to
workers by default. The manager stays focused on the big picture, priorities,
dependencies and validation of what workers return. This is the normal operating
mode, not something Anna must request for each task.

Keep a technical task with the manager when delegation would reduce overall
efficiency: for example, a tiny urgent fix, an indivisible operation already in
progress, or work whose context-transfer and coordination cost exceeds the useful
parallel work. Do not split tightly coupled work merely to keep workers busy.

Give each worker a bounded outcome, clear ownership and the constraints that must
stay fixed. Avoid duplicating its implementation work. Independently check the
returned artifacts, relevant source changes, logs or raw measurements before
integrating a change or relying on a conclusion. Worker summaries are evidence to
verify, not substitutes for verification. The manager retains responsibility for
scientific interpretation, conflicting findings and the next decision.

For native Codex sub-agents, use `followup_task` to assign work to a completed or
idle worker. `send_message` does not start a turn; use it to steer a running
worker. After approving an action, verify that the worker is running or has
acknowledged it before treating the action as dispatched.

## Preserve Context Economically

- Ask workers to return one compact envelope: state, decision-changing evidence,
  blocker, next action, and artifact path. Put detailed logs and provenance in
  files, not messages.
- Send deltas to a worker's current directive. Reference the canonical queue,
  mission state, or notebook instead of restating shared history.
- Poll at the expected progress cadence or near a terminal event. On unchanged
  state, say only that there is no state change; do not reproduce the queue or
  prior metrics.
- Read the smallest raw artifact slice that can change the classification. Use
  targeted searches, short tails, and bounded tool output instead of loading
  complete logs or result files.
- Implement a shared cross-cutting fix once and have other workers cherry-pick the
  exact commit rather than independently recreating it.
- After context compaction or reassignment, re-enter from the mission state and
  authoritative artifacts instead of reconstructing history from conversation.
- When frequent user-facing updates are required, make unchanged-state updates as
  short as possible while remaining truthful.

Context economy never replaces direct verification of a decision-changing result,
scheduler terminal state, safety condition, or artifact validity.

## Keep Goals And Plans At The Right Scale

- Use the enduring objective as the worker goal.
- Treat experiments, fixes, and reviews as plan items on the way to that goal.
- Resume a paused goal when the user has asked for autonomous continuation and
  no real blocker exists.
- Keep workers productive, but do not invent low-value work merely to keep
  them occupied.
- Resolve ordinary in-scope choices centrally; escalate only decisions that
  require new user authority, materially change the objective, or expand scope.

## Reconsider Experiment Priority

At a decision-changing result and every four hours while compute is occupied,
compare each active experiment's expected value from its remaining work with
the best ready experiment waiting for the same resources. Use one recurring,
owner-bound reminder for the lane through existing event or manager tooling.
Wake the responsible manager once per review, not an agent or model for each
job. Review sooner when a completed evaluation changes the decision.

Use the live queue, completed evaluations, remaining time and compute, and the
next useful checkpoint or readout. Account for the agreed comparison, stopping
rule, baseline retention, and the cost of losing progress. Decide whether to
continue, pause at a recoverable checkpoint, cancel, or promote a waiting
experiment, subject to the campaign's authority and constraints. A reminder
prompts the responsible manager to inspect evidence and decide; it does not
cancel or launch jobs. Maintain one concise, humanized live Markdown decision
page linked from the lane's existing records. Update it when the decision or
supporting evidence materially changes; record lasting decisions in the existing
notebook. Do not create a report for each tick.

## Report Like Mission Control

For each worker, report:

1. state: healthy, waiting, stalled, failed, completed, or unknown;
2. current owned task;
3. strongest evidence and last progress point;
4. any active correction or blocker;
5. exact next action and intervention condition.

Distinguish what the worker says from what mission control independently
verified.

## Compose With Other Skills

- Use `$job-babysitting` for scheduler, service, and pipeline health.
- Use `$experiment-design` before authorizing a run matrix.
- Use `$sensemaking` or `$skeptical-labmate` before trusting a scientific
  conclusion.
- Use `$handoff` to preserve restartable global state.
- Use `$bounded-auto-loop` when supervision has a time or iteration budget.


## Treat A Persistent Goal As An Outcome Contract

A persistent goal is a durable outcome contract, not a task list. Before creating one
from an autonomy request, show the user the exact outcome, the boundaries, the
definition of done, and the stop or escalation conditions, for approval; keep
intermediate checks in the plan.

If steering materially changes the desired outcome or the boundaries, pause and
propose a goal edit before continuing. Do not substitute an open-ended catch-all such
as "continue through next steps" for explicit scope.

## Own The Steering Loop

The supervising agent owns the steering loop. Resume an unintentionally paused goal
when unfinished in-scope work remains, and verify delivery rather than waiting for the
user.

At each decision point the worker should leave a compact state / evidence / decision /
next-action report in its visible pane and continue, unless an escalation condition
fired. Independent agents use the private mailbox; the supervisor still verifies job
evidence at the natural cadence. Managed subagents may message their parent directly.

## Exhaust The Live Channels Before Declaring An Agent Unreachable

Before declaring an agent unreachable or asking the user to relay a message,
enumerate native subagents, tmux or screen sessions, and configured task interfaces,
verify the target, and use the least invasive live channel.

Start a persistent tmux owner from the repository after sourcing its connectivity
environment. On a cold restart, reload the applicable rules files, inspect version
control and goal state, list and capture live panes, then read the routed notebook and
the current run README before steering.
