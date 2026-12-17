"""Replay one training phase's development scores. No trainer dependencies."""

import json
import math
import sys


# Each phase gets two lower-rate opportunities to improve before stopping.
REDUCTIONS = 2
FACTOR = 0.2


def number(x):
    return type(x) in (int, float) and math.isfinite(x)


def check_rates(actual, expected, floors):
    """Compare each active optimizer group's applied rate to the declared schedule."""
    if not floors or actual.keys() != floors.keys() or expected.keys() != floors.keys():
        raise ValueError("Missing or unexpected active learning-rate group")
    for group, rate in actual.items():
        target, floor = expected[group], floors[group]
        if (
            not all(map(number, (rate, target, floor)))
            or not 0 <= floor <= rate
            or rate <= 0
        ):
            raise ValueError(f"Invalid applied learning rate for {group}")
        if not math.isclose(rate, target, rel_tol=1e-6):
            raise ValueError(f"Applied learning rate differs from schedule for {group}")


def decide(*, policy, records, step, ended, reviewed_step=None):
    """Replay ordered immutable receipts, including after a restart or backlog."""
    steps = policy["steps"]
    patience = policy["patience"]
    delta = policy["min_delta"]
    start = policy["first_eligible"]
    floors = policy["floors"]
    if (
        policy["split"] != "development"
        or not policy["metric"]
        or policy["mode"] not in ("min", "max")
        or type(patience) is not int
        or patience < 1
        or not number(delta)
        or delta < 0
        or type(step) is not int
        or step < 0
        or type(ended) is not bool
        or not steps
        or any(type(i) is not int or i < 0 for i in steps)
        or sorted(set(steps)) != steps
        or type(start) is not int
        or start not in steps
        or len(steps) - steps.index(start) <= (REDUCTIONS + 1) * patience
        or not floors
        or any(not number(x) or x < 0 for x in floors.values())
    ):
        raise ValueError("Invalid development policy or too few scheduled evaluations")
    scheduled = set(steps)
    by_step = {}
    for row in records:
        i = row["step"]
        if type(i) is not int or i not in scheduled or i > step or i in by_step:
            raise ValueError("Duplicate, future or unscheduled validation")
        by_step[i] = row

    result = dict(
        status="training",
        stop=False,
        final=False,
        best_step=None,
        best_score=None,
        stale=0,
        trigger=None,
        reductions=[],
        next_lr=None,
    )
    direction = 1 if policy["mode"] == "max" else -1
    anchor = best = None
    for i in steps:
        if i > step:
            break
        row = by_step.get(i)
        if row is None or row["status"] == "pending":
            return dict(result, status="pending_validation", waiting_for=i)
        if row["status"] != "complete":
            return dict(result, status="validation_failed", waiting_for=i)
        if row["split"] != "development" or row["metric"] != policy["metric"]:
            raise ValueError("Wrong split or metric")
        check_rates(row["lr"], row["expected_lr"], floors)
        if not number(row["score"]):
            raise ValueError("Nonfinite validation metric")
        if i < start or result["stop"]:
            continue
        # The declared schedule controls warmup. Once eligible, every receipt
        # must also agree with the preceding decision, even after a restart.
        if result["next_lr"] is None:
            result["next_lr"] = dict(row["expected_lr"])
        else:
            check_rates(row["lr"], result["next_lr"], floors)
        score = direction * row["score"]
        if best is None or score > best:
            best = score
            result.update(best_step=i, best_score=row["score"])
        if anchor is None or (score > anchor and score - anchor >= delta):
            anchor = score
            result["stale"] = 0
        else:
            result["stale"] += 1
            if result["stale"] < patience:
                continue
            if len(result["reductions"]) == REDUCTIONS:
                result.update(stop=True, trigger=i)
                continue
            proposed = {k: lr * FACTOR for k, lr in result["next_lr"].items()}
            blocked = [k for k, lr in proposed.items() if lr <= floors[k]]
            if blocked:
                return dict(
                    result,
                    status="review_learning_rate",
                    groups=blocked,
                    stop=True,
                    trigger=i,
                )
            result["reductions"].append(i)
            result.update(stale=0, next_lr=proposed)
    if not result["stop"]:
        if ended or step >= steps[-1]:
            result["status"] = "inconclusive_limit_or_interruption"
        elif result["reductions"] and result["reductions"][-1] == step:
            result["status"] = "reduce_lr"
        return result
    if not ended:
        return dict(result, status="stop_requested")
    if type(reviewed_step) is not int or reviewed_step != result["trigger"]:
        return dict(result, status="review_required")
    return dict(result, status="validation_plateau", final=True)


if __name__ == "__main__":
    try:
        decision = decide(**json.load(sys.stdin))
    except (KeyError, ValueError, TypeError, AttributeError, OverflowError) as exc:
        decision = dict(status="invalid_evidence", error=str(exc), final=False)
    print(json.dumps(decision, allow_nan=False))
    sys.exit(0 if decision["final"] else 1)
