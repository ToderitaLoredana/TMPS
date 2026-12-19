"""State context for the lifecycle of one quiz attempt."""

from __future__ import annotations

from abc import ABC, abstractmethod
from enum import Enum

from .models import Answer, Question, QuizResult
from .observers import AnswerEvaluated, QuizCompleted, QuizEvent, QuizObserver
from .scoring import ScoringStrategy

# state pattern implementation, which allows us to encapsulate the behavior of a quiz attempt in different state classes.
class QuizPhase(Enum):
    """Externally visible lifecycle phases of a quiz attempt."""

    READY = "ready"
    RUNNING = "running"
    COMPLETED = "completed"


class QuizState(ABC):
    """State interface; each state owns behavior valid in one phase."""

    phase: QuizPhase

    @abstractmethod
    def start(self, context: QuizAttempt, total_questions: int) -> None:
        """Start an attempt or reject the transition."""

    @abstractmethod
    def submit(
        self,
        context: QuizAttempt,
        question: Question,
        selected_index: int,
        number: int,
    ) -> Answer:
        """Score one answer or reject it in the current state."""

    @abstractmethod
    def complete(self, context: QuizAttempt) -> QuizResult:
        """Finish an attempt or reject the transition."""


class ReadyState(QuizState):
    """Initial state: the attempt may start but cannot accept answers."""

    phase = QuizPhase.READY

    def start(self, context: QuizAttempt, total_questions: int) -> None:
        if total_questions < 0:
            raise ValueError("total_questions must not be negative")
        context._total_questions = total_questions
        context._transition_to(RunningState())

    def submit(
        self,
        context: QuizAttempt,
        question: Question,
        selected_index: int,
        number: int,
    ) -> Answer:
        raise RuntimeError("quiz is not running")

    def complete(self, context: QuizAttempt) -> QuizResult:
        raise RuntimeError("quiz is not running")


class RunningState(QuizState):
    """Active state: answers are scored and observers are notified."""

    phase = QuizPhase.RUNNING

    def start(self, context: QuizAttempt, total_questions: int) -> None:
        raise RuntimeError("quiz is already running")

    def submit(
        self,
        context: QuizAttempt,
        question: Question,
        selected_index: int,
        number: int,
    ) -> Answer:
        if not 1 <= number <= context._total_questions:
            raise ValueError("answer number is outside the quiz range")
        answer = Answer(
            question=question,
            selected_index=selected_index,
            points_awarded=context._scoring.score(question, selected_index),
            max_points=context._scoring.max_points(question),
        )
        context._answers.append(answer)
        context._notify(
            AnswerEvaluated(answer, number=number, total=context._total_questions)
        )
        return answer

    def complete(self, context: QuizAttempt) -> QuizResult:
        result = QuizResult(tuple(context._answers))
        context._transition_to(CompletedState())
        context._notify(QuizCompleted(result))
        return result


class CompletedState(QuizState):
    """Terminal state: lifecycle-changing operations are rejected."""

    phase = QuizPhase.COMPLETED

    def start(self, context: QuizAttempt, total_questions: int) -> None:
        raise RuntimeError("quiz is already completed")

    def submit(
        self,
        context: QuizAttempt,
        question: Question,
        selected_index: int,
        number: int,
    ) -> Answer:
        raise RuntimeError("quiz is already completed")

    def complete(self, context: QuizAttempt) -> QuizResult:
        raise RuntimeError("quiz is already completed")


class QuizAttempt:
    """State context and Observer subject for one scored quiz attempt."""

    def __init__(
        self,
        scoring: ScoringStrategy,
        observers: tuple[QuizObserver, ...] = (),
    ) -> None:
        self._scoring = scoring
        self._observers = list(observers)
        self._answers: list[Answer] = []
        self._total_questions = 0
        self._state: QuizState = ReadyState()

    @property
    def phase(self) -> QuizPhase:
        return self._state.phase

    def attach(self, observer: QuizObserver) -> None:
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer: QuizObserver) -> None:
        if observer in self._observers:
            self._observers.remove(observer)

    def start(self, total_questions: int) -> None:
        self._state.start(self, total_questions)

    def submit(
        self,
        question: Question,
        selected_index: int,
        number: int,
    ) -> Answer:
        return self._state.submit(self, question, selected_index, number)

    def complete(self) -> QuizResult:
        return self._state.complete(self)

    def _transition_to(self, state: QuizState) -> None:
        self._state = state

    def _notify(self, event: QuizEvent) -> None:
        for observer in tuple(self._observers):
            observer.update(event)
