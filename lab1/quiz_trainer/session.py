"""The high-level orchestrator of a quiz run."""
# Contains QuizSession, which coordinates the complete quiz.    
from __future__ import annotations

from abc import ABC, abstractmethod

from .answer_sources import AnswerSource
from .attempt import QuizAttempt
from .models import QuizResult
from .observers import QuizObserver
from .presentation import QuizView, ResultPresenter
from .question_banks import QuestionBank
from .scoring import ScoringStrategy

# implementation of the Proxy pattern, which allows us to control access to a QuizSession without modifying it.
class QuizRunner(ABC):
    """Subject interface shared by real quiz sessions and their proxies."""

    @abstractmethod
    def run(self) -> QuizResult:
        """Execute a quiz and return its result."""


class QuizSession(QuizRunner):
    """Runs one quiz from the first question to the rendered result.

    Every collaborator is received as an abstraction, so this class contains
    no input(), no print() and no branching on any collaborator's concrete
    type: its only job is the order in which the steps happen.
    """

    def __init__(
        self,
        bank: QuestionBank,
        scoring: ScoringStrategy,
        answer_source: AnswerSource,
        view: QuizView,
        presenter: ResultPresenter,
        observers: tuple[QuizObserver, ...] = (),
    ) -> None:
        self._bank = bank
        self._scoring = scoring
        self._answer_source = answer_source
        self._view = view
        self._presenter = presenter
        self._observers = observers

    def run(self) -> QuizResult:
        questions = self._bank.get_questions()
        total = len(questions)
        attempt = QuizAttempt(self._scoring, self._observers)
        attempt.start(total)

        for number, question in enumerate(questions, start=1):
            self._view.show_question(question, number, total)
            selected_index = self._answer_source.read_answer(question)
            answer = attempt.submit(question, selected_index, number)
            self._view.show_feedback(answer)

        result = attempt.complete()
        self._presenter.present(result)
        return result
