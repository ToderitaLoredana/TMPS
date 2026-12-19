import io
from pathlib import Path
import subprocess
import sys
import unittest
from contextlib import redirect_stdout

from quiz_trainer.answer_sources import ScriptedAnswerSource
from quiz_trainer.presentation import ConsolePresenter, ConsoleView
from quiz_trainer.question_banks import InMemoryQuestionBank
from quiz_trainer.sample_data import creational_questions
from quiz_trainer.scoring import WeightedByDifficultyScoring
from quiz_trainer.session import QuizSession


class BehavioralPatternsIntegrationTests(unittest.TestCase):
    def test_session_connects_state_strategy_and_observer_in_one_run(self) -> None:
        try:
            from quiz_trainer.observers import EventLogObserver, QuizStatisticsObserver
        except ImportError as error:
            self.fail(f"Observer pattern is not implemented: {error}")
        event_log = EventLogObserver()
        statistics = QuizStatisticsObserver()
        session = QuizSession(
            bank=InMemoryQuestionBank(creational_questions()[:2]),
            scoring=WeightedByDifficultyScoring(),
            answer_source=ScriptedAnswerSource((0, 1)),
            view=ConsoleView(),
            presenter=ConsolePresenter(),
            observers=(event_log, statistics),
        )

        with redirect_stdout(io.StringIO()):
            result = session.run()

        self.assertEqual(result.question_count, 2)
        self.assertEqual(event_log.messages[-1], "quiz completed: 2/2")
        self.assertEqual(statistics.answers_seen, 2)

    def test_behavioral_demo_command_reports_all_three_patterns(self) -> None:
        project_root = Path(__file__).resolve().parents[1]

        completed = subprocess.run(
            [sys.executable, "main.py", "behavioral-demo"],
            cwd=project_root,
            text=True,
            capture_output=True,
            check=False,
        )

        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertIn("Behavioral Design Patterns", completed.stdout)
        self.assertIn("State -> Strategy -> Observer", completed.stdout)
        self.assertIn("Observer event log", completed.stdout)
        self.assertIn("RESULT", completed.stdout)


if __name__ == "__main__":
    unittest.main()
