"""Compare executor-only, advisor-on-demand, and advisor-end-to-end.

Run:
    python main.py [--tasks 300] [--seed 42]
"""

from __future__ import annotations

import argparse
import random

from loop import advisor_end_to_end, advisor_on_demand, executor_only
from models import make_advisor, make_executor
from tasks import make_tasks


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tasks", type=int, default=300)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    tasks = make_tasks(args.tasks, seed=args.seed)
    rows = []

    # --- Strategy 1: cheap executor only -------------------------------
    rng = random.Random(args.seed)
    executor = make_executor()
    solved = sum(executor_only(t, executor, rng).solved for t in tasks)
    rows.append(("executor only", solved, executor.usage.cost_usd, 0, 0))

    # --- Strategy 2: executor + on-demand advisor -----------------------
    rng = random.Random(args.seed)
    executor, advisor = make_executor(), make_advisor()
    consultations = 0
    solved = 0
    for t in tasks:
        result = advisor_on_demand(t, executor, advisor, rng)
        solved += result.solved
        consultations += result.consultations
    cost = executor.usage.cost_usd + advisor.usage.cost_usd
    rows.append(("advisor on demand", solved, cost, consultations,
                 advisor.usage.cost_usd))

    # --- Strategy 3: advisor end-to-end ---------------------------------
    rng = random.Random(args.seed)
    advisor = make_advisor()
    solved = sum(advisor_end_to_end(t, advisor, rng).solved for t in tasks)
    rows.append(("advisor end-to-end", solved, advisor.usage.cost_usd, 0, 0))

    # --- Report ----------------------------------------------------------
    n = len(tasks)
    print(f"\n{n} multi-step tasks, seed={args.seed}\n")
    header = f"{'strategy':<20}{'solve rate':>12}{'total cost':>12}{'cost/task':>12}{'advisor calls':>15}"
    print(header)
    print("-" * len(header))
    for name, solved, cost, calls, adv_cost in rows:
        print(f"{name:<20}{solved / n:>11.1%}{cost:>11.2f}$"
              f"{cost / n * 100:>10.3f}c{calls:>15d}")
    print()
    print("Reading the table: the on-demand strategy should recover most of")
    print("the end-to-end advisor's solve rate while paying close to")
    print("executor-only prices, because frontier reasoning is bought only")
    print("at the moments the executor is actually stuck.")


if __name__ == "__main__":
    main()
