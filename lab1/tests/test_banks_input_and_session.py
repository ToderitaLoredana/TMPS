from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from quiz_trainer.answer_sources import ConsoleAnswerSource, ScriptedAnswerSource
from quiz_trainer.models import Answer, Difficulty, Question, QuizResult
from quiz_trainer.presentation import QuizView, ResultPresenter, SummaryOnlyPresenter
from quiz_trainer.question_banks import InMemoryQuestionBank, ShuffledQuestionBank
from quiz_trainer.scoring import NegativeMarkingScoring
from quiz_trainer.session import QuizSession


def questions() -> tuple[Question, ...]:
    return (
        Question(1, "Choose B", ("A", "B"), 1, Difficulty.EASY),
        Question(2, "Choose A", ("A", "B"), 0, Difficulty.HARD),
        Question(3, "Choose B", ("A", "B"), 1, Difficulty.MEDIUM),
    )


class QuestionBankTests(unittest.TestCase):
    def test_in_memory_bank_preserves_declaration_order(self) -> None:
        bank = InMemoryQuestionBank(questions())

        self.assertEqual([item.id for item in bank.get_questions()], [1, 2, 3])

    def test_in_memory_bank_rejects_an_empty_collection(self) -> None:
        with self.assertRaisesRegex(ValueError, "cannot be empty"):
            InMemoryQuestionBank(())

    def test_shuffled_bank_returns_every_question_when_size_is_omitted(self) -> None:
        bank = ShuffledQuestionBank(InMemoryQuestionBank(questions()), seed=3)

        result = bank.get_questions()

        self.assertEqual(len(result), 3)
        self.assertEqual({item.id for item in result}, {1, 2, 3})

    def test_shuffled_bank_rejects_invalid_configuration(self) -> None:
        source = InMemoryQuestionBank(questions())

        with self.assertRaisesRegex(ValueError, "at least 1"):
            ShuffledQuestionBank(source, size=0)
        with self.assertRaisesRegex(ValueError, "either rng or seed"):
            import random

            ShuffledQuestionBank(source, rng=random.Random(1), seed=1)


class AnswerSourceTests(unittest.TestCase):
    def test_console_source_reprompts_until_the_answer_is_valid(self) -> None:
        output = io.StringIO()
        source = ConsoleAnswerSource()

        with patch("builtins.input", side_effect=["not-a-letter", "B"]):
            with redirect_stdout(output):
                selected = source.read_answer(questions()[0])

        self.assertEqual(selected, 1)
        self.assertIn("between 'a' and 'b'", output.getvalue())

    def test_scripted_source_rejects_an_out_of_range_answer(self) -> None:
        with self.assertRaisesRegex(ValueError, "not a valid option"):
            ScriptedAnswerSource((2,)).read_answer(questions()[0])

    def test_scripted_source_reports_when_answers_run_out(self) -> None:
        source = ScriptedAnswerSource(())

        with self.assertRaisesRegex(IndexError, "ran out"):
            source.read_answer(questions()[0])


class SilentView(QuizView):
    def show_question(self, question: Question, number: int, total: int) -> None:
        pass

    def show_feedback(self, answer: Answer) -> None:
        pass


class CapturingPresenter(ResultPresenter):
    def __init__(self) -> None:
        self.result: QuizResult | None = None

    def present(self, result: QuizResult) -> None:
        self.result = result


class QuizSessionTests(unittest.TestCase):
    def test_session_orchestrates_answers_scoring_and_presentation(self) -> None:
        presenter = CapturingPresenter()
        session = QuizSession(
            bank=InMemoryQuestionBank(questions()[:2]),
            scoring=NegativeMarkingScoring(penalty=0.5),
            answer_source=ScriptedAnswerSource((1, 1)),
            view=SilentView(),
            presenter=presenter,
        )

        result = session.run()

        self.assertIs(presenter.result, result)
        self.assertEqual(result.correct_count, 1)
        self.assertEqual(result.total_points, 0.5)
        self.assertEqual(result.max_points, 2.0)

    def test_summary_presenter_prints_only_one_nonempty_line(self) -> None:
        item = questions()[0]
        result = QuizResult((Answer(item, 1, 1.0, 1.0),))
        output = io.StringIO()

        with redirect_stdout(output):
            SummaryOnlyPresenter().present(result)

        lines = [line for line in output.getvalue().splitlines() if line]
        self.assertEqual(lines, ["[PASS] 1/1 correct, 1.0/1.0 points (100.0%)"])


if __name__ == "__main__":
    unittest.main()
