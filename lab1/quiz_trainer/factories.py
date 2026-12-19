"""Factory Method implementations for creating question banks."""
# Creates the objects indirectly, allowing subclasses to choose the concrete type of question bank to create.

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterable

from .models import Question
from .question_banks import InMemoryQuestionBank, QuestionBank, ShuffledQuestionBank


class QuestionBankCreator(ABC):
    """Creator whose factory method chooses the concrete question bank."""

# in abstract method we should specify firstly the contract, then the behaviour
    @abstractmethod
    def create_bank(self, questions: Iterable[Question]) -> QuestionBank:
        """Create a bank for the supplied questions."""


class FixedQuestionBankCreator(QuestionBankCreator):
    """Creates a bank that retains declaration order."""

    def create_bank(self, questions: Iterable[Question]) -> QuestionBank:
        return InMemoryQuestionBank(questions)


class ShuffledQuestionBankCreator(QuestionBankCreator):
    """Creates a shuffled bank with an optional size and reproducible seed."""

    def __init__(self, size: int | None = None, seed: int | None = None) -> None:
        self._size = size
        self._seed = seed

    def create_bank(self, questions: Iterable[Question]) -> QuestionBank:
        source = InMemoryQuestionBank(questions)
        return ShuffledQuestionBank(source, size=self._size, seed=self._seed)
