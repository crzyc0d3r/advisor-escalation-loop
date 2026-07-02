"""Cost-aware model wrappers for the executor/advisor pattern.

Both models are mocked so the demo runs offline and deterministically.
A "model" here is anything that can attempt a task step and (optionally)
produce advice for another model. Swap in a real API client by
implementing the same three methods and reading credentials from an
environment variable such as ``LLM_API_KEY``.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field


@dataclass
class Usage:
    """Running totals for one model instance."""

    calls: int = 0
    tokens: int = 0
    cost_usd: float = 0.0


@dataclass
class MockModel:
    """A simulated LLM with a skill level and a billing rate.

    ``skill`` and step ``difficulty`` live on the same scale; the chance
    of completing a step in one attempt grows with (skill - difficulty).
    """

    name: str
    skill: float
    cost_per_1k_tokens: float
    tokens_per_call: tuple[int, int] = (150, 900)
    usage: Usage = field(default_factory=Usage)

    def attempt_step(self, difficulty: float, hint: float, rng: random.Random) -> bool:
        """Try to complete one task step. Returns True on success.

        ``hint`` is extra effective skill contributed by advisor guidance.
        """
        tokens = rng.randint(*self.tokens_per_call)
        self._bill(tokens)
        p_success = _clamp(0.5 + 1.2 * (self.skill + hint - difficulty), 0.02, 0.98)
        return rng.random() < p_success

    def advise(self, difficulty: float, rng: random.Random) -> float:
        """Produce guidance for a stuck executor.

        Advisors send short, dense responses (roughly 400-700 tokens per
        consultation), so a consultation is far cheaper than having the
        advisor run the whole task. Returns the hint strength.
        """
        tokens = rng.randint(400, 700)
        self._bill(tokens)
        return rng.uniform(0.45, 0.75) * min(1.0, self.skill)

    def _bill(self, tokens: int) -> None:
        self.usage.calls += 1
        self.usage.tokens += tokens
        self.usage.cost_usd += tokens / 1000.0 * self.cost_per_1k_tokens


def _clamp(x: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, x))


def make_executor() -> MockModel:
    """A cheap, fast model: good at routine steps, shaky on hard ones."""
    return MockModel(name="executor", skill=0.82, cost_per_1k_tokens=0.003)


def make_advisor() -> MockModel:
    """A frontier-class model: much stronger, five times the price."""
    return MockModel(name="advisor", skill=1.15, cost_per_1k_tokens=0.015)
