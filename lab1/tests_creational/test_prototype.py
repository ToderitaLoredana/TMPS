import unittest

from quiz_trainer.models import Difficulty, Question


class QuestionPrototypeTests(unittest.TestCase):
    def test_clone_customizes_a_question_without_changing_the_prototype(self) -> None:
        prototype = Question(
            id=1,
            text="Prototype text",
            options=("first", "second"),
            correct_index=0,
            difficulty=Difficulty.EASY,
        )

        clone = prototype.clone(
            id=2,
            text="Cloned text",
            correct_index=1,
            difficulty=Difficulty.HARD,
        )

        self.assertIsNot(clone, prototype)
        self.assertEqual(clone.id, 2)
        self.assertEqual(clone.text, "Cloned text")
        self.assertEqual(clone.options, ("first", "second"))
        self.assertEqual(clone.correct_index, 1)
        self.assertEqual(clone.difficulty, Difficulty.HARD)
        self.assertEqual(prototype.text, "Prototype text")
        self.assertEqual(prototype.correct_index, 0)


if __name__ == "__main__":
    unittest.main()
