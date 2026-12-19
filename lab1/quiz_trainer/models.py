"""Domain model of the quiz trainer.

These objects carry data between collaborators. They depend on nothing else
in the project, which keeps every other module free to change independently.
"""
#define the main data objects used in the quiz trainer: Question, Answer, QuizResult, Difficulty, and PASS_PERCENTAGE.
from __future__ import annotations

from dataclasses import dataclass, replace
from enum import Enum

PASS_PERCENTAGE = 60.0
"""Minimum percentage required to pass a quiz."""


class Difficulty(Enum):
    """How much a question is worth under difficulty-aware scoring."""

    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


def option_letter(index: int) -> str:
    """Return the letter used to label an option: 0 -> 'a', 1 -> 'b', ..."""
    return chr(ord("a") + index)


@dataclass(frozen=True)
class Question:
    """A single multiple-choice question with exactly one correct option."""

    id: int
    text: str
    options: tuple[str, ...]
    correct_index: int
    difficulty: Difficulty

    def __post_init__(self) -> None:
        if len(self.options) < 2:
            raise ValueError(f"question {self.id} needs at least two options")
        if not 0 <= self.correct_index < len(self.options):
            raise ValueError(f"question {self.id} has an out-of-range correct_index")

    @property
    def correct_option(self) -> str:
        return self.options[self.correct_index]

# creates a clone of the parent class, without coupling them
    def clone(self, **changes: object) -> Question:
        """Create an independent question derived from this prototype."""
        return replace(self, **changes)


@dataclass(frozen=True)
class Answer:
    """One participant answer together with the points it earned."""

    question: Question
    selected_index: int
    points_awarded: float
    max_points: float

    @property
    def is_correct(self) -> bool:
        return self.selected_index == self.question.correct_index

    @property
    def selected_option(self) -> str:
        return self.question.options[self.selected_index]


@dataclass(frozen=True)
class QuizResult:
    """The outcome of a finished quiz session."""

    answers: tuple[Answer, ...]

    @property
    def total_points(self) -> float:
        return sum(answer.points_awarded for answer in self.answers)

    @property
    def max_points(self) -> float:
        return sum(answer.max_points for answer in self.answers)

    @property
    def percentage(self) -> float:
        if self.max_points == 0:
            return 0.0
        return self.total_points / self.max_points * 100

    @property
    def correct_count(self) -> int:
        return sum(1 for answer in self.answers if answer.is_correct)

    @property
    def question_count(self) -> int:
        return len(self.answers)

    @property
    def passed(self) -> bool:
        return self.percentage >= PASS_PERCENTAGE
