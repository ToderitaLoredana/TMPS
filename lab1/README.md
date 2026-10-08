# TMPS — Laboratory 1: SOLID Principles

**Topic:** SOLID Principles
**Project:** Quiz Trainer — a console multiple-choice quiz engine
**Language:** Python 3.10+ (standard library only)

## Objectives

1. Study and understand the SOLID principles.
2. Implement three of them in a small object-oriented project.

Principles implemented: **S** (Single Responsibility), **O** (Open/Closed),
**D** (Dependency Inversion).

## How to run

From inside the `lab1` directory:

```bash
python3 main.py
```

This starts an interactive five-question quiz. Type the letter of an answer
and press Enter. Invalid input is rejected and requested again.

To run the three reproducible demonstration scenarios instead:

```bash
python3 main.py demo
```

The demonstrations execute the quiz with different injected collaborators,
showing that implementations can be swapped without changing the engine:

| Scenario | Question bank | Scoring strategy | Presenter |
|---|---|---|---|
| 1 | `InMemoryQuestionBank` | `SimpleScoring` | `ConsolePresenter` |
| 2 | `InMemoryQuestionBank` | `NegativeMarkingScoring` | `ConsolePresenter` |
| 3 | `ShuffledQuestionBank` | `WeightedByDifficultyScoring` | `SummaryOnlyPresenter` |

Scenarios 1 and 2 replay **identical answers**; only the scoring strategy
differs, so 6 correct answers out of 8 produce 75.0% under simple scoring and
62.5% under negative marking.

Run the automated tests with `python3 -m unittest discover -v`.

## Project structure

```
lab1/
├── main.py                      composition root — the only module naming concrete classes
├── README.md
├── quiz_trainer/
│   ├── __init__.py
│   ├── models.py                Difficulty, Question, Answer, QuizResult
│   ├── question_banks.py        QuestionBank (ABC), InMemoryQuestionBank, ShuffledQuestionBank
│   ├── scoring.py               ScoringStrategy (ABC) + three strategies
│   ├── answer_sources.py        AnswerSource (ABC), ConsoleAnswerSource, ScriptedAnswerSource
│   ├── presentation.py          QuizView, ResultPresenter (ABCs) + console implementations
│   ├── session.py               QuizSession — the high-level orchestrator
│   └── sample_data.py           the question set (questions about SOLID)
└── tests/                       automated unit and integration tests
```

### Module responsibilities

- **`models.py`** — data passed between collaborators. Depends on nothing else
  in the project, so every other module can change independently.
- **`question_banks.py`** — decides *which* questions are asked and in *what
  order*.
- **`scoring.py`** — decides how many points an answer earns and the maximum it
  is measured against.
- **`answer_sources.py`** — the only place that knows where an answer comes
  from (keyboard or script).
- **`presentation.py`** — the only place that knows how output looks.
- **`session.py`** — the order in which the steps happen, and nothing else.
- **`main.py`** — builds the object graph and injects it.

## The four abstractions

| Abstraction | Method(s) | Implementations |
|---|---|---|
| `QuestionBank` | `get_questions()` | `InMemoryQuestionBank`, `ShuffledQuestionBank` |
| `ScoringStrategy` | `score()`, `max_points()` | `SimpleScoring`, `NegativeMarkingScoring`, `WeightedByDifficultyScoring` |
| `AnswerSource` | `read_answer()` | `ConsoleAnswerSource`, `ScriptedAnswerSource` |
| `QuizView` | `show_question()`, `show_feedback()` | `ConsoleView` |
| `ResultPresenter` | `present()` | `ConsolePresenter`, `SummaryOnlyPresenter` |

## SOLID principles in this project

### S — Single Responsibility Principle

> A class should have only one reason to change.

The quiz consists of five distinct jobs, and each lives in its own class with
its own reason to change:

| Job | Class | Changes when… |
|---|---|---|
| supply the questions | `InMemoryQuestionBank` | the question set or its order changes |
| read an answer | `ConsoleAnswerSource` | the input channel changes |
| award points | `WeightedByDifficultyScoring` | the marking rules change |
| show live progress | `ConsoleView` | the per-question output changes |
| render the result | `ConsolePresenter` | the report layout changes |

The decisive detail is in `session.py`: **`QuizSession.run()` contains no
`input()` and no `print()`**. It cannot format output or read the keyboard,
because neither capability is in it — both are delegated to injected
collaborators. Its single responsibility is the *order* of the steps.

The same split appears inside `scoring.py`: `ScoringStrategy` owns both
`score()` and `max_points()`, so the percentage shown by a presenter is
computed from a maximum that only the scoring rule knows. Had `max_points`
been placed in `QuizResult` or in a presenter, marking rules would have leaked
into two modules at once.

### O — Open/Closed Principle

> A module should be open for extension but closed for modification.

`QuizSession` holds a `ScoringStrategy` and a `ResultPresenter` and branches on
neither — there is no `if`, `match` or `isinstance` on any collaborator
anywhere in `session.py`. Adding a fourth scoring scheme means adding one class
to `scoring.py` and one line to `main.py`; `session.py` is never reopened.

The clearest case is `ShuffledQuestionBank` in `question_banks.py`. It
**implements** `QuestionBank` and simultaneously **consumes** one:

```python
class ShuffledQuestionBank(QuestionBank):
    def __init__(self, source: QuestionBank, size: int | None = None,
                 rng: random.Random | None = None,
                 seed: int | None = None) -> None:
        self._source = source
        self._size = size
        self._rng = rng if rng is not None else random.Random(seed)

    def get_questions(self) -> tuple[Question, ...]:
        available = list(self._source.get_questions())
        self._rng.shuffle(available)
        if self._size is not None:
            available = available[: self._size]
        return tuple(available)
```

Shuffling and sampling were added without a single line of
`InMemoryQuestionBank` being modified, and because the wrapped object is typed
as the abstraction, `ShuffledQuestionBank` will wrap any future bank as well.

### D — Dependency Inversion Principle

> High-level modules should not depend on low-level modules; both should depend
> on abstractions.

`QuizSession` is the high-level module. Its constructor is typed entirely
against abstract base classes:

```python
def __init__(
    self,
    bank: QuestionBank,
    scoring: ScoringStrategy,
    answer_source: AnswerSource,
    view: QuizView,
    presenter: ResultPresenter,
) -> None:
```

`session.py` imports `QuestionBank`, `ScoringStrategy`, `AnswerSource`,
`QuizView` and `ResultPresenter` — five abstractions — and **not one concrete
class**. The dependency direction is inverted: both `QuizSession` and
`ConsoleAnswerSource` point at `AnswerSource`, and they know nothing about each
other.

The object graph is assembled only in `main.py`:

```python
session = QuizSession(
    bank=InMemoryQuestionBank(solid_questions()),
    scoring=SimpleScoring(),
    answer_source=ScriptedAnswerSource(DEMO_ANSWERS),
    view=ConsoleView(),
    presenter=ConsolePresenter(),
)
```

Switching the quiz between the keyboard and a scripted run — the difference
between `python3 main.py` and `python3 main.py demo` — changes which
`AnswerSource` is passed here and nothing else in the project.

### A note on Interface Segregation

ISP is not one of the three claimed principles, but the design respects it:
instead of one wide `UserInterface`, output is split into `QuizView`
(progress during the run) and `ResultPresenter` (the finished result), and
input is a third role, `AnswerSource`. `SummaryOnlyPresenter` implements a
single method and depends on nothing it does not use.
