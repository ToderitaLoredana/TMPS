"""Builder for assembling a QuizSession one collaborator at a time."""
# instantiate the objects in more steps, instead of all at once, and validate that all required components are present before creating the QuizSession.

from __future__ import annotations

from .answer_sources import AnswerSource
from .presentation import QuizView, ResultPresenter
from .question_banks import QuestionBank
from .scoring import ScoringStrategy
from .session import QuizSession


class QuizSessionBuilder:
    """Fluent Builder that validates the session before creating it."""

    def __init__(self) -> None:
        self._bank: QuestionBank | None = None
        self._scoring: ScoringStrategy | None = None
        self._answer_source: AnswerSource | None = None
        self._view: QuizView | None = None
        self._presenter: ResultPresenter | None = None

    def with_bank(self, bank: QuestionBank) -> QuizSessionBuilder:
        self._bank = bank
        return self

    def with_scoring(self, scoring: ScoringStrategy) -> QuizSessionBuilder:
        self._scoring = scoring
        return self

    def with_answer_source(self, answer_source: AnswerSource) -> QuizSessionBuilder:
        self._answer_source = answer_source
        return self

    def with_view(self, view: QuizView) -> QuizSessionBuilder:
        self._view = view
        return self

    def with_presenter(self, presenter: ResultPresenter) -> QuizSessionBuilder:
        self._presenter = presenter
        return self

    def build(self) -> QuizSession:
        components = {
            "bank": self._bank,
            "scoring": self._scoring,
            "answer source": self._answer_source,
            "view": self._view,
            "presenter": self._presenter,
        }
        missing = [name for name, component in components.items() if component is None]
        if missing:
            raise ValueError("missing quiz components: " + ", ".join(missing))

        assert self._bank is not None
        assert self._scoring is not None
        assert self._answer_source is not None
        assert self._view is not None
        assert self._presenter is not None
        return QuizSession(
            bank=self._bank,
            scoring=self._scoring,
            answer_source=self._answer_source,
            view=self._view,
            presenter=self._presenter,
        )
