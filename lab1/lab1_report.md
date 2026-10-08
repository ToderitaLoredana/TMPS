<div align="center">

**MINISTRY OF EDUCATION, CULTURE AND RESEARCH OF THE**  
**REPUBLIC OF MOLDOVA**

**Technical University of Moldova**  
**Faculty of Computers, Informatics and Microelectronics**  
**Department of Software and Automation Engineering**

<br><br>

# Tacu Loredana

## FAF-242

<br><br>

# REPORT

## Laboratory Work No.0

### SOLID Principles

**Project: Quiz Trainer**

<br><br>

Checked by:  
Istrati Daniel, PhD  
Department of Software and Automation Engineering,  
Faculty of Computers, Informatics and Microelectronics

<br><br>

**UTM Chisinau - 2026**

</div>

---

# 1 Purpose of the Laboratory Work

The purpose of this laboratory work is to study the SOLID principles and apply three of them in a simple object-oriented project. The selected principles are:

1. **S - Single Responsibility Principle (SRP)**
2. **O - Open/Closed Principle (OCP)**
3. **D - Dependency Inversion Principle (DIP)**

To demonstrate these principles, a console-based multiple-choice quiz trainer was implemented in Python. The application separates question storage, answer input, scoring, presentation, and session coordination into independent components.

# 2 Problem Conditions

## Requirements and Conditions

The laboratory requirement is to implement three letters from SOLID in a simple project.

The project must therefore:

1. contain a small but functional object-oriented application;
2. demonstrate three identifiable SOLID principles;
3. make the responsibilities and dependencies between classes clear;
4. allow behavior to be extended or replaced with minimal changes to existing code; and
5. provide a way to run and verify the implementation.

# 3 Project Description

The implemented project is **Quiz Trainer**, a console application that asks multiple-choice questions about SOLID principles. It supports interactive use and reproducible demonstration scenarios.

The application can be started interactively with:

```bash
python3 main.py
```

The three predefined demonstration scenarios can be run with:

```bash
python3 main.py demo
```

The demonstrations use different combinations of question banks, scoring strategies, answer sources, and presenters. This makes it possible to observe how concrete implementations can be replaced without changing the central quiz workflow.

## 3.1 Project Structure

```text
lab1/
|-- main.py
|-- quiz_trainer/
|   |-- __init__.py
|   |-- models.py
|   |-- question_banks.py
|   |-- answer_sources.py
|   |-- scoring.py
|   |-- presentation.py
|   |-- session.py
|   `-- sample_data.py
|-- tests/
|   |-- test_models_and_scoring.py
|   |-- test_banks_input_and_session.py
|   `-- test_public_api_and_cli.py
|-- README.md
`-- sample_output.txt
```

The main responsibilities are distributed as follows:

| Module | Responsibility |
|---|---|
| `models.py` | Defines the domain data: questions, answers, difficulty, and quiz results. |
| `question_banks.py` | Selects the questions and determines their order. |
| `answer_sources.py` | Obtains answers from the keyboard or a predefined script. |
| `scoring.py` | Calculates earned and maximum points. |
| `presentation.py` | Displays questions, feedback, and final results. |
| `session.py` | Coordinates the steps of a quiz session. |
| `main.py` | Creates the concrete objects and injects them into the session. |

# 4 Implemented SOLID Principles

## 4.1 Single Responsibility Principle

The Single Responsibility Principle states that a class should have only one reason to change.

The project separates the different jobs of the quiz into focused classes:

| Responsibility | Class | Reason to change |
|---|---|---|
| Supply questions | `InMemoryQuestionBank` | The source or storage of questions changes. |
| Shuffle or limit questions | `ShuffledQuestionBank` | Question-selection rules change. |
| Read keyboard input | `ConsoleAnswerSource` | The input mechanism changes. |
| Calculate points | A `ScoringStrategy` implementation | The scoring rules change. |
| Show live quiz information | `ConsoleView` | The question or feedback layout changes. |
| Present final results | A `ResultPresenter` implementation | The final report format changes. |
| Coordinate the workflow | `QuizSession` | The order of quiz operations changes. |

The central `QuizSession.run()` method does not directly call `input()` or `print()`. It delegates those operations to collaborators:

```python
for number, question in enumerate(questions, start=1):
    self._view.show_question(question, number, total)
    selected_index = self._answer_source.read_answer(question)
    answer = Answer(
        question=question,
        selected_index=selected_index,
        points_awarded=self._scoring.score(question, selected_index),
        max_points=self._scoring.max_points(question),
    )
    answers.append(answer)
    self._view.show_feedback(answer)
```

As a result, input, output, scoring, and orchestration can evolve independently.

## 4.2 Open/Closed Principle

The Open/Closed Principle states that software entities should be open for extension but closed for modification.

`QuizSession` works with abstractions and does not contain branches that check which concrete scoring strategy, question bank, or presenter it received. New behavior can therefore be introduced through new implementations.

For example, the project contains three scoring strategies:

- `SimpleScoring` awards one point for a correct answer;
- `NegativeMarkingScoring` subtracts a configurable penalty for an incorrect answer; and
- `WeightedByDifficultyScoring` awards more points for more difficult questions.

All three implement the same abstraction:

```python
class ScoringStrategy(ABC):
    @abstractmethod
    def score(self, question: Question, selected_index: int) -> float:
        ...

    @abstractmethod
    def max_points(self, question: Question) -> float:
        ...
```

Changing the scoring system only requires injecting a different strategy. The `QuizSession` class does not need to be modified.

`ShuffledQuestionBank` provides another example. It implements `QuestionBank` while also wrapping another `QuestionBank`:

```python
class ShuffledQuestionBank(QuestionBank):
    def __init__(self, source: QuestionBank, size: int | None = None, ...):
        self._source = source
        self._size = size

    def get_questions(self) -> tuple[Question, ...]:
        available = list(self._source.get_questions())
        self._rng.shuffle(available)
        if self._size is not None:
            available = available[:self._size]
        return tuple(available)
```

This adds shuffling and sampling without changing `InMemoryQuestionBank` or the session logic.

## 4.3 Dependency Inversion Principle

The Dependency Inversion Principle states that high-level modules should not depend directly on low-level modules. Both should depend on abstractions.

`QuizSession` is the high-level orchestration component. Its constructor accepts abstractions rather than concrete console or storage classes:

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

The concrete dependency graph is assembled in `main.py`, which acts as the composition root:

```python
session = QuizSession(
    bank=InMemoryQuestionBank(solid_questions()),
    scoring=SimpleScoring(),
    answer_source=ScriptedAnswerSource(DEMO_ANSWERS),
    view=ConsoleView(),
    presenter=ConsolePresenter(),
)
```

This design permits the same high-level workflow to run with keyboard input or scripted input, fixed or shuffled questions, different scoring rules, and different result formats.

# 5 Demonstration Scenarios

Three scenarios are provided to demonstrate that collaborators can be replaced independently:

| Scenario | Question bank | Scoring strategy | Presenter |
|---|---|---|---|
| 1 | `InMemoryQuestionBank` | `SimpleScoring` | `ConsolePresenter` |
| 2 | `InMemoryQuestionBank` | `NegativeMarkingScoring` | `ConsolePresenter` |
| 3 | `ShuffledQuestionBank` | `WeightedByDifficultyScoring` | `SummaryOnlyPresenter` |

Scenarios 1 and 2 use the same questions and answers. Only the scoring strategy changes:

```text
Scenario 1: 6/8 correct, 6.0/8.0 points, 75.0%
Scenario 2: 6/8 correct, 5.0/8.0 points, 62.5%
```

Scenario 3 also replaces the question bank and presenter:

```text
[PASS] 3/4 correct, 6.0/9.0 points (66.7%)
```

These results show that each extension changes only the appropriate collaborator while the `QuizSession` algorithm remains unchanged.

# 6 Testing and Verification

The project includes unit and integration tests for:

- question validation;
- simple, negative, and difficulty-weighted scoring;
- quiz result calculations;
- fixed and shuffled question banks;
- console and scripted answer sources;
- session orchestration;
- result presentation; and
- interactive and demonstration command-line modes.

The test suite is executed with:

```bash
python3 -m unittest discover -v
```

Verification result:

```text
Ran 21 tests

OK
```

The demonstration output produced by `python3 main.py demo` was also compared with `sample_output.txt`; the outputs matched exactly.

# 7 Conclusion and Critical Analysis

## Summary of Work

- Implemented a functional console-based quiz trainer in Python.
- Divided question selection, input, scoring, presentation, and coordination into separate components.
- Demonstrated the Single Responsibility, Open/Closed, and Dependency Inversion principles.
- Added multiple interchangeable implementations for scoring, question selection, input, and result presentation.
- Created reproducible demonstration scenarios.
- Added and executed 21 automated tests successfully.

## Critical Analysis

- **Separation improves testability:** because `QuizSession` receives its dependencies, the tests can replace console components with scripted or capturing implementations. This makes the high-level workflow testable without manual keyboard input.
- **Extension points should be intentional:** the abstractions introduce more classes than a minimal quiz would require, but each abstraction is used by at least one interchangeable implementation. The additional structure therefore demonstrates practical extensibility rather than abstraction for its own sake.
- **The composition root contains expected concrete dependencies:** `main.py` imports the concrete implementations, but this does not violate Dependency Inversion. Its responsibility is specifically to select and connect those implementations. The high-level session remains independent of them.
- **SRP can be refined further:** `ConsoleAnswerSource` reads input and prints an invalid-input message. A stricter design could delegate that message to `QuizView`, keeping the input component concerned only with reading and validation.
- **Interface segregation is also partially demonstrated:** input, live progress output, and final result presentation use separate abstractions. Although Interface Segregation is not one of the three required principles, the narrow interfaces prevent collaborators from depending on methods they do not use.

Overall, the project satisfies the requirement to implement three SOLID principles in a simple application. The three selected principles are visible both in the class structure and in the way alternative behaviors are injected and tested without modifying the central quiz workflow.
