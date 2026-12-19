"""Observer collaborators for quiz progress and completion events."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from .models import Answer, QuizResult

# observer pattern implementation, which allows us to define a one-to-many dependency between objects so that when one object changes state, all its dependents are notified and updated automatically.
class QuizEvent(ABC):
    """Marker abstraction for events published by a quiz attempt."""


@dataclass(frozen=True)
class AnswerEvaluated(QuizEvent):
    """Published after one answer has been scored."""

    answer: Answer
    number: int
    total: int


@dataclass(frozen=True)
class QuizCompleted(QuizEvent):
    """Published after the attempt enters its completed state."""

    result: QuizResult


class QuizObserver(ABC):
    """Observer interface implemented by independent event consumers."""

    @abstractmethod
    def update(self, event: QuizEvent) -> None:
        """React to a quiz event without changing the subject."""


class EventLogObserver(QuizObserver):
    """Records a readable chronological event log for auditing and demos."""

    def __init__(self) -> None:
        self._messages: list[str] = []

    @property
    def messages(self) -> tuple[str, ...]:
        return tuple(self._messages)

    def update(self, event: QuizEvent) -> None:
        if isinstance(event, AnswerEvaluated):
            outcome = "correct" if event.answer.is_correct else "wrong"
            self._messages.append(f"answer {event.number}/{event.total}: {outcome}")
        elif isinstance(event, QuizCompleted):
            result = event.result
            self._messages.append(
                f"quiz completed: {result.correct_count}/{result.question_count}"
            )


class QuizStatisticsObserver(QuizObserver):
    """Accumulates statistics independently from the quiz session."""

    def __init__(self) -> None:
        self.answers_seen = 0
        self.correct_answers = 0
        self.completions_seen = 0

    def update(self, event: QuizEvent) -> None:
        if isinstance(event, AnswerEvaluated):
            self.answers_seen += 1
            if event.answer.is_correct:
                self.correct_answers += 1
        elif isinstance(event, QuizCompleted):
            self.completions_seen += 1
