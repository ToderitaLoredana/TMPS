# Laboratory Work No. 2 — Structural Design Patterns

**Author:** Tacu Loredana  
**Group:** FAF-242  
**Checked by:** Istrati Daniel, Universitary Assistant  
**Institution:** Technical University of Moldova, Faculty of Computers,
Informatics and Microelectronics, Department of Software and Automation
Engineering  
**Year:** 2026

## 1. Purpose and objectives

The purpose is to extend the existing Quiz Trainer with structural design
patterns that solve real composition and access problems. The implementation
uses Decorator, Proxy, and Facade in one execution path, preserves the Lab 1
Builder and Factory Method, depends on abstractions, and remains open to new
variants. The code uses Python abstract base classes even though the handout
lists class-oriented languages other than Python; Python is used because it is
the language explicitly required for this project.

## 2. Domain description

Quiz Trainer is a console application that builds multiple-choice quizzes,
selects and orders questions, reads answers, scores them, and presents a final
result. Lab 1 already separated these jobs behind `QuestionBank`,
`ScoringStrategy`, `AnswerSource`, `QuizView`, and `ResultPresenter`
abstractions. Lab 2 adds runtime bank transformations, authorization around a
quiz session, and a single high-level entry point for the whole subsystem.

The interacting runtime path is:

```text
Client -> QuizApplicationFacade -> AuthorizedQuizProxy -> QuizSession
       -> LimitedQuestionBank -> ShuffledQuestionBank -> InMemoryQuestionBank
```

## 3. Decorator pattern

### 3.1 Intent and fit

A quiz may need several independent question-bank transformations. Subclassing
for every combination would produce classes such as `ShuffledLimitedBank`.
Decorator keeps the `QuestionBank` interface and allows transformations to be
stacked dynamically. `QuestionBankDecorator` is the base decorator,
`InMemoryQuestionBank` the concrete component, and `ShuffledQuestionBank` and
`LimitedQuestionBank` the two concrete decorators.

### 3.2 Implemented UML

```mermaid
classDiagram
class QuestionBank { <<Component>> +get_questions() }
class InMemoryQuestionBank { <<ConcreteComponent>> +get_questions() }
class QuestionBankDecorator { <<Decorator>> -source: QuestionBank +get_questions() }
class ShuffledQuestionBank { <<ConcreteDecorator>> +get_questions() }
class LimitedQuestionBank { <<ConcreteDecorator>> +get_questions() }
QuestionBank <|.. InMemoryQuestionBank
QuestionBank <|.. QuestionBankDecorator
QuestionBankDecorator <|-- ShuffledQuestionBank
QuestionBankDecorator <|-- LimitedQuestionBank
QuestionBankDecorator o-- QuestionBank : wraps
```

### 3.3 Core code

Source: [`quiz_trainer/question_banks.py`](quiz_trainer/question_banks.py)

```python
class QuestionBankDecorator(QuestionBank, ABC):
    def __init__(self, source: QuestionBank) -> None:
        self._source = source

    def get_questions(self) -> tuple[Question, ...]:
        return self._source.get_questions()


class ShuffledQuestionBank(QuestionBankDecorator):
    def get_questions(self) -> tuple[Question, ...]:
        available = list(self._source.get_questions())
        self._rng.shuffle(available)
        if self._size is not None:
            available = available[: self._size]
        return tuple(available)


class LimitedQuestionBank(QuestionBankDecorator):
    def get_questions(self) -> tuple[Question, ...]:
        return super().get_questions()[: self._limit]
```

The base decorator implements the same interface as the wrapped component and
stores a `QuestionBank`, not a concrete class. Each concrete decorator adds one
responsibility and may wrap either the base bank or another decorator.

### 3.4 Tests

- `test_limit_after_shuffle_returns_seeded_subset_through_bank_interface`
  proves a stacked pair returns the literal seeded order `(4, 2)`.
- `test_shuffle_after_limit_keeps_both_decorators_stackable` proves the
  reverse composition also works through `QuestionBank`.
- Boundary tests prove an oversized limit is safe and a non-positive limit is
  rejected.

## 4. Proxy pattern

### 4.1 Intent and fit

Not every application role should be able to start a protected quiz. A Proxy
can enforce access without putting authorization branches into `QuizSession`.
`QuizRunner` is the subject interface, `QuizSession` is the real subject, and
`AuthorizedQuizProxy` is a protection proxy. Authorization itself is delegated
to `AccessPolicy`, so a new policy can be added without changing the proxy.

### 4.2 Implemented UML

```mermaid
classDiagram
class QuizRunner { <<Subject>> +run() QuizResult }
class QuizSession { <<RealSubject>> +run() QuizResult }
class AuthorizedQuizProxy { <<Proxy>> -subject: QuizRunner -policy: AccessPolicy -role: str +run() QuizResult }
class AccessPolicy { <<Policy>> +allows(role) bool }
class RoleAccessPolicy { <<ConcretePolicy>> +allows(role) bool }
QuizRunner <|.. QuizSession
QuizRunner <|.. AuthorizedQuizProxy
AuthorizedQuizProxy o-- QuizRunner : delegates
AuthorizedQuizProxy o-- AccessPolicy : checks
AccessPolicy <|.. RoleAccessPolicy
```

### 4.3 Core code

Source: [`quiz_trainer/access.py`](quiz_trainer/access.py)

```python
class AuthorizedQuizProxy(QuizRunner):
    def __init__(
        self,
        subject: QuizRunner,
        policy: AccessPolicy,
        role: str,
    ) -> None:
        self._subject = subject
        self._policy = policy
        self._role = role

    def run(self) -> QuizResult:
        if not self._policy.allows(self._role):
            raise PermissionError(
                f"role {self._role!r} cannot run this quiz"
            )
        return self._subject.run()
```

The proxy preserves the real subject's interface. It performs one access
check and returns the subject's result unchanged when authorized.

### 4.4 Tests

- `test_authorized_call_returns_the_real_subject_result_unchanged` proves the exact
  `QuizResult` from the subject is returned and the subject runs once.
- `test_unauthorized_call_is_blocked_before_the_subject_runs` proves a guest
  receives `PermissionError` and the subject run count remains zero.
- A policy test proves the allow-list is copied into immutable state.

## 5. Facade pattern

### 5.1 Intent and fit

Running a quiz requires a creator, transformations, scoring, input, output,
Builder, policy, session, and Proxy. `QuizApplicationFacade` exposes one
operation, `run_quiz(role)`, while keeping domain work in the existing
subsystem classes. It coordinates; it does not score answers or render output.

### 5.2 Implemented UML

```mermaid
classDiagram
class QuizApplicationFacade { <<Facade>> +run_quiz(role) QuizResult }
class QuestionBankCreator { <<FactoryMethod>> +create_bank(questions) QuestionBank }
class QuestionBankTransformation { <<ExtensionPoint>> +apply(bank) QuestionBank }
class QuizSessionBuilder { <<Builder>> +build() QuizSession }
class AuthorizedQuizProxy { <<Proxy>> +run() QuizResult }
QuizApplicationFacade --> QuestionBankCreator : creates
QuizApplicationFacade --> QuestionBankTransformation : applies
QuizApplicationFacade --> QuizSessionBuilder : assembles
QuizApplicationFacade --> AuthorizedQuizProxy : protects
```

### 5.3 Core code

Source: [`quiz_trainer/facade.py`](quiz_trainer/facade.py)

```python
def run_quiz(self, role: str) -> QuizResult:
    bank = self._creator.create_bank(self._questions)
    for transformation in self._transformations:
        bank = transformation.apply(bank)

    session = (
        QuizSessionBuilder()
        .with_bank(bank)
        .with_scoring(self._scoring)
        .with_answer_source(self._answer_source)
        .with_view(self._view)
        .with_presenter(self._presenter)
        .build()
    )
    protected_session = AuthorizedQuizProxy(
        subject=session,
        policy=self._access_policy,
        role=role,
    )
    return protected_session.run()
```

The method is a thin coordination layer. `QuestionBankTransformation` is an
extension point, so additional decorators can be introduced as new classes
without editing the facade.

### 5.4 Tests

- `test_run_quiz_coordinates_decorators_and_returns_presented_result` proves
  the final order `(4, 2)`, score `2.0`, and result propagation.
- `test_run_quiz_denies_access_before_any_result_is_presented` proves a denied
  request produces no presentation side effect.
- The integration and CLI tests prove all three structural patterns cooperate
  in one real execution path.

## 6. Pattern interaction and reuse of Lab 1

The client invokes only `QuizApplicationFacade.run_quiz()`. The facade calls
the Lab 1 Factory Method to create a base bank, applies two decorators, uses
the Lab 1 Builder to assemble `QuizSession`, then wraps the session in the
Proxy. An authorized call reaches the real session, whose request reaches the
outer limit decorator, the shuffle decorator, and finally the base bank.

This satisfies the requirement that the patterns interact rather than appear
as isolated demonstrations. Client code at each boundary depends on an
abstraction: `QuestionBank`, `QuizRunner`, `AccessPolicy`, or
`QuestionBankTransformation`.

## 7. Measurable evidence

The complete suite contains 18 tests: 7 inherited creational-pattern tests and
11 structural-pattern tests. The single command is:

```bash
python3 -m unittest discover -v
```

Observed result: `Ran 18 tests ... OK`.

The deterministic demo command is:

```bash
python3 main.py structural-demo
```

Observed result: four questions, `Correct answers: 4/4`, `Score: 100.0%`, and
`Verdict: PASS`.

## 8. Open/closed design and likely defense change

A new question-bank effect requires a new `QuestionBankDecorator` and a new
`QuestionBankTransformation`; no existing bank, session, proxy, or facade
method needs modification. A new access rule requires a new `AccessPolicy`.
A new result format already fits the existing `ResultPresenter` abstraction.

For a live change request such as “only instructors may run hard quizzes,” a
new policy can inspect an injected quiz classification and implement
`AccessPolicy.allows()`. The proxy and facade remain unchanged.

## 9. Conclusions

The hardest part was separating legitimate structural responsibilities from
classes that would only carry pattern names. Decorator fits transformations
that must compose; Proxy fits access that must happen before execution; Facade
fits object-graph construction that clients should not repeat.

If the application became persistent or multi-user, the next design change
would make the facade create a fresh answer source and view per run, because
the scripted source intentionally holds a cursor. The current console program
creates one facade per run, so this lifecycle is correct and explicit.

The final design preserves SOLID boundaries from Lab 1, reuses its Builder and
Factory Method, and demonstrates an actual integrated path with automated
evidence rather than three disconnected examples.
