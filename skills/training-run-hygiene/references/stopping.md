# Connect the shared early stopper

Pin the skill revision in the run environment. Import
[`scripts/early_stopping.py`](../scripts/early_stopping.py) from that revision.
Keep split checks, metrics, checkpoint I/O and distributed stop signaling in
the project. Bind each receipt to the same run, phase, config, development
roster and checkpoint before passing it in. Persist the ordered receipts
and decision with the run. Replay them on restart.

1. Before launch call `decide(policy=policy, records=[], step=0, ended=False)`.
   The policy must allow a full patience window after warmup. Use optimizer
   steps, including for a schedule derived from exposure. Supply the complete
   planned list of development steps through the safety cap. The first
   eligible step initializes the best score. Earlier scores are diagnostic.
2. Before each update call `check_rates(actual, expected, floors)` with
   mappings keyed by active parameter group. Read actual rates from the
   optimizer, expected rates independently from the configured schedule,
   and floors from the same config. Exclude intentionally frozen groups.
   For constant rates use zero as the lower bound. Surface exceptions as
   blocking errors. Save the applied rates with the corresponding step.
3. On validation arrival, resume, termination and publication, call
   `decide(**payload)` with all receipts due so far, current optimizer step,
   and `ended` true only once training has ended. Pending or failed records
   need only step and status. Replace them on completion. Missing steps
   block later decisions. A stop request freezes selection at the triggering
   evaluation even if the trainer has already run ahead. Stop safely on
   `stop`, save the best weights and drain required work. Report any
   validation failure and repair it before accepting a result.
4. Save the independent health verdict. Set `reviewed_step` only from an
   affirmative verdict bound to these exact inputs and trigger. Invalidate
   it on any change. Omit it on pending or failed review. A full patience
   window at a decayed floor requires further investigation. Use `final`
   for the reporting decision. A missing record, exception or nonfinal
   response blocks promotion. Preserve the latest reason in progress views.

For an automated report, feed the same payload to
`python scripts/early_stopping.py < evidence.json` from the skill directory.
Exit zero permits reporting the selected checkpoint. Other exits block
final claims. Use the Python API for live monitoring.

Illustrative input only. The first validation is complete and the second
is pending. No numeric settings here are defaults.

```json
{
  "policy": {
    "metric": "loss", "split": "development", "mode": "min",
    "steps": [100, 200, 300, 400], "first_eligible": 100,
    "patience": 2, "min_delta": 0.01, "floors": {"encoder": 0.000001}
  },
  "step": 230, "ended": false,
  "records": [
    {"step": 100, "split": "development", "metric": "loss",
     "status": "complete", "score": 0.55,
     "lr": {"encoder": 0.001}, "expected_lr": {"encoder": 0.001}},
    {"step": 200, "status": "pending"}
  ]
}
```

Patience counts completed checks since the last meaningful improvement.
Small gains accumulate against that anchor. The best checkpoint tracks
even smaller improvements. With zero minimum change a tie still consumes
patience. Hold test scores outside this interface.
