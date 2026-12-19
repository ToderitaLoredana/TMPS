# Quiz Maker Structural Patterns Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Extend Quiz Trainer with interacting Decorator, Proxy, and Facade patterns, tests, a runnable demo, and a formal PDF report.

**Architecture:** Decorators compose question-bank transformations, a proxy protects the existing session through a common runner abstraction, and a facade builds the entire object graph using the existing Factory Method and Builder. The integrated runtime path is client to facade to proxy to real session to decorated question bank.

**Tech Stack:** Python 3.10+ standard library, `unittest`, Mermaid/Graphviz-compatible UML source, ReportLab, Poppler.

**Spec:** `docs/superpowers/specs/2026-11-17-structural-patterns-design.md`

## Global Constraints

- Preserve all existing Lab 1 behavior and user changes.
- Use Python ABCs for every structural-pattern abstraction.
- Provide at least two tests for each of the three patterns.
- Keep the project runnable with one console command and tests runnable with one command.
- The facade delegates and coordinates; it must not absorb domain logic.
- Final report metadata: Tacu Loredana, FAF-242; checked by Istrati Daniel, Universitary Assistant.

## Review Focus

- An unauthorized proxy call must not execute or partially execute the real session.
- Decorator stacks must preserve the `QuestionBank` interface and deterministic seeded behavior.
- A limit larger than the bank must return all questions without duplication.
- The facade must return the exact result produced by the real session.
- Existing creational tests and demo behavior must remain green.

---

### Task 1: Question Bank Decorator

**Files:**
- Modify: `quiz_trainer/question_banks.py`
- Create: `tests_structural/test_decorator.py`

**Interfaces:**
- Consumes: `QuestionBank.get_questions() -> tuple[Question, ...]`
- Produces: `QuestionBankDecorator`, `ShuffledQuestionBank`, `LimitedQuestionBank`

- [ ] Write tests proving both concrete decorators preserve the abstraction and stacked decorators produce the expected seeded subset.
- [ ] Run the decorator tests and verify failure because the base and limit decorators do not exist.
- [ ] Implement the abstract decorator and concrete limit behavior; refactor the existing shuffle class to extend the base.
- [ ] Run the decorator tests and all existing tests.

### Task 2: Protected Quiz Runner Proxy

**Files:**
- Modify: `quiz_trainer/session.py`
- Create: `quiz_trainer/access.py`
- Create: `tests_structural/test_proxy.py`

**Interfaces:**
- Consumes: `QuizResult`, existing `QuizSession.run()`
- Produces: `QuizRunner.run() -> QuizResult`, `AccessPolicy.allows(role: str) -> bool`, `RoleAccessPolicy`, `AuthorizedQuizProxy`

- [ ] Write tests proving authorized delegation returns the unchanged result and unauthorized access raises before calling the subject.
- [ ] Run the proxy tests and verify failure from missing types.
- [ ] Introduce the common subject interface, policy abstraction, concrete policy, and proxy.
- [ ] Run proxy tests and the full suite.

### Task 3: Application Facade and Integrated Demo

**Files:**
- Create: `quiz_trainer/facade.py`
- Modify: `quiz_trainer/builders.py`
- Modify: `quiz_trainer/__init__.py`
- Modify: `main.py`
- Create: `tests_structural/test_facade.py`
- Create: `tests_structural/test_integration.py`

**Interfaces:**
- Consumes: Factory Method creators, Builder, decorators, proxy, scoring/input/presentation abstractions
- Produces: `QuizApplicationFacade.run_quiz(role: str) -> QuizResult`

- [ ] Write two facade tests for object-graph delegation and result propagation plus an integration test for the full pattern path.
- [ ] Run the tests and verify failure because the facade is missing.
- [ ] Implement facade composition and add a deterministic `structural-demo` command.
- [ ] Run all structural and creational tests plus both demos.

### Task 4: Documentation, Report, and Verification

**Files:**
- Modify: `README.md`
- Create: `lab2_structural_report.md`
- Create: `docs/uml/lab2_structural_patterns.mmd`
- Create: `tools/generate_lab2_report.py`
- Create: `output/pdf/lab2_structural_patterns_report.pdf`

**Interfaces:**
- Consumes: final source, test names/output, runtime output, report template metadata
- Produces: complete hand-in documentation and verified PDF

- [ ] Update run/test instructions and project structure without removing Lab 1 documentation.
- [ ] Capture passing tests and deterministic demo output.
- [ ] Write the report with domain description, three pattern sections, UML, code excerpts, test evidence, interaction, conclusions, and defense notes.
- [ ] Generate the PDF after marking the artifact operation, render every page, and inspect for clipping/overlap.
- [ ] Re-run the full test suite and both demos; record exact verification results.

