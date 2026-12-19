import unittest
from pathlib import Path
import subprocess
import sys

from quiz_trainer.sample_data import creational_questions


class CreationalQuizTests(unittest.TestCase):
    def test_creational_question_set_covers_the_required_patterns(self) -> None:
        questions = creational_questions()

        self.assertEqual(tuple(question.id for question in questions), (101, 102, 103, 104, 105, 106))
        combined_text = " ".join(question.text for question in questions)
        self.assertIn("Builder", combined_text)
        self.assertIn("Prototype", combined_text)
        self.assertIn("Factory Method", combined_text)
        self.assertTrue(all(len(question.options) >= 3 for question in questions))

    def test_demo_cli_runs_the_creational_patterns_quiz(self) -> None:
        project_root = Path(__file__).resolve().parents[1]

        completed = subprocess.run(
            [sys.executable, "main.py", "demo"],
            cwd=project_root,
            text=True,
            capture_output=True,
            check=False,
        )

        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertIn("Creational Design Patterns", completed.stdout)
        self.assertIn("Builder", completed.stdout)
        self.assertIn("Factory Method", completed.stdout)


if __name__ == "__main__":
    unittest.main()
