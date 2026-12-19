import unittest

from quiz_trainer.factories import (
    FixedQuestionBankCreator,
    ShuffledQuestionBankCreator,
)
from quiz_trainer.models import Difficulty, Question


def question(question_id: int) -> Question:
    return Question(
        id=question_id,
        text=f"Question {question_id}",
        options=("a", "b"),
        correct_index=0,
        difficulty=Difficulty.EASY,
    )


class QuestionBankFactoryMethodTests(unittest.TestCase):
    def test_fixed_creator_builds_a_bank_that_preserves_question_order(self) -> None:
        questions = (question(1), question(2), question(3))

        bank = FixedQuestionBankCreator().create_bank(questions)

        self.assertEqual(
            tuple(item.id for item in bank.get_questions()),
            (1, 2, 3),
        )

    def test_shuffled_creator_builds_a_seeded_limited_bank(self) -> None:
        questions = (question(1), question(2), question(3), question(4))

        bank = ShuffledQuestionBankCreator(size=2, seed=7).create_bank(questions)

        self.assertEqual(
            tuple(item.id for item in bank.get_questions()),
            (4, 2),
        )


if __name__ == "__main__":
    unittest.main()
