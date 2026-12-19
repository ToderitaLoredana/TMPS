"""Answer input channels.

An answer source is the only place that knows where an answer comes from.
Because QuizSession depends on this abstraction it never calls input(), which
is what makes the quiz runnable both interactively and from a script.
"""
# controls where answers come from 

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence

from .models import Question, option_letter


class AnswerSource(ABC):
    """Abstraction every answer input channel implements."""

    @abstractmethod
    def read_answer(self, question: Question) -> int:
        """Return a valid option index for `question`."""


class ConsoleAnswerSource(AnswerSource):
    """Reads an option letter from standard input, re-asking while invalid."""

    def read_answer(self, question: Question) -> int:
        last = option_letter(len(question.options) - 1)
        while True:
            raw = input("  Your answer: ").strip().lower()
            index = self._parse(raw, len(question.options))
            if index is not None:
                return index
            print(f"  Please enter a letter between 'a' and '{last}'.")

    @staticmethod
    def _parse(raw: str, option_count: int) -> int | None:
        if len(raw) != 1:
            return None
        index = ord(raw) - ord("a")
        return index if 0 <= index < option_count else None


class ScriptedAnswerSource(AnswerSource):
    """Replays a predefined list of answers, one per question.

    Used for reproducible demonstration runs: the same answers can be scored
    by different strategies and the output stays comparable.
    """

    def __init__(self, answers: Sequence[int]) -> None:
        self._answers = list(answers)
        self._position = 0

    def read_answer(self, question: Question) -> int:
        if self._position >= len(self._answers):
            raise IndexError("the script ran out of answers")
        selected = self._answers[self._position]
        self._position += 1
        if not 0 <= selected < len(question.options):
            raise ValueError(
                f"scripted answer {selected} is not a valid option "
                f"for question {question.id}"
            )
        return selected
