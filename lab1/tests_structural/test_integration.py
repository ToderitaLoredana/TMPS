"""End-to-end proof that the three structural patterns cooperate."""

import io
from pathlib import Path
import subprocess
import sys
import unittest
from contextlib import redirect_stdout

from quiz_trainer.access import RoleAccessPolicy
from quiz_trainer.answer_sources import ScriptedAnswerSource
from quiz_trainer.facade import LimitQuestions, QuizApplicationFacade, ShuffleQuestions
from quiz_trainer.factories import FixedQuestionBankCreator
from quiz_trainer.presentation import ConsolePresenter, ConsoleView
from quiz_trainer.sample_data import creational_questions
from quiz_trainer.scoring import WeightedByDifficultyScoring


class StructuralPatternsIntegrationTests(unittest.TestCase):
    def test_facade_proxy_and_decorators_share_one_execution_path(self) -> None:
        facade = QuizApplicationFacade(
            questions=creational_questions(),
            creator=FixedQuestionBankCreator(),
            transformations=(ShuffleQuestions(seed=7), LimitQuestions(limit=3)),
            scoring=WeightedByDifficultyScoring(),
            answer_source=ScriptedAnswerSource((0, 0, 0)),
            view=ConsoleView(),
            presenter=ConsolePresenter(),
            access_policy=RoleAccessPolicy({"student"}),
        )
        output = io.StringIO()

        with redirect_stdout(output):
            result = facade.run_quiz(role="student")

        self.assertEqual(result.question_count, 3)
        self.assertIn("Q1/3", output.getvalue())
        self.assertIn("RESULT", output.getvalue())

    def test_structural_demo_command_runs_the_integrated_path(self) -> None:
        project_root = Path(__file__).resolve().parents[1]

        completed = subprocess.run(
            [sys.executable, "main.py", "structural-demo"],
            cwd=project_root,
            text=True,
            capture_output=True,
            check=False,
        )

        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertIn("Structural Design Patterns", completed.stdout)
        self.assertIn("Facade -> Proxy -> Decorator", completed.stdout)
        self.assertIn("RESULT", completed.stdout)
        self.assertIn("Correct answers: 4/4", completed.stdout)


if __name__ == "__main__":
    unittest.main()
