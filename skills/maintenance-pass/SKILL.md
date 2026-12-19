---
name: maintenance-pass
description: "Run safe, high-yield codebase maintenance passes that trim dead code, vestiges, duplicate implementations, stale scripts/configs, and excessive LOC without churn. Use when the agent is asked for a maintenance pass, cleanup pass, code cleanup, slop trimming, dead-code removal, de-duplication, vestige pruning, or refactors whose purpose is reducing maintenance burden rather than adding features."
---

# Maintenance Pass

## Optimize For Maintenance Yield

Prioritize the safest change with the largest maintenance payoff. Delete or simplify code only when evidence supports it. Refactor only when it materially reduces duplication, clarifies ownership, removes a failed path, or protects an important contract. Do not move code around for aesthetics.

Use this rough ranking:

```text
maintenance yield = impact * confidence * stale_touch_signal / blast_radius
```

Treat time since last git touch as a triage signal, not proof. The relevant metric is the most recent commit that changed a path, not when the file was created. Code whose latest git touch was a long time ago is more likely to be a vestige, duplicated old path, or stale interface, but stable core infrastructure can also be old and correct.

## Start With Evidence

1. Read local repo instructions first: `AGENTS.md`, `CLAUDE.md`, `README.md`, nearby runbooks, and provenance notes tied to the target area.
2. Check the worktree: `git status --short --untracked-files=all`. Never revert unrelated user changes. Avoid destructive cleanup in a dirty worktree unless the user explicitly scopes it.
3. Establish stable baselines:

```bash
git ls-files '*.py' | wc -l
git ls-files '*.py' | xargs wc -l | tail -n 1
```

4. Build a least-recently-touched candidate list from tracked files before choosing a theme. Prefer files and directories whose most recent git commit touch is old, especially when they are scripts, one-off analyses, retired mechanism code, stale configs, duplicate helpers, or docs for old paths. Use `git log -1 --format='%ct %cs %h' -- <path>` or the inventory helper's least-recently-touched section. Do not use last-touch age alone to delete stable package owners, tests, schemas, or public APIs.
5. If the user gives a target LOC change, treat it as a stopping target, not a quota. Aim for the target with the safest high-yield changes first, but stop short when the next candidate has weak evidence or excessive blast radius. Do not pad the diff with formatting, moves, or speculative rewrites to hit the number.
6. Establish a pre-pass commit boundary before editing without creating empty commits. If the worktree is clean, record the current `HEAD` as the starting boundary instead of making an empty checkpoint. If the worktree is dirty, do not silently commit unrelated or user-owned changes; either commit only already-approved scoped changes as a real pre-pass checkpoint, or record the current `HEAD` plus the dirty status as the boundary. If the user explicitly asks for before/after commits but there is nothing real to checkpoint before the pass, report that the starting boundary is the existing `HEAD`; do not make an empty commit.
7. Optionally run the bundled inventory helper from the repo root:

```bash
python <skill-dir>/scripts/maintenance_inventory.py --top 40
```

8. Use `git ls-files`, not broad `find`, to separate tracked maintenance targets from ignored local noise.
9. Use `rg`, `git log`, configs, scripts, docs, notebooks, tests, run READMEs, and CI/workflow files to distinguish live paths from vestiges.
10. For every deletion candidate, make an explicit liveness call: "active", "stale", "historical provenance", or "unclear". Do not treat a README mention, old notebook entry, or completed-run note as proof that code is live. Ask whether the reference is an instruction someone should still run today, a wrapper/config/import that executes the code, or just a historical record.
11. If local instructions or repo layout identify lab notebooks, experiment notes, run logs, or meeting notes, search them for the candidate file, mechanism name, run label, config slug, and nearby concepts. Use explicit notes such as "retired", "superseded by", "dead end", "do not reopen", "cancelled because", "failed because", and "decision impact" as stale-direction evidence, not automatic deletion authority.
12. After low-hanging deletion passes, inspect ownership problems as first-class candidates: script-to-script private imports, duplicate package/local helper stacks, repeated dataclasses, and shared behavior that has no clear package owner.

## Keep A Maintenance Notebook

Resolve one maintenance notebook from the project root before the first material
edit:

1. Use a user-specified path or a repository/env routing rule only when it
   explicitly accepts maintenance records.
2. Otherwise reuse an existing project-local notebook only when its filename,
   title, or current instructions explicitly dedicate it to maintenance
   passes.
3. If neither is available, use the fixed project-relative fallback
   `docs/maintenance_notebook.md`. Derive its absolute path from the current
   project root at runtime; never embed an absolute machine path.

Do not choose an arbitrary notebook merely because it exists. If the fallback
does not exist, create it with a `# Maintenance Notebook` heading, a one-line
purpose, and a `## Chronology` section. Append one concise entry per completed
pass with:

- date and maintenance theme;
- starting Git boundary and any pre-existing dirty scope;
- tracked Python file and LOC counts before and after;
- files or implementation families deleted, merged, or refactored;
- liveness/duplication evidence used for the decision;
- proportionate validation result; and
- residual risk plus the best next-pass candidate.

Keep the notebook project-relative and include it in the maintenance commit
when repository policy permits. Follow stricter local notebook, provenance, and
commit rules when present.

## Prefer High-Yield Categories

Start with:

- Least-recently-touched candidates: tracked files or directories whose most recent git commit touch was many months/years ago, especially scripts, launchers, configs, docs, and one-off analyses with no current references.
- Dead or stale entrypoints: scripts, CLIs, launchers, notebooks, or wrappers that are unreferenced, referenced only by stale docs, or tied to retired mechanisms.
- Duplicate owners: repeated loaders, writers, path builders, manifest parsing, plotting, checkpointing, metrics, config parsing, or shell wrapper patterns where a shared owner already exists.
- Ownership consolidation: remove script-to-script private imports, duplicate dataclasses, and local helper stacks by moving live behavior to the canonical package owner and updating callers directly.
- Failed-path residue: compatibility shims, silent fallbacks, duplicate control paths, old config branches, or experiment families explicitly marked retired.
- Large isolated files: high-LOC files with separable helpers that can be deleted, moved to an existing owner, or split only when that reduces real coupling.
- Tracked local artifacts: generated files, caches, copied outputs, debug dumps, or temporary files that do not belong in source.
- Documentation/config drift: active docs or examples pointing to removed paths, obsolete commands, or retired defaults.

Deprioritize:

- Pure renames, directory reshuffles, formatting-only churn, and speculative abstractions.
- Historical configs, provenance docs, experiment outputs, source data, QC artifacts, and published result records unless the user explicitly asks and local policy allows it.
- Monolith surgery where the behavior is active and the only benefit is making a large file smaller.
- Refactors that broaden the blast radius to save a small number of lines.

## Require Deletion Evidence

Before deleting or retiring code, gather enough evidence to explain why it is safe:

- Search by filename, function/class names, config keys, CLI names, run labels, and output paths.
- Check package code, scripts, configs, docs, notebooks, tests, CI/workflows, scheduler wrappers, and run/provenance notes.
- Classify references by strength. Strong live evidence includes package imports, scheduler wrappers, CI/tests, active configs, current runbooks, and generated manifests that execute or require the target. Weak evidence includes README catalog entries, old examples, historical lab notebooks, completed-run READMEs, stale TODOs, and provenance logs; these should trigger doc cleanup or deeper reasoning, not automatic preservation.
- Use lab notebooks to answer whether a scientific direction was abandoned, replaced, or protected. Do not use them alone to decide whether a file is safe to delete: failed experiments may leave reusable infrastructure, and active mechanisms may have old failure notes for earlier versions.
- Inspect `git log -- <path>` and nearby comments for ownership/history.
- Confirm there is a surviving owner or replacement path when removing a duplicate.
- **Liveness is not a property of the tracked tree.** `git grep` omits untracked files unless told otherwise, so a module whose only callers are uncommitted work in progress scans as unreferenced. Search untracked files too.
- A module named only in a hashed execution-surface declaration (a list of files whose hashes pin a run) has zero importers and is still load-bearing: deleting it raises at run start, which no import check can see. Validate a retirement by running the execution-path check, not only by importing what survived. After removing or rerouting dependents, import-check the surviving entrypoints.
- Confirm the target is not source data, experiment provenance, a completed-run record, or an artifact family protected by local instructions.
- Keep code that supports any publication: a submitted or published paper, abstract or poster. That covers the stages that produced its numbers and figures, their configs, the modules they reach and the figure renderers. Trace each publication's numbers to the runs behind them, and the runs to the code at HEAD. Where the paper declares its numbers in a claim-to-artifact system such as Attest (`attest.json`, `numbers/artifacts.json`, `numbers/claims.json`), start from those declarations; otherwise use its claim ledger, source list or figure receipts. A pinned commit preserves the exact producer, but readers, reviewers and a code release need the code in the live tree. The project's local instructions say where its publications live; if they don't, ask before deleting anything near published work.

If evidence is mixed, decide whether the path is stale anyway. A stale script may still be named in a README; the maintenance task is to update or delete stale docs along with the code when the documented command is no longer current. Mark "retire later" only when there is real active-use uncertainty, not merely because a weak reference exists. Do not delete code merely to reduce LOC.

## Research-Code Guardrails

Apply these defaults unless local instructions are stricter:

- Treat source data as read-only. Never delete source imaging, raw measurements, original labels, or other canonical raw data.
- Do not delete experiment outputs, QC artifacts, run directories, notes, intermediates, or completed-run configs just because a branch did not win.
- Do not retroactively edit configs or provenance for completed runs.
- Do not treat `.gitignore` as deletion permission.
- Do not delete annotation queues, review queues, or browser state without checking saved edits, metadata, QC flags, backups, and sidecars.
- Do not delete cache directories as generic cleanup; only remove caches with evidence that they are stale, retired, cheap to regenerate, and unlikely to be reused.
- Treat unused-code tools such as `vulture` as triage only; CLIs, dynamic config fields, plugin hooks, scheduler env vars, and notebook-used scripts often produce false positives.

## Editing Rules

- Work in small batches with one maintenance theme at a time.
- Preserve behavior unless the user explicitly asks for behavior changes.
- Prefer deleting an entire dead path over partially pruning internals.
- Prefer extending an existing shared owner over adding a new abstraction.
- Replace duplicate call sites when safe; leaving old and new paths side by side usually increases maintenance burden.
- Before centralizing helper stacks, classify semantic variants: exact/simple readers, required/non-empty readers, optional-empty path resolvers, field-aware strict parsers, lenient parsers, and domain-specific slugs. Extend the right shared owner when semantics match; leave a domain API in place when it deliberately encodes different behavior.
- Watch for shadowed helper names after mechanical rewrites, especially local functions renamed to shared helper names. Scan for remaining definitions and stale imports before validation.
- Do not keep backwards-compatible aliases, shims, fallback flags, or duplicate names unless the user explicitly asks for a transition period. Favor one clear current interface.
- When a refactor increases LOC, justify the increase in terms of reduced duplication, clearer ownership, or stronger contract enforcement.
- Update active docs/config references that would otherwise point to removed code.

## Parallel Agent Pattern

Use subagents only when the user explicitly allows delegation or parallel agent work.

Good parallel uses:

- Explorer agents scan disjoint areas read-only, such as package code, scripts, configs, docs/provenance, or CI.
- Worker agents implement bounded patches with disjoint write scopes after the main agent defines ownership.
- One worker edits package code while another edits tests/docs, if their write sets do not overlap.

Avoid:

- Parallel deletion without main-agent review.
- Multiple workers editing the same files or shared owners.
- Delegating the immediate blocking decision about whether deletion is safe.

The main agent owns integration, final review, validation, and the user-facing summary.

## Validate Proportionally

Use checks that match the risk:

- Narrow Python edits: targeted `python -m py_compile <files>` or `python -m compileall <package-or-dir>`.
- Shared behavior or broad refactors: relevant unit tests or smoke checks, plus compile checks.
- Shell wrapper edits: `bash -n <touched.sh>` and any repo wrapper-sourcing checks.
- Config edits: parse the config format and run the repo's loader/validator when present.
- Style-only or lint-sensitive edits: run the repo's formatter/linter only on touched paths when possible.

Avoid adding heavyweight, GPU-dependent, network-dependent, or cluster-scale checks for routine cleanup unless the user asks.

Always recompute the same LOC/file-count baseline after the pass and report the delta.

## Commit The Pass

After validation, commit the completed pass before reporting final status.

- Stage only files changed for this maintenance pass. Do not sweep unrelated dirty worktree changes into the commit.
- Use a concise maintenance commit message naming the theme, such as `chore: remove retired training entrypoints` or `refactor: centralize artifact writers`.
- If validation fails and cannot be fixed quickly, do not commit a broken pass unless the user explicitly asks for a checkpoint; report the failure and leave the diff unstaged or clearly scoped.
- Keep any real pre-pass checkpoint and the post-pass change commit separate so future agents can diff exactly what the pass did. When no real pre-pass checkpoint is needed, use the recorded starting `HEAD` as the before boundary.

## Track recurring duplication

For ongoing maintenance, append one dated row per substantive pass to the
existing project record. Use a pinned local tool and the same tracked
source set for each comparison. Keep the command, version, exclusions,
minimum match size and counting convention beside the first row. Record
commit, analyzed files and lines, matched lines and percentage, new and
removed matches, and the count of frequently edited complex functions
over the eligible total. Mark changes in scope or tool version and remeasure
the common baseline. Separate the pass's own effect from other commits.

Trace the largest or most consequential new matches to the change that
introduced them. Compare callers to distinguish avoidable duplication,
intentional independent controls and incidental similarities. Determine
why the author missed an existing implementation or needed another path.
Take one corrective action at the source and check whether that type of
copy recurs next time. Prioritize divergent scientific decisions over
raw line counts. A detector match alone never authorizes removal.

## Report

Lead with the maintenance result:

- Files deleted, merged, or refactored.
- Commit hashes for the starting boundary and post-pass change commit. State whether the starting boundary was an existing `HEAD` or a real pre-pass checkpoint; do not create or report empty checkpoint commits.
- Net LOC/file-count change using the same baseline commands.
- Evidence used to classify vestiges or duplicates.
- Validation run and any failures or skipped checks.
- Residual risk and the next 1-3 highest-yield maintenance candidates.
- The single best next-pass recommendation, including target area, evidence or expected yield, risk, and validation scope. Always include this after a maintenance pass, even when not asked explicitly.

## Keep Maintenance Separate From Active Work

Unless the project says otherwise, a cleanup backlog does not authorize
maintenance during scientific, implementation, experiment, or coordination work.
Run a maintenance pass when the user asks for one, as its own session or worker,
so it does not consume the attention of whoever owns the active work. If it
collides with an active owner, a frozen artifact, or a decision only the user can
make, report that exception.

Message other owners only when a change needs their approval or they asked for
the result. Batch questions into one message and put receipts and status in the
maintenance notebook, where owners can read them when they choose; every message
spends attention another workstream needs.

Deleting what your own change supersedes is not maintenance and is not restricted by
this rule; see `research-code-parsimony`.

## Maintain The Rules File, Do Not Accumulate It

A project rules file grows from incidents and shrinks with the code it guards.

- After any material mistake, near-miss, wasted compute, confusing workflow, or user
  correction, identify the general rule that would have prevented it and propose a
  concise change in the next substantive update. If an existing rule already covers
  the incident, explain why it was missed and propose clearer wording, placement, or
  triggers instead of a duplicate. Prefer reusable principles to incident-specific
  prohibitions.
- File a new rule in the topical section that owns its subject. Reserve a "critical
  invariants" section for rules whose violation destroys data, exposes protected
  information, or invalidates a result in a way that rerunning cannot repair; that
  section stays useful only while it stays short.
- **Retire a rule together with the code it guards.** When a change removes the last
  consumer of the mechanism, script, dataset, contract, or failure mode a rule exists
  to prevent, delete that rule in the same commit and say so in the commit message.
- Outside that same-commit case, do not open a rule-pruning pass on your own
  initiative or on any per-task or per-session schedule. Propose retirements only
  during a maintenance pass that already removed a whole mechanism family, or when
  the user asks. A rule whose mechanism still exists stays. Rare triggering is not
  evidence that a rule is dead: these rules are scar tissue from real incidents, and
  a redundant rule costs far less than a missing one.
