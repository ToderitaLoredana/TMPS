# Explicații și diagrame UML — Quiz Trainer

Acest document explică de ce au fost introduse cele trei pattern-uri
creaționale, cum funcționează în cod și ce schimbare aduce fiecare în
funcționalitatea proiectului. Ultima parte prezintă și principiile SOLID
implementate anterior.

Conform prezentării, pattern-urile creaționale se ocupă de instanțierea
claselor și se împart în două categorii:

- **class-creation patterns**, care folosesc moștenirea; în proiect,
  `Factory Method` aparține acestei categorii;
- **object-creation patterns**, care folosesc delegarea; `Prototype` și
  `Builder` aparțin acestei categorii.

Diagramele de mai jos păstrează participanții canonici prezentați în curs și
arată lângă fiecare participant corespondentul său din Quiz Trainer.

## 1. Fluxul complet de creare

Cele trei pattern-uri nu sunt exemple izolate. Ele formează un singur flux:

```mermaid
flowchart LR
    P[Question prototype] -->|clone| Q[Întrebări concrete]
    Q -->|create_bank| F[QuestionBankCreator]
    F --> B[QuestionBank]
    B -->|with_bank| S[QuizSessionBuilder]
    C[ScoringStrategy] --> S
    A[AnswerSource] --> S
    V[QuizView] --> S
    R[ResultPresenter] --> S
    S -->|build| QS[QuizSession]
    QS -->|run| RESULT[QuizResult]
```

`Prototype` creează întrebările, `Factory Method` alege tipul băncii de
întrebări, iar `Builder` asamblează sesiunea completă.

---

## 2. Builder

### Scopul implementării

În prezentare, Builder separă construcția unui obiect de reprezentarea lui,
astfel încât același proces de construcție să poată produce reprezentări
diferite. Participanții canonici sunt `Director`, `Builder`,
`ConcreteBuilder` și `Product`.

Constructorul `QuizSession` are nevoie de cinci colaboratori: banca de
întrebări, strategia de punctare, sursa răspunsurilor, view-ul și presenter-ul.
Builder a fost introdus pentru ca acest obiect complex să fie construit
treptat, într-o formă ușor de citit și validat.

În implementarea curentă, funcția `build_session()` îndeplinește rolul de
Director, `QuizSessionBuilder` reunește rolurile Builder și ConcreteBuilder,
iar `QuizSession` este Product. O clasă abstractă Builder separată nu este
necesară cât timp proiectul are o singură reprezentare a sesiunii.

### Cum funcționează

1. Se creează un `QuizSessionBuilder` gol.
2. Metodele `with_bank()`, `with_scoring()`, `with_answer_source()`,
   `with_view()` și `with_presenter()` memorează componentele.
3. Fiecare metodă returnează același builder, de aceea apelurile pot fi
   înlănțuite.
4. `build()` verifică dacă există toate componentele obligatorii.
5. Dacă lipsește ceva, este aruncat `ValueError`; altfel este creată sesiunea.

### Diagramă UML

```mermaid
classDiagram
    class BuildSessionDirector {
        <<Director>>
        +construct(creator, scoring, source, presenter) QuizSession
    }

    class BuilderRole {
        <<Builder>>
        +with_bank(bank)
        +with_scoring(scoring)
        +with_answer_source(source)
        +with_view(view)
        +with_presenter(presenter)
        +build() QuizSession
    }

    class QuizSessionBuilder {
        <<ConcreteBuilder>>
        -QuestionBank bank
        -ScoringStrategy scoring
        -AnswerSource answer_source
        -QuizView view
        -ResultPresenter presenter
        +with_bank(bank) QuizSessionBuilder
        +with_scoring(scoring) QuizSessionBuilder
        +with_answer_source(source) QuizSessionBuilder
        +with_view(view) QuizSessionBuilder
        +with_presenter(presenter) QuizSessionBuilder
        +build() QuizSession
    }

    class QuizSession {
        <<Product>>
        +run() QuizResult
    }

    class QuestionBank
    class ScoringStrategy
    class AnswerSource
    class QuizView
    class ResultPresenter

    BuildSessionDirector o-- BuilderRole : builder
    BuilderRole <|.. QuizSessionBuilder : implementează rolul
    BuildSessionDirector ..> QuizSession : Construct()
    QuizSessionBuilder --> QuestionBank : BuildPart()
    QuizSessionBuilder --> ScoringStrategy : BuildPart()
    QuizSessionBuilder --> AnswerSource : BuildPart()
    QuizSessionBuilder --> QuizView : BuildPart()
    QuizSessionBuilder --> ResultPresenter : BuildPart()
    QuizSessionBuilder ..> QuizSession : GetResult()
    QuizSession o-- QuestionBank
    QuizSession o-- ScoringStrategy
    QuizSession o-- AnswerSource
    QuizSession o-- QuizView
    QuizSession o-- ResultPresenter
```

### Cum schimbă funcționalitatea proiectului

Builder nu schimbă algoritmul de calcul al rezultatului. Același
`QuizSession.run()` este executat după construcție. Schimbarea funcțională este
în etapa de configurare:

- pot fi create ușor sesiuni diferite pentru modul interactiv și demo;
- o sesiune incompletă nu mai poate fi construită accidental;
- configurația poate fi citită ca o listă clară de pași;
- adăugarea unui nou scenariu nu necesită un constructor lung și greu de
  urmărit.

Fără Builder, o componentă omisă ar produce o eroare mai târziu în execuție.
Cu Builder, problema este detectată imediat la `build()`.

În sensul prezentării, procesul din Director rămâne același. Schimbarea unui
ConcreteBuilder ar permite obținerea altei reprezentări, de exemplu o
configurație serializată a quiz-ului în locul unei sesiuni executabile.

---

## 3. Prototype

### Scopul implementării

În prezentare, Prototype pornește de la instanțe inițializate care pot fi
clonate. Aceste instanțe pot fi păstrate într-o colecție sau într-un cache de
prototipuri. Participanții canonici sunt `Client`, `Prototype` și unul sau mai
multe `ConcretePrototype`.

Întrebările quiz-ului au aceeași structură și uneori aceleași opțiuni. Pattern-ul
Prototype a fost implementat pentru a crea întrebări noi pornind de la un
șablon deja valid, fără repetarea întregului constructor.

Funcția `creational_questions()` este Client. Obiectul
`definition_prototype` este instanța inițializată folosită ca prototip, iar
clasa `Question` îndeplinește atât contractul Prototype, cât și rolul
ConcretePrototype. Python permite această variantă compactă fără o interfață
separată.

### Cum funcționează

1. `definition_prototype` este un obiect `Question` complet și valid.
2. `clone(**changes)` apelează `dataclasses.replace()`.
3. Este creat un obiect `Question` nou, cu valorile prototipului și
   modificările primite.
4. Validarea din `Question.__post_init__()` se aplică și clonei.
5. Prototipul rămâne neschimbat deoarece `Question` este immutable
   (`@dataclass(frozen=True)`).

### Diagramă UML

```mermaid
classDiagram
    class CreationalQuestionsClient {
        <<Client>>
        +create_questions() tuple
    }

    class PrototypeRole {
        <<Prototype>>
        +clone(changes) Prototype
    }

    class Question {
        <<ConcretePrototype>>
        +int id
        +str text
        +tuple options
        +int correct_index
        +Difficulty difficulty
        +clone(changes) Question
    }

    class PrototypeCache {
        <<PrototypeCache>>
        -Question initialized_prototype
        +get_prototype() Question
    }

    PrototypeRole <|.. Question : Clone()
    CreationalQuestionsClient --> PrototypeRole : prototype
    CreationalQuestionsClient o-- PrototypeCache : păstrează temporar
    PrototypeCache o-- Question : instanță inițializată
    Question ..> Question : return copy of self
```

### Cum schimbă funcționalitatea proiectului

Prototype adaugă posibilitatea de a genera rapid familii de întrebări
asemănătoare. Pentru utilizator, quiz-ul conține acum întrebări despre
pattern-urile creaționale. Pentru dezvoltator:

- valorile comune sunt definite o singură dată;
- fiecare clonă este un obiect independent;
- modificarea unei clone nu poate modifica prototipul;
- validarea întrebărilor rămâne centralizată în `Question`;
- pot fi introduse ulterior prototipuri pentru categorii sau dificultăți
  diferite.

Pattern-ul schimbă modul de creare a datelor, nu modul în care sesiunea
afișează sau evaluează o întrebare.

Implementarea actuală folosește un prototip local, nu un registru global. Dacă
proiectul ar avea mai multe categorii mari de întrebări, o colecție de
prototipuri ar putea păstra câte un șablon pentru fiecare categorie, exact ca
în descrierea din prezentare.

---

## 4. Factory Method

### Scopul implementării

În prezentare, Factory Method creează o instanță din mai multe clase derivate
înrudite și este folosit frecvent împreună cu alte pattern-uri creaționale.
Participanții canonici sunt `Creator`, `ConcreteCreator`, `Product` și
`ConcreteProduct`.

Quiz-ul poate folosi întrebările în ordinea declarată sau poate selecta un
subset amestecat. Factory Method elimină necesitatea ca `main.py` să cunoască
detaliile construirii fiecărui tip de `QuestionBank`.

În proiect, `QuestionBankCreator` este Creator,
`FixedQuestionBankCreator` și `ShuffledQuestionBankCreator` sunt
ConcreteCreators, `QuestionBank` este Product, iar cele două bănci concrete
sunt ConcreteProducts. Funcția `build_session()` este clientul care apelează
Factory Method fără să construiască direct produsul.

### Cum funcționează

1. Clasa abstractă `QuestionBankCreator` declară `create_bank()`.
2. `FixedQuestionBankCreator` suprascrie metoda și creează
   `InMemoryQuestionBank`.
3. `ShuffledQuestionBankCreator` suprascrie aceeași metodă și creează
   `ShuffledQuestionBank` peste o bancă sursă.
4. Funcția `build_session()` lucrează numai cu `QuestionBankCreator`.
5. Creatorul concret este ales la configurarea scenariului.

### Diagramă UML

```mermaid
classDiagram
    class BuildSessionClient {
        <<Client>>
        +build_session(creator) QuizSession
    }

    class QuestionBankCreator {
        <<Creator>>
        +create_bank(questions) QuestionBank
        +an_operation() QuestionBank
    }

    class FixedQuestionBankCreator {
        <<ConcreteCreator>>
        +create_bank(questions) QuestionBank
    }

    class ShuffledQuestionBankCreator {
        <<ConcreteCreator>>
        -int size
        -int seed
        +create_bank(questions) QuestionBank
    }

    class QuestionBank {
        <<Product>>
        +get_questions() tuple
    }

    class InMemoryQuestionBank {
        <<ConcreteProduct>>
        +get_questions() tuple
    }

    class ShuffledQuestionBank {
        <<ConcreteProduct>>
        -QuestionBank source
        +get_questions() tuple
    }

    BuildSessionClient --> QuestionBankCreator : folosește Creator
    QuestionBankCreator ..> QuestionBank : FactoryMethod()
    QuestionBankCreator <|-- FixedQuestionBankCreator
    QuestionBankCreator <|-- ShuffledQuestionBankCreator
    QuestionBank <|.. InMemoryQuestionBank
    QuestionBank <|.. ShuffledQuestionBank
    FixedQuestionBankCreator ..> InMemoryQuestionBank : creează
    ShuffledQuestionBankCreator ..> ShuffledQuestionBank : creează
    ShuffledQuestionBank o-- QuestionBank : decorează sursa
```

### Cum schimbă funcționalitatea proiectului

Factory Method produce o schimbare vizibilă în comportamentul quiz-ului:

- `FixedQuestionBankCreator` păstrează toate întrebările în ordinea inițială;
- `ShuffledQuestionBankCreator` schimbă ordinea și poate limita numărul lor;
- un `seed` permite demo-uri aleatorii, dar reproductibile;
- un creator nou poate introduce, de exemplu, întrebări încărcate dintr-un
  fișier, fără modificarea `QuizSession` sau `QuizSessionBuilder`.

Acesta este pattern-ul care schimbă cel mai direct ce întrebări vede
utilizatorul și în ce ordine le vede.

Pattern-ul lucrează împreună cu celelalte două exact cum menționează
prezentarea: primește întrebările create prin Prototype și livrează produsul
pe care Builder îl include în sesiunea finală.

---

## 5. Principiile SOLID implementate în Laboratorul 0

## 5.1 Single Responsibility Principle — SRP

### Scop

Fiecare clasă are o singură responsabilitate și un singur motiv principal de
schimbare. Separarea reduce efectele secundare ale modificărilor.

### Aplicare și efect

- `QuestionBank` selectează întrebările;
- `AnswerSource` citește răspunsurile;
- `ScoringStrategy` calculează punctele;
- `QuizView` afișează progresul;
- `ResultPresenter` afișează rezultatul final;
- `QuizSession` coordonează pașii.

Schimbarea formatului de afișare nu afectează punctarea, iar schimbarea
punctării nu afectează citirea răspunsurilor. Pentru utilizator rezultatul este
același, dar funcționalitățile pot fi modificate și testate independent.

## 5.2 Open/Closed Principle — OCP

### Scop

Clasele centrale trebuie să fie deschise pentru extindere, dar închise pentru
modificare. Comportamente noi sunt adăugate prin clase noi, nu prin ramificații
`if` introduse în `QuizSession`.

### Aplicare și efect

Strategiile `SimpleScoring`, `NegativeMarkingScoring` și
`WeightedByDifficultyScoring` implementează aceeași abstracție. O strategie
nouă poate schimba punctajul fără modificarea algoritmului sesiunii. Același
principiu este folosit pentru bănci și presenters.

## 5.3 Dependency Inversion Principle — DIP

### Scop

Modulul de nivel înalt `QuizSession` nu trebuie să depindă direct de clasele de
consolă sau de o anumită sursă de întrebări. El depinde de abstracții.

### Aplicare și efect

Prin injectarea dependențelor, aceeași sesiune poate rula cu input de la
tastatură sau cu răspunsuri scriptate, cu întrebări fixe sau amestecate și cu
prezentări diferite. Acest lucru permite atât modul interactiv, cât și testele
și demo-urile reproductibile.

### Diagramă UML comună pentru SOLID

```mermaid
classDiagram
    class QuizSession {
        -QuestionBank bank
        -ScoringStrategy scoring
        -AnswerSource answer_source
        -QuizView view
        -ResultPresenter presenter
        +run() QuizResult
    }

    class QuestionBank {
        <<interface>>
        +get_questions() tuple
    }
    class ScoringStrategy {
        <<interface>>
        +score(question, selected_index) float
        +max_points(question) float
    }
    class AnswerSource {
        <<interface>>
        +read_answer(question) int
    }
    class QuizView {
        <<interface>>
        +show_question(question, number, total)
        +show_feedback(answer)
    }
    class ResultPresenter {
        <<interface>>
        +present(result)
    }

    class InMemoryQuestionBank
    class ShuffledQuestionBank
    class SimpleScoring
    class NegativeMarkingScoring
    class WeightedByDifficultyScoring
    class ConsoleAnswerSource
    class ScriptedAnswerSource
    class ConsoleView
    class ConsolePresenter
    class SummaryOnlyPresenter

    QuizSession --> QuestionBank : DIP
    QuizSession --> ScoringStrategy : DIP
    QuizSession --> AnswerSource : DIP
    QuizSession --> QuizView : DIP
    QuizSession --> ResultPresenter : DIP

    QuestionBank <|.. InMemoryQuestionBank
    QuestionBank <|.. ShuffledQuestionBank
    ScoringStrategy <|.. SimpleScoring
    ScoringStrategy <|.. NegativeMarkingScoring
    ScoringStrategy <|.. WeightedByDifficultyScoring
    AnswerSource <|.. ConsoleAnswerSource
    AnswerSource <|.. ScriptedAnswerSource
    QuizView <|.. ConsoleView
    ResultPresenter <|.. ConsolePresenter
    ResultPresenter <|.. SummaryOnlyPresenter
```

Diagrama ilustrează simultan:

- **SRP:** rolurile sunt separate în interfețe și implementări distincte;
- **OCP:** fiecare interfață poate primi implementări noi;
- **DIP:** `QuizSession` depinde de abstracții, nu de clasele concrete.

---

## 6. Rezumatul schimbărilor funcționale

| Element | Problema rezolvată | Schimbare funcțională |
|---|---|---|
| Builder | Construirea unei sesiuni necesită multe obiecte | Permite configurări clare și blochează sesiunile incomplete |
| Prototype | Întrebările similare repetă aceeași configurație | Permite crearea rapidă a unor întrebări noi din șabloane |
| Factory Method | Clientul ar trebui să aleagă politica, nu clasele concrete | Permite quiz fix sau amestecat/limitat prin schimbarea creatorului |
| SRP | O clasă ar controla prea multe responsabilități | Componentele pot fi schimbate și testate separat |
| OCP | Funcții noi ar necesita modificarea sesiunii | Strategii, bănci și presenters noi pot fi adăugate prin extensie |
| DIP | Sesiunea ar fi legată de consolă și implementări concrete | Aceeași logică rulează interactiv, în demo sau în teste |
