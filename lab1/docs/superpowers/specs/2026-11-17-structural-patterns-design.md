# Quiz Maker Structural Patterns Design

## Intent

Extend the existing Quiz Trainer from Laboratory Work No. 1 with structural
design patterns that solve real problems in the same application. The result
must remain a readable console program, preserve the existing creational
patterns, and be easy to explain during the laboratory defense.

## Requirements

- Implement in Python, following the user's explicit language choice even
  though the handout disallows Python.
- Use classic class-based OOP and abstract base classes.
- Implement three complete structural patterns: Decorator, Proxy, and Facade.
- Make the patterns interact in one path:
  `Client -> Facade -> Proxy -> QuizSession -> Decorated QuestionBank`.
- Reuse Builder and Factory Method from Laboratory Work No. 1.
- Keep clients dependent on abstractions and permit new variants through new
  classes rather than edits to the quiz engine.
- Provide at least two tests per structural pattern and a runnable demo.
- Preserve existing Lab 1 behavior and tests.
- Update the README and produce a formal PDF report following the supplied
  academic template.

## Design

### Decorator

`QuestionBankDecorator` implements `QuestionBank` and stores another
`QuestionBank`. `ShuffledQuestionBank` becomes one concrete decorator and
`LimitedQuestionBank` becomes a second. They may be stacked in either order
and remain substitutable for a plain bank.

### Proxy

`QuizRunner` is the common subject abstraction with `run() -> QuizResult`.
`QuizSession` is the real subject. `AuthorizedQuizProxy` implements the same
interface, delegates authorized calls unchanged, and raises `PermissionError`
before touching the real subject for unauthorized roles. An injected
`AccessPolicy` abstraction keeps authorization extensible.

### Facade

`QuizApplicationFacade` hides factory creation, decorator composition,
builder assembly, and proxy creation. Its public `run_quiz()` method returns
the real `QuizResult`; it does not contain scoring or presentation logic.

## Documentation

The report will identify Tacu Loredana, FAF-242, and Istrati Daniel,
Universitary Assistant. It will include the domain description, a subsection
for each pattern, implementation-specific UML, 10-30-line code excerpts,
two named tests per pattern with passing evidence, pattern interaction,
conclusions, and defense/change-request notes.

