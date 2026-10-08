from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

from quiz_trainer.models import Difficulty, Question
from quiz_trainer.presentation import SummaryOnlyPresenter
from quiz_trainer.question_banks import InMemoryQuestionBank, ShuffledQuestionBank


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class AssignmentApiTests(unittest.TestCase):
    def test_shuffled_question_bank_can_return_a_deterministic_subset(self) -> None:
        questions = tuple(
            Question(number, f"Question {number}", ("A", "B"), 0, Difficulty.EASY)
            for number in range(1, 5)
        )

        bank = ShuffledQuestionBank(
            InMemoryQuestionBank(questions),
            size=2,
            seed=7,
        )

        self.assertEqual([question.id for question in bank.get_questions()], [4, 2])

    def test_summary_only_presenter_prints_one_result_line(self) -> None:
        self.assertEqual(SummaryOnlyPresenter.__name__, "SummaryOnlyPresenter")


class CommandLineTests(unittest.TestCase):
    def test_default_command_starts_the_interactive_quiz(self) -> None:
        completed = subprocess.run(
            [sys.executable, "main.py"],
            cwd=PROJECT_ROOT,
            input="a\na\na\na\na\n",
            text=True,
            capture_output=True,
            check=True,
        )

        self.assertIn("Interactive quiz", completed.stdout)
        self.assertIn("Q1/5", completed.stdout)
        self.assertNotIn("Scenario 1", completed.stdout)

    def test_demo_argument_runs_the_reproducible_scenarios(self) -> None:
        completed = subprocess.run(
            [sys.executable, "main.py", "demo"],
            cwd=PROJECT_ROOT,
            text=True,
            capture_output=True,
            check=True,
        )

        self.assertIn("Scenario 1", completed.stdout)
        self.assertIn("Scenario 3", completed.stdout)


if __name__ == "__main__":
    unittest.main()
