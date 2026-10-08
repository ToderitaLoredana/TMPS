from __future__ import annotations

import unittest

from quiz_trainer.models import Answer, Difficulty, Question, QuizResult
from quiz_trainer.scoring import (
    NegativeMarkingScoring,
    SimpleScoring,
    WeightedByDifficultyScoring,
)


def question(
    *,
    correct_index: int = 1,
    difficulty: Difficulty = Difficulty.EASY,
) -> Question:
    return Question(1, "Choose B", ("A", "B", "C"), correct_index, difficulty)


class QuestionTests(unittest.TestCase):
    def test_question_rejects_fewer_than_two_options(self) -> None:
        with self.assertRaisesRegex(ValueError, "at least two options"):
            Question(1, "Invalid", ("Only",), 0, Difficulty.EASY)

    def test_question_rejects_an_invalid_correct_index(self) -> None:
        with self.assertRaisesRegex(ValueError, "out-of-range"):
            Question(1, "Invalid", ("A", "B"), 2, Difficulty.EASY)


class ScoringTests(unittest.TestCase):
    def test_simple_scoring_awards_one_only_for_a_correct_answer(self) -> None:
        scoring = SimpleScoring()
        item = question()

        self.assertEqual(scoring.score(item, 1), 1.0)
        self.assertEqual(scoring.score(item, 0), 0.0)
        self.assertEqual(scoring.max_points(item), 1.0)

    def test_negative_marking_subtracts_the_configured_penalty(self) -> None:
        scoring = NegativeMarkingScoring(penalty=0.5)
        item = question()

        self.assertEqual(scoring.score(item, 1), 1.0)
        self.assertEqual(scoring.score(item, 0), -0.5)
        self.assertEqual(scoring.max_points(item), 1.0)

    def test_negative_marking_rejects_a_negative_penalty(self) -> None:
        with self.assertRaisesRegex(ValueError, "must not be negative"):
            NegativeMarkingScoring(penalty=-0.1)

    def test_weighted_scoring_uses_difficulty_points(self) -> None:
        scoring = WeightedByDifficultyScoring()

        for difficulty, expected in (
            (Difficulty.EASY, 1.0),
            (Difficulty.MEDIUM, 2.0),
            (Difficulty.HARD, 3.0),
        ):
            with self.subTest(difficulty=difficulty):
                item = question(difficulty=difficulty)
                self.assertEqual(scoring.score(item, 1), expected)
                self.assertEqual(scoring.score(item, 0), 0.0)
                self.assertEqual(scoring.max_points(item), expected)


class QuizResultTests(unittest.TestCase):
    def test_result_calculates_totals_percentage_and_pass_status(self) -> None:
        easy = question(difficulty=Difficulty.EASY)
        hard = Question(2, "Choose A", ("A", "B"), 0, Difficulty.HARD)
        result = QuizResult(
            (
                Answer(easy, selected_index=1, points_awarded=1.0, max_points=1.0),
                Answer(hard, selected_index=1, points_awarded=0.0, max_points=3.0),
            )
        )

        self.assertEqual(result.total_points, 1.0)
        self.assertEqual(result.max_points, 4.0)
        self.assertEqual(result.percentage, 25.0)
        self.assertEqual(result.correct_count, 1)
        self.assertEqual(result.question_count, 2)
        self.assertFalse(result.passed)

    def test_empty_result_has_zero_percentage(self) -> None:
        result = QuizResult(())

        self.assertEqual(result.percentage, 0.0)
        self.assertFalse(result.passed)


if __name__ == "__main__":
    unittest.main()
