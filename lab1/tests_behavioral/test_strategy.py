import unittest

from quiz_trainer.models import Difficulty, Question
from quiz_trainer.scoring import NegativeMarkingScoring, SimpleScoring


QUESTION = Question(
    id=301,
    text="Which pattern encapsulates interchangeable algorithms?",
    options=("Strategy", "Observer", "State"),
    correct_index=0,
    difficulty=Difficulty.MEDIUM,
)


class StrategyPatternTests(unittest.TestCase):
    def test_simple_strategy_awards_one_point_only_for_a_correct_answer(self) -> None:
        strategy = SimpleScoring()

        self.assertEqual(strategy.score(QUESTION, 0), 1.0)
        self.assertEqual(strategy.score(QUESTION, 1), 0.0)
        self.assertEqual(strategy.max_points(QUESTION), 1.0)

    def test_negative_marking_strategy_can_replace_simple_scoring(self) -> None:
        strategy = NegativeMarkingScoring(penalty=0.25)

        self.assertEqual(strategy.score(QUESTION, 0), 1.0)
        self.assertEqual(strategy.score(QUESTION, 2), -0.25)
        self.assertEqual(strategy.max_points(QUESTION), 1.0)


if __name__ == "__main__":
    unittest.main()
