"""The question set used by the demonstration runs.

This module holds data only. It returns plain Question objects, leaving the
choice of question bank to the composition root.
"""

from __future__ import annotations

from .models import Difficulty, Question


def solid_questions() -> tuple[Question, ...]:
    """Return a question set about the SOLID principles."""
    return (
        Question(
            id=1,
            text="Which SOLID principle states that a class should have only "
            "one reason to change?",
            options=(
                "Open/Closed Principle",
                "Single Responsibility Principle",
                "Dependency Inversion Principle",
                "Interface Segregation Principle",
            ),
            correct_index=1,
            difficulty=Difficulty.EASY,
        ),
        Question(
            id=2,
            text="A module should be open for extension but closed for "
            "modification. Which principle is this?",
            options=(
                "Liskov Substitution Principle",
                "Interface Segregation Principle",
                "Open/Closed Principle",
                "Single Responsibility Principle",
            ),
            correct_index=2,
            difficulty=Difficulty.EASY,
        ),
        Question(
            id=3,
            text="High-level modules should not depend on low-level modules. "
            "Both should depend on what?",
            options=(
                "Abstractions",
                "Concrete classes",
                "The main function",
                "Global configuration",
            ),
            correct_index=0,
            difficulty=Difficulty.EASY,
        ),
        Question(
            id=4,
            text="Clients should not be forced to depend on methods they do "
            "not use. Which principle is that?",
            options=(
                "Dependency Inversion Principle",
                "Interface Segregation Principle",
                "Open/Closed Principle",
                "Liskov Substitution Principle",
            ),
            correct_index=1,
            difficulty=Difficulty.MEDIUM,
        ),
        Question(
            id=5,
            text="Which principle is violated when a subclass strengthens a "
            "precondition of an inherited method?",
            options=(
                "Single Responsibility Principle",
                "Interface Segregation Principle",
                "Liskov Substitution Principle",
                "Open/Closed Principle",
            ),
            correct_index=2,
            difficulty=Difficulty.HARD,
        ),
        Question(
            id=6,
            text="In this project, injecting a ScoringStrategy into QuizSession "
            "through its constructor mainly demonstrates:",
            options=(
                "Dependency Inversion Principle",
                "Liskov Substitution Principle",
                "Interface Segregation Principle",
            ),
            correct_index=0,
            difficulty=Difficulty.MEDIUM,
        ),
        Question(
            id=7,
            text="Adding a new ResultPresenter without editing QuizSession is "
            "an example of:",
            options=(
                "Single Responsibility Principle",
                "Open/Closed Principle",
                "Liskov Substitution Principle",
                "Interface Segregation Principle",
            ),
            correct_index=1,
            difficulty=Difficulty.MEDIUM,
        ),
        Question(
            id=8,
            text="Splitting one wide interface into QuizView and "
            "ResultPresenter is motivated by:",
            options=(
                "Open/Closed Principle",
                "Dependency Inversion Principle",
                "Interface Segregation Principle",
                "Single Responsibility Principle",
            ),
            correct_index=2,
            difficulty=Difficulty.HARD,
        ),
    )
