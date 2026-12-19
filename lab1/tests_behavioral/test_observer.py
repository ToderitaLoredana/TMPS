import unittest

from quiz_trainer.models import Difficulty, Question
from quiz_trainer.scoring import SimpleScoring


QUESTION = Question(
    id=303,
    text="Who receives subject notifications?",
    options=("Observers", "Factories", "Builders"),
    correct_index=0,
    difficulty=Difficulty.EASY,
)


def load_behavioral_types():
    try:
        from quiz_trainer.attempt import QuizAttempt
        from quiz_trainer.observers import EventLogObserver, QuizStatisticsObserver
    except ImportError as error:
        raise AssertionError("Observer collaborators are not implemented") from error
    return QuizAttempt, EventLogObserver, QuizStatisticsObserver


class ObserverPatternTests(unittest.TestCase):
    def test_attached_observers_receive_answer_and_completion_events_in_order(self) -> None:
        QuizAttempt, EventLogObserver, QuizStatisticsObserver = load_behavioral_types()
        event_log = EventLogObserver()
        statistics = QuizStatisticsObserver()
        attempt = QuizAttempt(SimpleScoring(), observers=(event_log, statistics))

        attempt.start(total_questions=1)
        attempt.submit(QUESTION, selected_index=0, number=1)
        attempt.complete()

        self.assertEqual(event_log.messages, ("answer 1/1: correct", "quiz completed: 1/1"))
        self.assertEqual(statistics.answers_seen, 1)
        self.assertEqual(statistics.correct_answers, 1)
        self.assertEqual(statistics.completions_seen, 1)

    def test_detached_observer_stops_receiving_events(self) -> None:
        QuizAttempt, EventLogObserver, _ = load_behavioral_types()
        event_log = EventLogObserver()
        attempt = QuizAttempt(SimpleScoring())

        attempt.attach(event_log)
        attempt.start(total_questions=1)
        attempt.detach(event_log)
        attempt.submit(QUESTION, selected_index=1, number=1)
        attempt.complete()

        self.assertEqual(event_log.messages, ())


if __name__ == "__main__":
    unittest.main()
