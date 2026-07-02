"""Synthetic multi-step agent tasks.

Each task is a sequence of steps with varying difficulty. Most steps are
routine (well within the cheap model's ability); a minority are hard
enough that only frontier-level reasoning resolves them reliably.
"""

from __future__ import annotations

import random
from dataclasses import dataclass


@dataclass
class Task:
    task_id: int
    steps: list[float]  # difficulty per step, same scale as model skill


def make_tasks(n: int, seed: int = 7) -> list[Task]:
    rng = random.Random(seed)
    tasks = []
    for i in range(n):
        n_steps = rng.randint(3, 8)
        steps = [rng.uniform(0.05, 1.15) for _ in range(n_steps)]
        tasks.append(Task(task_id=i, steps=steps))
    return tasks
