"""Composition root of the Quiz Trainer.

This is the only module that imports concrete implementations. Every other
module depends on abstractions alone; the object graph is assembled here and
injected into QuizSession.

Usage:
    python main.py       answer five questions yourself
    python main.py demo  run three pre-wired demonstration scenarios
"""

from __future__ import annotations

import random
import sys

from quiz_trainer.answer_sources import ConsoleAnswerSource, ScriptedAnswerSource
from quiz_trainer.presentation import (
    ConsolePresenter,
    ConsoleView,
    SummaryOnlyPresenter,
)
from quiz_trainer.question_banks import InMemoryQuestionBank, ShuffledQuestionBank
from quiz_trainer.sample_data import solid_questions
from quiz_trainer.scoring import (
    NegativeMarkingScoring,
    SimpleScoring,
    WeightedByDifficultyScoring,
)
from quiz_trainer.session import QuizSession

# The same answers are replayed in scenarios 1 and 2 so that the only
# difference between those runs is the injected scoring strategy.
DEMO_ANSWERS = (1, 2, 1, 1, 0, 0, 1, 2)
DEMO_SEED = 7


def banner(title: str) -> None:
    print("\n" + "#" * 58)
    print(f"# {title}")
    print("#" * 58)


def scenario_simple_scoring() -> None:
    """Fixed question order, one point per correct answer, full report."""
    banner("Scenario 1 - SimpleScoring + ConsolePresenter")
    session = QuizSession(
        bank=InMemoryQuestionBank(solid_questions()),
        scoring=SimpleScoring(),
        answer_source=ScriptedAnswerSource(DEMO_ANSWERS),
        view=ConsoleView(),
        presenter=ConsolePresenter(),
    )
    session.run()


def scenario_negative_marking() -> None:
    """Identical questions and answers; only the scoring strategy changed."""
    banner("Scenario 2 - NegativeMarkingScoring + ConsolePresenter")
    session = QuizSession(
        bank=InMemoryQuestionBank(solid_questions()),
        scoring=NegativeMarkingScoring(penalty=0.5),
        answer_source=ScriptedAnswerSource(DEMO_ANSWERS),
        view=ConsoleView(),
        presenter=ConsolePresenter(),
    )
    session.run()


def scenario_weighted_subset() -> None:
    """A random four-question subset, difficulty weights, one-line summary."""
    banner("Scenario 3 - ShuffledQuestionBank + WeightedByDifficultyScoring")
    bank = ShuffledQuestionBank(
        source=InMemoryQuestionBank(solid_questions()),
        size=4,
        rng=random.Random(DEMO_SEED),
    )
    session = QuizSession(
        bank=bank,
        scoring=WeightedByDifficultyScoring(),
        answer_source=ScriptedAnswerSource((1, 2, 0, 0)),
        view=ConsoleView(),
        presenter=SummaryOnlyPresenter(),
    )
    session.run()


def interactive_session() -> None:
    """The same session wired to read answers from the keyboard."""
    banner("Interactive quiz - answer by typing an option letter")
    session = QuizSession(
        bank=ShuffledQuestionBank(
            source=InMemoryQuestionBank(solid_questions()),
            size=5,
        ),
        scoring=WeightedByDifficultyScoring(),
        answer_source=ConsoleAnswerSource(),
        view=ConsoleView(),
        presenter=ConsolePresenter(),
    )
    session.run()


def main(argv: list[str]) -> None:
    if "demo" in argv:
        scenario_simple_scoring()
        scenario_negative_marking()
        scenario_weighted_subset()
        return
    interactive_session()


if __name__ == "__main__":
    main(sys.argv[1:])
