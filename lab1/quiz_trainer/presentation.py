"""Output channels.

Two narrow roles instead of one wide interface: QuizView reports progress
while the quiz is running, ResultPresenter renders the finished result. A
client that only needs a final summary depends on the second one alone.
"""
# controls how information is presented to the user
from __future__ import annotations

from abc import ABC, abstractmethod

from .models import Answer, Question, QuizResult, option_letter


class QuizView(ABC):
    """Abstraction for live progress output during a session."""

    @abstractmethod
    def show_question(self, question: Question, number: int, total: int) -> None:
        """Display `question` as item `number` out of `total`."""

    @abstractmethod
    def show_feedback(self, answer: Answer) -> None:
        """Display the outcome of a single answer."""


class ResultPresenter(ABC):
    """Abstraction for rendering a finished quiz result."""

    @abstractmethod
    def present(self, result: QuizResult) -> None:
        """Render `result`."""


class ConsoleView(QuizView):
    """Prints each question and its immediate feedback to the console."""

    def show_question(self, question: Question, number: int, total: int) -> None:
        print(f"\nQ{number}/{total} [{question.difficulty.value}] {question.text}")
        for index, option in enumerate(question.options):
            print(f"    {option_letter(index)}) {option}")

    def show_feedback(self, answer: Answer) -> None:
        points = f"{answer.points_awarded:+.1f}"
        if answer.is_correct:
            print(f"  -> correct ({points})")
        else:
            correct = option_letter(answer.question.correct_index)
            print(
                f"  -> wrong ({points}); correct answer was "
                f"{correct}) {answer.question.correct_option}"
            )


class ConsolePresenter(ResultPresenter):
    """Renders a per-question table followed by the totals."""

    def present(self, result: QuizResult) -> None:
        print("\n" + "=" * 58)
        print("RESULT")
        print("-" * 58)
        print(f"{'#':<3} {'Difficulty':<11} {'Outcome':<9} {'Points':>8}")
        print("-" * 58)
        for number, answer in enumerate(result.answers, start=1):
            outcome = "correct" if answer.is_correct else "wrong"
            points = f"{answer.points_awarded:+.1f}/{answer.max_points:.1f}"
            print(
                f"{number:<3} {answer.question.difficulty.value:<11} "
                f"{outcome:<9} {points:>8}"
            )
        print("-" * 58)
        print(
            f"Correct answers: {result.correct_count}/{result.question_count}    "
            f"Points: {result.total_points:.1f}/{result.max_points:.1f}    "
            f"Score: {result.percentage:.1f}%"
        )
        print("Verdict: " + ("PASS" if result.passed else "FAIL"))
        print("=" * 58)


class SummaryOnlyPresenter(ResultPresenter):
    """Renders the whole result as a single line."""

    def present(self, result: QuizResult) -> None:
        verdict = "PASS" if result.passed else "FAIL"
        print(
            f"\n[{verdict}] {result.correct_count}/{result.question_count} correct, "
            f"{result.total_points:.1f}/{result.max_points:.1f} points "
            f"({result.percentage:.1f}%)"
        )


# Backward-compatible name used by the first version of the laboratory.
CompactPresenter = SummaryOnlyPresenter
