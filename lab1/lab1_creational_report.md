<div align="center">

##### MINISTRY OF EDUCATION, CULTURE AND RESEARCH OF THE REPUBLIC OF MOLDOVA

**Technical University of Moldova**  
**Faculty of Computers, Informatics and Microelectronics**

<br>

Tacu Loredana  
FAF-242

<br>

REPORT

### Laboratory Work No. 1

#### Creational Design Patterns

**Project: Quiz Trainer**

<br><br>

#### Checked by:
##### Istrati Daniel, PhD
Department of Software and Automation Engineering  
Faculty of Computers, Informatics and Microelectronics

<br><br>

**UTM Chisinau - 2026**

</div>

---

# 1. Purpose of the Laboratory Work

The purpose of this laboratory work is to study creational design patterns
and integrate three of them into the Quiz Trainer project started in
Laboratory Work No. 0. The selected patterns are:

1. **Builder**;
2. **Prototype**;
3. **Factory Method**.

The implementation keeps the existing quiz workflow while moving object
creation into explicit, reusable components.

# 2. Project Description

Quiz Trainer is a console multiple-choice application. A quiz session needs a
question bank, scoring strategy, answer source, live view, and result
presenter. Laboratory 1 adds a question set about creational patterns and
uses creational patterns to construct both questions and complete sessions.

The application can be run interactively with:

```bash
python3 main.py
```

Three deterministic demonstrations can be run with:

```bash
python3 main.py demo
```

The tests can be run with:

```bash
python3 -m unittest discover -s tests_creational -v
```

# 3. Project Structure

```text
lab1/
|-- main.py
|-- quiz_trainer/
|   |-- builders.py          Builder implementation
|   |-- factories.py         Factory Method implementation
|   |-- models.py            Question Prototype and domain models
|   |-- sample_data.py       clones prototypes into Lab 1 questions
|   |-- question_banks.py    products created by the factories
|   |-- session.py           object constructed by the Builder
|   `-- ...                  Lab 0 collaborators
|-- tests_creational/
|   |-- test_builder.py
|   |-- test_factory_method.py
|   |-- test_prototype.py
|   `-- test_creational_quiz.py
`-- lab1_creational_report.md
```

# 4. Implemented Creational Patterns

## 4.1 Builder

### Intent

Builder separates the step-by-step construction of a complex object from the
object's representation, so the same construction process can create
different representations. In the canonical structure, a Director controls a
Builder, a ConcreteBuilder creates the parts, and `GetResult()` returns the
Product. In this project, `build_session()` acts as the Director,
`QuizSessionBuilder` combines the Builder and ConcreteBuilder roles, and
`QuizSession` is the Product. A session requires five collaborators, so calling
its constructor directly in every scenario is verbose and makes it easy to
omit a component.

### Implementation

`QuizSessionBuilder` stores each selected collaborator. Every `with_*` method
returns the same builder, which permits a fluent construction chain:

```python
session = (
    QuizSessionBuilder()
    .with_bank(bank)
    .with_scoring(SimpleScoring())
    .with_answer_source(ScriptedAnswerSource(answers))
    .with_view(ConsoleView())
    .with_presenter(ConsolePresenter())
    .build()
)
```

The `build()` method verifies that all required parts exist. If a component is
missing, it raises `ValueError`; otherwise, it creates and returns the final
`QuizSession`.

### How it works

1. The client creates an empty builder.
2. Each fluent method adds one collaborator.
3. `build()` validates the accumulated configuration.
4. The builder passes the validated collaborators to `QuizSession`.
5. The created session runs exactly like the original Lab 0 session.

This pattern makes object construction readable and centralizes construction
validation without moving quiz behavior into the builder.

## 4.2 Prototype

### Intent

Prototype creates new objects from initialized instances intended for cloning.
A collection or cache can retain several prototype objects. The canonical
participants are Client, Prototype, and ConcretePrototype. In this project,
`creational_questions()` is the Client, `Question` provides the Prototype
contract and ConcretePrototype implementation, and `definition_prototype` is
the initialized instance that is cloned.

### Implementation

`Question` is an immutable dataclass and exposes `clone()`:

```python
def clone(self, **changes: object) -> Question:
    return replace(self, **changes)
```

`creational_questions()` first defines a reusable question prototype with a
common set of pattern names. It then derives concrete questions:

```python
definition_prototype.clone(
    id=102,
    text="Which pattern creates objects by cloning a Prototype?",
    correct_index=1,
)
```

### How it works

1. A valid `Question` is created as the prototype.
2. The client calls `clone()` and supplies only the fields that must differ.
3. `dataclasses.replace()` creates a separate `Question` instance.
4. The dataclass validation runs for the new object as well.
5. The original prototype remains unchanged because `Question` is immutable.

This avoids repetitive construction and guarantees that cloned questions
retain valid shared defaults.

## 4.3 Factory Method

### Intent

Factory Method defines an interface for object creation while allowing
concrete creators to decide which related derived product is returned. It is
commonly combined with other creational patterns. The canonical participants
map directly to the project: `QuestionBankCreator` is Creator, its two
subclasses are ConcreteCreators, `QuestionBank` is Product, and the fixed and
shuffled banks are ConcreteProducts.

### Implementation

`QuestionBankCreator` declares the factory method:

```python
class QuestionBankCreator(ABC):
    @abstractmethod
    def create_bank(self, questions: Iterable[Question]) -> QuestionBank:
        ...
```

Two creators override it:

- `FixedQuestionBankCreator` returns an `InMemoryQuestionBank` that preserves
  declaration order;
- `ShuffledQuestionBankCreator` returns a `ShuffledQuestionBank` with an
  optional size and seed.

The client function in `main.py` accepts the creator abstraction:

```python
bank = creator.create_bank(creational_questions())
```

### How it works

1. The client chooses a concrete creator for the desired quiz mode.
2. The client calls the common `create_bank()` factory method.
3. The concrete creator instantiates the appropriate question-bank product.
4. The returned object is used through the `QuestionBank` abstraction.
5. The remaining quiz construction does not depend on the concrete bank.

Adding another bank creation policy requires a new creator class, not changes
to the session-building workflow.

# 5. Interaction Between the Patterns

The three patterns form one creation pipeline:

```text
Question prototype
       |
       | clone()
       v
Lab 1 Question objects
       |
       | QuestionBankCreator.create_bank()
       v
QuestionBank product
       |
       | QuizSessionBuilder.with_bank(...)
       v
Complete QuizSession
```

Prototype creates the domain objects, Factory Method selects the container
and ordering policy, and Builder assembles the final runnable session with the
remaining collaborators.

# 6. Verification

The automated tests verify observable behavior:

- a cloned question can be customized while its prototype stays unchanged;
- the fixed creator preserves order;
- the shuffled creator creates a deterministic limited bank when given a
  seed;
- the builder creates a runnable session;
- an incomplete builder is rejected;
- the CLI demonstration runs the creational-pattern quiz successfully.

The demo also provides three runtime configurations: fixed/simple scoring,
fixed/negative scoring, and shuffled/weighted scoring.

# 7. Conclusion and Critical Analysis

The laboratory integrates three creational design patterns into an existing
project without replacing its Lab 0 architecture. Each pattern solves a
distinct construction problem:

- Builder manages a multi-part object and validates it before creation;
- Prototype efficiently derives similar immutable questions;
- Factory Method chooses a question-bank product without coupling the client
  to its concrete class.

The patterns add more classes than direct constructors would require, so they
should be used only where their flexibility is valuable. In this project the
extra structure is justified because the demo already creates several quiz
configurations, question templates share data, and bank policies are
interchangeable.

# 8. UML Diagrams and Romanian Explanation

Detailed Romanian explanations of the purpose, operation, and functional
effect of each pattern, together with UML diagrams for the creational patterns
and the previously implemented SOLID principles, are available in
[`design_patterns_and_solid_uml.md`](design_patterns_and_solid_uml.md).
