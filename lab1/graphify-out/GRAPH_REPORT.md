# Graph Report - lab1  (2026-10-08)

## Corpus Check
- Corpus is ~4,592 words - fits in a single context window. You may not need a graph.

## Summary
- 199 nodes · 495 edges · 9 communities (7 shown, 2 thin omitted)
- Extraction: 85% EXTRACTED · 15% INFERRED · 0% AMBIGUOUS · INFERRED: 74 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Models and Scoring
- Answers and Presentation
- Question Banks
- Answer Input
- SOLID Design
- Composition Root
- Quiz Results

## God Nodes (most connected - your core abstractions)
1. `Question` - 53 edges
2. `QuizResult` - 27 edges
3. `InMemoryQuestionBank` - 22 edges
4. `Answer` - 20 edges
5. `QuizSession` - 19 edges
6. `Difficulty` - 17 edges
7. `ScriptedAnswerSource` - 16 edges
8. `ShuffledQuestionBank` - 16 edges
9. `NegativeMarkingScoring` - 16 edges
10. `WeightedByDifficultyScoring` - 14 edges

## Surprising Connections (you probably didn't know these)
- `QuizSessionTests` --uses--> `ScriptedAnswerSource`  [INFERRED]
  tests/test_banks_input_and_session.py → quiz_trainer/answer_sources.py
- `questions()` --uses--> `Difficulty`  [INFERRED]
  tests/test_banks_input_and_session.py → quiz_trainer/models.py
- `QuizResultTests` --uses--> `Difficulty`  [INFERRED]
  tests/test_models_and_scoring.py → quiz_trainer/models.py
- `AssignmentApiTests` --uses--> `Difficulty`  [INFERRED]
  tests/test_public_api_and_cli.py → quiz_trainer/models.py
- `SilentView` --uses--> `Question`  [INFERRED]
  tests/test_banks_input_and_session.py → quiz_trainer/models.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **QuizSession injected collaborators** — lab1_readme_questionbank, lab1_readme_scoringstrategy, lab1_readme_answersource, lab1_readme_quizview, lab1_readme_resultpresenter, lab1_readme_quizsession [EXTRACTED 1.00]
- **SOLID principles implemented by Quiz Trainer** — lab1_readme_quiz_trainer, lab1_readme_single_responsibility_principle, lab1_readme_open_closed_principle, lab1_readme_dependency_inversion_principle [EXTRACTED 1.00]
- **Reproducible demonstration scenarios** — lab1_sample_output_scenario_1, lab1_sample_output_scenario_2, lab1_sample_output_scenario_3 [EXTRACTED 1.00]

## Communities (9 total, 2 thin omitted)

### Community 0 - "Models and Scoring"
Cohesion: 0.10
Nodes (9): Difficulty, Question, NegativeMarkingScoring, ScoringStrategy, SimpleScoring, WeightedByDifficultyScoring, question(), QuestionTests (+1 more)

### Community 1 - "Answers and Presentation"
Cohesion: 0.08
Nodes (6): Answer, QuizView, ResultPresenter, SummaryOnlyPresenter, SilentView, CommandLineTests

### Community 2 - "Question Banks"
Cohesion: 0.14
Nodes (7): InMemoryQuestionBank, QuestionBank, ShuffledQuestionBank, QuestionBankTests, questions(), QuizSessionTests, AssignmentApiTests

### Community 3 - "Answer Input"
Cohesion: 0.12
Nodes (5): AnswerSource, ConsoleAnswerSource, ScriptedAnswerSource, option_letter(), AnswerSourceTests

### Community 4 - "SOLID Design"
Cohesion: 0.11
Nodes (20): AnswerSource, ConsoleAnswerSource, ConsolePresenter, ConsoleView, InMemoryQuestionBank, NegativeMarkingScoring, QuestionBank, Quiz Trainer (+12 more)

### Community 5 - "Composition Root"
Cohesion: 0.20
Nodes (10): banner(), interactive_session(), main(), scenario_negative_marking(), scenario_simple_scoring(), scenario_weighted_subset(), ConsolePresenter, ConsoleView (+2 more)

### Community 6 - "Quiz Results"
Cohesion: 0.15
Nodes (3): QuizResult, CapturingPresenter, QuizResultTests

## Knowledge Gaps
- **5 isolated node(s):** `InMemoryQuestionBank`, `ConsoleAnswerSource`, `ScriptedAnswerSource`, `ConsoleView`, `SummaryOnlyPresenter`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 72 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Question` connect `Models and Scoring` to `Answers and Presentation`, `Question Banks`, `Answer Input`, `Composition Root`, `Quiz Results`?**
  _High betweenness centrality (0.268) - this node is a cross-community bridge._
- **Are the 16 inferred relationships involving `Question` (e.g. with `AnswerSource` and `ConsoleAnswerSource`) actually correct?**
  _`Question` has 16 INFERRED edges - model-reasoned connections that need verification._
- **What connects `InMemoryQuestionBank`, `ConsoleAnswerSource`, `ScriptedAnswerSource` to the rest of the system?**
  _5 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Models and Scoring` be split into smaller, more focused modules?**
  _Cohesion score 0.10220673635307782 - nodes in this community are weakly interconnected._
- **Why does `QuizResult` connect `Quiz Results` to `Models and Scoring`, `Answers and Presentation`, `Question Banks`, `Composition Root`?**
  _High betweenness centrality (0.094) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `QuizResult` (e.g. with `ConsolePresenter` and `ResultPresenter`) actually correct?**
  _`QuizResult` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Should `Answers and Presentation` be split into smaller, more focused modules?**
  _Cohesion score 0.08232118758434548 - nodes in this community are weakly interconnected._