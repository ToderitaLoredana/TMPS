"""Behavioral tests for the QuizApplicationFacade."""

import unittest

from quiz_trainer.access import RoleAccessPolicy
from quiz_trainer.answer_sources import ScriptedAnswerSource
from quiz_trainer.facade import (
    LimitQuestions,
    QuizApplicationFacade,
    ShuffleQuestions,
)
from quiz_trainer.factories import FixedQuestionBankCreator
from quiz_trainer.models import Answer, Difficulty, Question, QuizResult
from quiz_trainer.presentation import QuizView, ResultPresenter
from quiz_trainer.scoring import SimpleScoring


class SilentView(QuizView):
    def show_question(self, question: Question, number: int, total: int) -> None:
        pass

    def show_feedback(self, answer: Answer) -> None:
        pass


class RecordingPresenter(ResultPresenter):
    def __init__(self) -> None:
        self.results: list[QuizResult] = []

    def present(self, result: QuizResult) -> None:
        self.results.append(result)


def questions() -> tuple[Question, ...]:
    return tuple(
        Question(
            id=identifier,
            text=f"Question {identifier}",
            options=("correct", "wrong"),
            correct_index=0,
            difficulty=Difficulty.EASY,
        )
        for identifier in range(1, 5)
    )


class QuizApplicationFacadeTests(unittest.TestCase):
    def build_facade(self, presenter: ResultPresenter) -> QuizApplicationFacade:
        return QuizApplicationFacade(
            questions=questions(),
            creator=FixedQuestionBankCreator(),
            transformations=(ShuffleQuestions(seed=7), LimitQuestions(limit=2)),
            scoring=SimpleScoring(),
            answer_source=ScriptedAnswerSource((0, 0)),
            view=SilentView(),
            presenter=presenter,
            access_policy=RoleAccessPolicy({"student"}),
        )

    def test_run_quiz_coordinates_decorators_and_returns_presented_result(self) -> None:
        presenter = RecordingPresenter()
        facade = self.build_facade(presenter)

        result = facade.run_quiz(role="student")

        self.assertEqual(tuple(answer.question.id for answer in result.answers), (4, 2))
        self.assertEqual(result.total_points, 2.0)
        self.assertEqual(presenter.results, [result])

    def test_run_quiz_denies_access_before_any_result_is_presented(self) -> None:
        presenter = RecordingPresenter()
        facade = self.build_facade(presenter)

        with self.assertRaises(PermissionError):
            facade.run_quiz(role="guest")

        self.assertEqual(presenter.results, [])


if __name__ == "__main__":
    unittest.main()

