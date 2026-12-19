"""Composition root for the Quiz Trainer creational-patterns laboratory.

Usage:
    python main.py       answer five questions yourself
    python main.py demo  run three reproducible demonstration scenarios
"""

from __future__ import annotations

import sys

from quiz_trainer.answer_sources import (
    AnswerSource,
    ConsoleAnswerSource,
    ScriptedAnswerSource,
)
from quiz_trainer.access import RoleAccessPolicy
from quiz_trainer.builders import QuizSessionBuilder
from quiz_trainer.facade import LimitQuestions, QuizApplicationFacade, ShuffleQuestions
from quiz_trainer.factories import (
    FixedQuestionBankCreator,
    QuestionBankCreator,
    ShuffledQuestionBankCreator,
)
from quiz_trainer.presentation import (
    ConsolePresenter,
    ConsoleView,
    ResultPresenter,
    SummaryOnlyPresenter,
)
from quiz_trainer.observers import EventLogObserver, QuizStatisticsObserver
from quiz_trainer.sample_data import creational_questions
from quiz_trainer.scoring import (
    NegativeMarkingScoring,
    ScoringStrategy,
    SimpleScoring,
    WeightedByDifficultyScoring,
)
from quiz_trainer.session import QuizSession

DEMO_ANSWERS = (0, 1, 0, 1, 2, 3)
DEMO_SEED = 7


def banner(title: str) -> None:
    print("\n" + "#" * 58)
    print(f"# {title}")
    print("#" * 58)


def build_session(
    creator: QuestionBankCreator,
    scoring: ScoringStrategy,
    answer_source: AnswerSource,
    presenter: ResultPresenter,
) -> QuizSession:
    """Assemble one quiz using Factory Method and Builder."""
    bank = creator.create_bank(creational_questions())
    return (
        QuizSessionBuilder()
        .with_bank(bank)
        .with_scoring(scoring)
        .with_answer_source(answer_source)
        .with_view(ConsoleView())
        .with_presenter(presenter)
        .build()
    )


def scenario_simple_scoring() -> None:
    """Fixed order, one point per correct answer, full report."""
    banner("Creational Design Patterns - Builder + Factory Method + Prototype")
    session = build_session(
        creator=FixedQuestionBankCreator(),
        scoring=SimpleScoring(),
        answer_source=ScriptedAnswerSource(DEMO_ANSWERS),
        presenter=ConsolePresenter(),
    )
    session.run()


def scenario_negative_marking() -> None:
    """Identical questions and answers; only the scoring strategy changes."""
    banner("Scenario 2 - NegativeMarkingScoring + fixed Factory Method")
    session = build_session(
        creator=FixedQuestionBankCreator(),
        scoring=NegativeMarkingScoring(penalty=0.5),
        answer_source=ScriptedAnswerSource(DEMO_ANSWERS),
        presenter=ConsolePresenter(),
    )
    session.run()


def scenario_weighted_subset() -> None:
    """Seeded four-question subset, difficulty weights, short summary."""
    banner("Scenario 3 - shuffled Factory Method + Builder")
    session = build_session(
        creator=ShuffledQuestionBankCreator(size=4, seed=DEMO_SEED),
        scoring=WeightedByDifficultyScoring(),
        answer_source=ScriptedAnswerSource((2, 0, 0, 1)),
        presenter=SummaryOnlyPresenter(),
    )
    session.run()


def scenario_structural_patterns() -> None:
    """Run Decorator, Proxy and Facade in one reproducible execution path."""
    banner("Structural Design Patterns - integrated demonstration")
    print("Execution path: Facade -> Proxy -> Decorator -> QuizSession")
    facade = QuizApplicationFacade(
        questions=creational_questions(),
        creator=FixedQuestionBankCreator(),
        transformations=(ShuffleQuestions(seed=DEMO_SEED), LimitQuestions(limit=4)),
        scoring=WeightedByDifficultyScoring(),
        answer_source=ScriptedAnswerSource((2, 0, 0, 1)),
        view=ConsoleView(),
        presenter=ConsolePresenter(),
        access_policy=RoleAccessPolicy({"student", "instructor"}),
    )
    facade.run_quiz(role="student")


def scenario_behavioral_patterns() -> None:
    """Run State, Strategy and Observer in one deterministic path."""
    banner("Behavioral Design Patterns - integrated demonstration")
    print("Execution path: QuizSession -> State -> Strategy -> Observer")
    event_log = EventLogObserver()
    statistics = QuizStatisticsObserver()
    session = QuizSession(
        bank=FixedQuestionBankCreator().create_bank(creational_questions()[:4]),
        scoring=WeightedByDifficultyScoring(),
        answer_source=ScriptedAnswerSource((0, 1, 0, 1)),
        view=ConsoleView(),
        presenter=ConsolePresenter(),
        observers=(event_log, statistics),
    )
    session.run()
    print("\nObserver event log:")
    for message in event_log.messages:
        print(f"  - {message}")
    print(
        "Observer statistics: "
        f"{statistics.correct_answers}/{statistics.answers_seen} correct; "
        f"{statistics.completions_seen} completion"
    )


def interactive_session() -> None:
    """Run the same quiz with keyboard input and a random subset."""
    banner("Creational Design Patterns - interactive quiz")
    session = build_session(
        creator=ShuffledQuestionBankCreator(size=5),
        scoring=WeightedByDifficultyScoring(),
        answer_source=ConsoleAnswerSource(),
        presenter=ConsolePresenter(),
    )
    session.run()


def main(argv: list[str]) -> None:
    if "behavioral-demo" in argv:
        scenario_behavioral_patterns()
        return
    if "structural-demo" in argv:
        scenario_structural_patterns()
        return
    if "demo" in argv:
        scenario_simple_scoring()
        scenario_negative_marking()
        scenario_weighted_subset()
        return
    interactive_session()


if __name__ == "__main__":
    main(sys.argv[1:])
