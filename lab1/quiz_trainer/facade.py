"""A simple Facade over Quiz Trainer's construction and execution subsystem."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterable

from .access import AccessPolicy, AuthorizedQuizProxy
from .answer_sources import AnswerSource
from .builders import QuizSessionBuilder
from .factories import QuestionBankCreator
from .models import Question, QuizResult
from .presentation import QuizView, ResultPresenter
from .question_banks import (
    LimitedQuestionBank,
    QuestionBank,
    ShuffledQuestionBank,
)
from .scoring import ScoringStrategy


class QuestionBankTransformation(ABC):
    """Extensible configuration object that applies one bank decorator."""

    @abstractmethod
    def apply(self, bank: QuestionBank) -> QuestionBank:
        """Wrap and return ``bank`` without changing the original object."""


class ShuffleQuestions(QuestionBankTransformation):
    """Configure the Facade to add a seeded shuffle decorator."""

    def __init__(self, seed: int | None = None) -> None:
        self._seed = seed

    def apply(self, bank: QuestionBank) -> QuestionBank:
        return ShuffledQuestionBank(bank, seed=self._seed)


class LimitQuestions(QuestionBankTransformation):
    """Configure the Facade to add a limiting decorator."""

    def __init__(self, limit: int) -> None:
        self._limit = limit

    def apply(self, bank: QuestionBank) -> QuestionBank:
        return LimitedQuestionBank(bank, limit=self._limit)

# implementation of the Facade pattern, which provides a simplified interface to a complex subsystem of classes.
class QuizApplicationFacade:
    """Build and run a protected, decorated quiz through one operation."""

    def __init__(
        self,
        questions: Iterable[Question],
        creator: QuestionBankCreator,
        transformations: Iterable[QuestionBankTransformation],
        scoring: ScoringStrategy,
        answer_source: AnswerSource,
        view: QuizView,
        presenter: ResultPresenter,
        access_policy: AccessPolicy,
    ) -> None:
        self._questions = tuple(questions)
        self._creator = creator
        self._transformations = tuple(transformations)
        self._scoring = scoring
        self._answer_source = answer_source
        self._view = view
        self._presenter = presenter
        self._access_policy = access_policy

    def run_quiz(self, role: str) -> QuizResult:
        """Assemble the subsystem and run it through a protection Proxy."""
        bank = self._creator.create_bank(self._questions)
        for transformation in self._transformations:
            bank = transformation.apply(bank)

        session = (
            QuizSessionBuilder()
            .with_bank(bank)
            .with_scoring(self._scoring)
            .with_answer_source(self._answer_source)
            .with_view(self._view)
            .with_presenter(self._presenter)
            .build()
        )
        protected_session = AuthorizedQuizProxy(
            subject=session,
            policy=self._access_policy,
            role=role,
        )
        return protected_session.run()

