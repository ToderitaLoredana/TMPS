"""Question sources.

A bank decides *which* questions are asked and in *what order*. Nothing here
knows how answers are read, scored or displayed.
"""

from __future__ import annotations

import random
from abc import ABC, abstractmethod
from collections.abc import Iterable

from .models import Question


class QuestionBank(ABC):
    """Abstraction every question source implements."""

    @abstractmethod
    def get_questions(self) -> tuple[Question, ...]:
        """Return the questions to ask, in the order they should be asked."""


class InMemoryQuestionBank(QuestionBank):
    """Serves a fixed list of questions in declaration order."""

    def __init__(self, questions: Iterable[Question]) -> None:
        self._questions = tuple(questions)
        if not self._questions:
            raise ValueError("a question bank cannot be empty")

    def get_questions(self) -> tuple[Question, ...]:
        return self._questions


class ShuffledQuestionBank(QuestionBank):
    """Shuffles another bank and optionally keeps only ``size`` questions.

    This class both implements and consumes QuestionBank, so it extends any
    existing bank without that bank being modified.
    """

    def __init__(
        self,
        source: QuestionBank,
        size: int | None = None,
        rng: random.Random | None = None,
        seed: int | None = None,
    ) -> None:
        if size is not None and size < 1:
            raise ValueError("size must be at least 1")
        if rng is not None and seed is not None:
            raise ValueError("pass either rng or seed, not both")
        self._source = source
        self._size = size
        self._rng = rng if rng is not None else random.Random(seed)

    def get_questions(self) -> tuple[Question, ...]:
        available = list(self._source.get_questions())
        self._rng.shuffle(available)
        if self._size is not None:
            available = available[: self._size]
        return tuple(available)


# Backward-compatible name used by the first version of the laboratory.
RandomSubsetBank = ShuffledQuestionBank
