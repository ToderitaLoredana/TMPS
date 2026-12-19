import contextlib
import io
import unittest

from quiz_trainer.answer_sources import ScriptedAnswerSource
from quiz_trainer.builders import QuizSessionBuilder
from quiz_trainer.factories import FixedQuestionBankCreator
from quiz_trainer.models import Difficulty, Question
from quiz_trainer.presentation import ConsoleView, SummaryOnlyPresenter
from quiz_trainer.scoring import SimpleScoring


class QuizSessionBuilderTests(unittest.TestCase):
    def setUp(self) -> None:
        self.question = Question(
            id=1,
            text="Which option is correct?",
            options=("this one", "not this one"),
            correct_index=0,
            difficulty=Difficulty.EASY,
        )

    def test_fluent_builder_creates_a_runnable_quiz_session(self) -> None:
        bank = FixedQuestionBankCreator().create_bank((self.question,))
        session = (
            QuizSessionBuilder()
            .with_bank(bank)
            .with_scoring(SimpleScoring())
            .with_answer_source(ScriptedAnswerSource((0,)))
            .with_view(ConsoleView())
            .with_presenter(SummaryOnlyPresenter())
            .build()
        )

        with contextlib.redirect_stdout(io.StringIO()):
            result = session.run()

        self.assertEqual(result.correct_count, 1)
        self.assertEqual(result.total_points, 1.0)

    def test_builder_rejects_an_incomplete_session(self) -> None:
        bank = FixedQuestionBankCreator().create_bank((self.question,))

        with self.assertRaises(ValueError):
            QuizSessionBuilder().with_bank(bank).build()


if __name__ == "__main__":
    unittest.main()
