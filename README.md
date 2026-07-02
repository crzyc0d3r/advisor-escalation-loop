# advisor-escalation-loop

A minimal, offline simulation of the **advisor pattern** for agents: a
cheap executor model runs the task loop, and an expensive frontier model
is consulted *only* at the moments the executor gets stuck. The advisor
returns a short, dense piece of guidance (a plan or correction) rather
than taking over the task, so you pay frontier prices for a few hundred
tokens per consultation instead of for every token of the run.

## Why this pattern matters

Two independent lines of work converge on the same idea:

- **Runtime escalation.** Wire a stronger model in as a tool the
  executor can call mid-task. The executor handles tools and iteration
  at cheap-model rates; the advisor is billed only for its short
  responses. Reported results show a small executor with an on-demand
  advisor closing most of the quality gap to running the frontier model
  end-to-end, at a fraction of the cost.
- **Trained advisors.** The "Advisor Models" line of research
  ([arXiv:2510.02453](https://arxiv.org/abs/2510.02453)) trains a small
  model with RL to generate per-instance advice that is injected into a
  frozen black-box model's prompt, substantially lifting the black-box
  model's scores without touching its weights.

Both point at the same principle: you do not need the most powerful
model on every token — you need it at the right moments, for the right
inputs. This repo makes that trade-off measurable with deterministic
mock models, so the control flow and the cost accounting are the object
of study rather than any particular API.

## Code map

| File | What it does |
| --- | --- |
| `models.py` | `MockModel` with a skill level and billing rate; `attempt_step` (execution) and `advise` (short consultation) both meter tokens and cost |
| `tasks.py` | Generates multi-step tasks; most steps are routine, a minority are frontier-hard |
| `loop.py` | The three strategies: `executor_only`, `advisor_on_demand`, `advisor_end_to_end` |
| `main.py` | Runs all three over the same task set and prints solve rate, total cost, cost per task, and advisor call count |

## How the escalation loop works

```mermaid
flowchart TD
    S[Next task step] --> E[Executor attempts step<br/>cheap rate]
    E -->|success| S
    E -->|fails twice| A[Consult advisor<br/>400-700 tokens at frontier rate]
    A --> H[Advice injected into executor context]
    H --> R[Executor retries with guidance]
    R -->|success| S
    R -->|fails| F[Task failed]
```

## Run it

```bash
python main.py --tasks 300 --seed 42
```

No third-party dependencies (stdlib only). Expected shape of the
output: `advisor on demand` lands near `advisor end-to-end` on solve
rate while its cost per task stays close to `executor only`.

## Swapping in real models

`MockModel` is the only thing to replace: implement `attempt_step` /
`advise` against a real API client, reading credentials from an
environment variable (e.g. `LLM_API_KEY=<your-key>`). The strategies in
`loop.py` are model-agnostic.
