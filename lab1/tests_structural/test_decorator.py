"""Behavioral tests for the QuestionBank Decorator implementation."""

import unittest

from quiz_trainer.models import Difficulty, Question
from quiz_trainer.question_banks import (
    InMemoryQuestionBank,
    LimitedQuestionBank,
    QuestionBank,
    ShuffledQuestionBank,
)


def question(identifier: int) -> Question:
    return Question(
        id=identifier,
        text=f"Question {identifier}",
        options=("correct", "wrong"),
        correct_index=0,
        difficulty=Difficulty.EASY,
    )


def question_ids(bank: QuestionBank) -> tuple[int, ...]:
    """Use a bank only through the shared component abstraction."""
    return tuple(item.id for item in bank.get_questions())


class QuestionBankDecoratorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.bank = InMemoryQuestionBank(question(item) for item in range(1, 5))

    def test_limit_after_shuffle_returns_seeded_subset_through_bank_interface(self) -> None:
        decorated: QuestionBank = LimitedQuestionBank(
            ShuffledQuestionBank(self.bank, seed=7),
            limit=2,
        )

        self.assertEqual(question_ids(decorated), (4, 2))

    def test_shuffle_after_limit_keeps_both_decorators_stackable(self) -> None:
        decorated: QuestionBank = ShuffledQuestionBank(
            LimitedQuestionBank(self.bank, limit=2),
            seed=7,
        )

        self.assertEqual(question_ids(decorated), (1, 2))

    def test_limit_larger_than_source_returns_every_question_once(self) -> None:
        decorated: QuestionBank = LimitedQuestionBank(self.bank, limit=10)

        self.assertEqual(question_ids(decorated), (1, 2, 3, 4))

    def test_limit_rejects_non_positive_values(self) -> None:
        with self.assertRaisesRegex(ValueError, "limit must be at least 1"):
            LimitedQuestionBank(self.bank, limit=0)


if __name__ == "__main__":
    unittest.main()
