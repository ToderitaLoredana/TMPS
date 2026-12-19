"""Scoring rules.

A strategy owns both halves of a scoring scheme: the points an answer earns
and the maximum those points are measured against. Keeping the maximum here
prevents scoring rules from leaking into the session or the presenters.
"""
# contains the different scoring rules 
from __future__ import annotations

from abc import ABC, abstractmethod

from .models import Difficulty, Question

# strategy pattern implementation, which allows us to define a family of scoring algorithms and make them interchangeable.
class ScoringStrategy(ABC):
    """Abstraction every scoring scheme implements."""

    @abstractmethod
    def score(self, question: Question, selected_index: int) -> float:
        """Points earned by answering `question` with `selected_index`."""

    @abstractmethod
    def max_points(self, question: Question) -> float:
        """Points obtainable for `question` under this scheme."""

    @property
    def name(self) -> str:
        return type(self).__name__


class SimpleScoring(ScoringStrategy):
    """One point for a correct answer, nothing for a wrong one."""

    def score(self, question: Question, selected_index: int) -> float:
        return 1.0 if selected_index == question.correct_index else 0.0

    def max_points(self, question: Question) -> float:
        return 1.0


class NegativeMarkingScoring(ScoringStrategy):
    """One point for a correct answer, a penalty for a wrong one."""

    def __init__(self, penalty: float = 0.5) -> None:
        if penalty < 0:
            raise ValueError("penalty must not be negative")
        self._penalty = penalty

    def score(self, question: Question, selected_index: int) -> float:
        if selected_index == question.correct_index:
            return 1.0
        return -self._penalty

    def max_points(self, question: Question) -> float:
        return 1.0


DEFAULT_WEIGHTS: dict[Difficulty, float] = {
    Difficulty.EASY: 1.0,
    Difficulty.MEDIUM: 2.0,
    Difficulty.HARD: 3.0,
}


class WeightedByDifficultyScoring(ScoringStrategy):
    """Harder questions are worth more points."""

    def __init__(self, weights: dict[Difficulty, float] | None = None) -> None:
        self._weights = dict(weights) if weights is not None else dict(DEFAULT_WEIGHTS)

    def score(self, question: Question, selected_index: int) -> float:
        if selected_index == question.correct_index:
            return self.max_points(question)
        return 0.0

    def max_points(self, question: Question) -> float:
        return self._weights[question.difficulty]
