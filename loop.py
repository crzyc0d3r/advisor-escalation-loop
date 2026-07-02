"""The three execution strategies compared by the demo.

1. executor_only     - cheap model does everything, retries on failure.
2. advisor_on_demand - cheap model executes; when a step resists two
                       attempts, it consults the expensive advisor once
                       and retries with the advice in context.
3. advisor_end_to_end - expensive model does every step itself.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from models import MockModel
from tasks import Task


@dataclass
class RunResult:
    solved: bool
    consultations: int = 0


def executor_only(task: Task, executor: MockModel, rng: random.Random,
                  max_attempts: int = 3) -> RunResult:
    for difficulty in task.steps:
        if not _try(executor, difficulty, 0.0, max_attempts, rng):
            return RunResult(solved=False)
    return RunResult(solved=True)


def advisor_on_demand(task: Task, executor: MockModel, advisor: MockModel,
                      rng: random.Random, attempts_before: int = 2,
                      attempts_after: int = 2) -> RunResult:
    consultations = 0
    for difficulty in task.steps:
        if _try(executor, difficulty, 0.0, attempts_before, rng):
            continue
        # Stuck: escalate this one decision to the advisor, then retry
        # with the advice injected as extra effective skill.
        hint = advisor.advise(difficulty, rng)
        consultations += 1
        if not _try(executor, difficulty, hint, attempts_after, rng):
            return RunResult(solved=False, consultations=consultations)
    return RunResult(solved=True, consultations=consultations)


def advisor_end_to_end(task: Task, advisor: MockModel, rng: random.Random,
                       max_attempts: int = 3) -> RunResult:
    for difficulty in task.steps:
        if not _try(advisor, difficulty, 0.0, max_attempts, rng):
            return RunResult(solved=False)
    return RunResult(solved=True)


def _try(model: MockModel, difficulty: float, hint: float,
         attempts: int, rng: random.Random) -> bool:
    return any(model.attempt_step(difficulty, hint, rng) for _ in range(attempts))
