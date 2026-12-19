import unittest

from quiz_trainer.models import Difficulty, Question
from quiz_trainer.scoring import SimpleScoring


QUESTION = Question(
    id=302,
    text="When may an answer be submitted?",
    options=("While running", "Before start", "After completion"),
    correct_index=0,
    difficulty=Difficulty.EASY,
)


def load_attempt_types():
    try:
        from quiz_trainer.attempt import QuizAttempt, QuizPhase
    except ImportError as error:
        raise AssertionError("QuizAttempt State context is not implemented") from error
    return QuizAttempt, QuizPhase


class StatePatternTests(unittest.TestCase):
    def test_state_transitions_ready_running_completed(self) -> None:
        QuizAttempt, QuizPhase = load_attempt_types()
        attempt = QuizAttempt(SimpleScoring())

        self.assertEqual(attempt.phase, QuizPhase.READY)
        attempt.start(total_questions=1)
        self.assertEqual(attempt.phase, QuizPhase.RUNNING)
        attempt.submit(QUESTION, selected_index=0, number=1)
        result = attempt.complete()

        self.assertEqual(attempt.phase, QuizPhase.COMPLETED)
        self.assertEqual(result.correct_count, 1)

    def test_ready_and_completed_states_reject_answer_submission(self) -> None:
        QuizAttempt, _ = load_attempt_types()
        attempt = QuizAttempt(SimpleScoring())

        with self.assertRaisesRegex(RuntimeError, "not running"):
            attempt.submit(QUESTION, selected_index=0, number=1)

        attempt.start(total_questions=0)
        attempt.complete()
        with self.assertRaisesRegex(RuntimeError, "already completed"):
            attempt.submit(QUESTION, selected_index=0, number=1)


if __name__ == "__main__":
    unittest.main()
