from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[3]
BUILD = Path(__file__).resolve().parent
OUTPUT = ROOT / "output" / "pdf" / "lab1_creational_design_patterns_report.pdf"
LOGO = BUILD / "utm-logo.png"

PAGE_WIDTH, PAGE_HEIGHT = A4
LEFT = 2.25 * cm
RIGHT = 2.0 * cm
TOP = 1.8 * cm
BOTTOM = 1.65 * cm


styles = getSampleStyleSheet()
body = ParagraphStyle(
    "Body",
    parent=styles["BodyText"],
    fontName="Helvetica",
    fontSize=10.2,
    leading=13.5,
    alignment=TA_JUSTIFY,
    spaceAfter=6,
)
body_left = ParagraphStyle("BodyLeft", parent=body, alignment=TA_LEFT)
h1 = ParagraphStyle(
    "Heading1",
    parent=styles["Heading1"],
    fontName="Helvetica-Bold",
    fontSize=15.5,
    leading=18,
    spaceBefore=12,
    spaceAfter=10,
    keepWithNext=True,
)
h2 = ParagraphStyle(
    "Heading2",
    parent=styles["Heading2"],
    fontName="Helvetica-Bold",
    fontSize=12.7,
    leading=15.3,
    spaceBefore=10,
    spaceAfter=7,
    keepWithNext=True,
)
h3 = ParagraphStyle(
    "Heading3",
    parent=styles["Heading3"],
    fontName="Helvetica-Bold",
    fontSize=11,
    leading=14,
    spaceBefore=8,
    spaceAfter=5,
    keepWithNext=True,
)
bullet = ParagraphStyle(
    "Bullet",
    parent=body_left,
    leftIndent=16,
    firstLineIndent=-8,
    bulletIndent=4,
    spaceAfter=3,
)
code_style = ParagraphStyle(
    "Code",
    fontName="Courier",
    fontSize=7.6,
    leading=9.4,
    leftIndent=7,
    rightIndent=7,
    spaceBefore=4,
    spaceAfter=7,
    backColor=colors.HexColor("#f3f5f7"),
    borderColor=colors.HexColor("#d9dee3"),
    borderWidth=0.5,
    borderPadding=6,
)
caption = ParagraphStyle(
    "Caption",
    parent=body,
    fontSize=9,
    leading=11,
    alignment=TA_CENTER,
    spaceBefore=4,
    spaceAfter=8,
)
small = ParagraphStyle(
    "Small",
    parent=body_left,
    fontSize=8.8,
    leading=11,
)


def p(text: str, style: ParagraphStyle = body) -> Paragraph:
    return Paragraph(text, style)


def bullets(items: list[str]) -> list[Paragraph]:
    return [Paragraph(item, bullet, bulletText="–") for item in items]


def code(text: str) -> Preformatted:
    return Preformatted(text.strip("\n"), code_style)


def diagram(name: str, title: str, width: float = 15.0 * cm) -> list:
    path = BUILD / name
    image = Image(str(path))
    ratio = image.imageHeight / image.imageWidth
    image.drawWidth = width
    image.drawHeight = width * ratio
    return [image, p(title, caption)]


def header_footer(canvas, doc) -> None:
    canvas.saveState()
    canvas.setFont("Helvetica", 9.5)
    canvas.drawString(
        LEFT,
        PAGE_HEIGHT - 0.9 * cm,
        "Laboratory Work No. 1  Creational Design Patterns",
    )
    canvas.setFont("Helvetica", 9.5)
    canvas.drawCentredString(PAGE_WIDTH / 2, 1.1 * cm, str(doc.page - 1))
    canvas.restoreState()


def cover_page(canvas, doc) -> None:
    canvas.saveState()
    canvas.setFillColor(colors.black)

    def center(text, y, size, bold=False):
        canvas.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        canvas.drawCentredString(PAGE_WIDTH / 2, y, text)

    center("MINISTRY OF EDUCATION, CULTURE AND RESEARCH OF THE", PAGE_HEIGHT - 2.0 * cm, 10.7, True)
    center("REPUBLIC OF MOLDOVA", PAGE_HEIGHT - 2.45 * cm, 10.7, True)
    center("Technical University of Moldova", PAGE_HEIGHT - 3.65 * cm, 14, True)
    center("Faculty of Computers, Informatics and Microelectronics", PAGE_HEIGHT - 4.35 * cm, 11.5)
    center("Department of Software and Automation Engineering", PAGE_HEIGHT - 4.95 * cm, 10.8)

    logo = Image(str(LOGO), width=5.0 * cm, height=2.56 * cm)
    logo.wrapOn(canvas, 5.0 * cm, 2.56 * cm)
    logo.drawOn(canvas, (PAGE_WIDTH - 5.0 * cm) / 2, PAGE_HEIGHT - 8.65 * cm)

    center("Tacu Loredana", PAGE_HEIGHT - 10.1 * cm, 13, True)
    center("FAF-242", PAGE_HEIGHT - 10.85 * cm, 13)

    center("REPORT", PAGE_HEIGHT - 13.7 * cm, 23, True)
    center("Laboratory Work No. 1", PAGE_HEIGHT - 15.0 * cm, 18, True)
    center("Creational Design Patterns", PAGE_HEIGHT - 16.35 * cm, 15)
    center("Project: Quiz Trainer", PAGE_HEIGHT - 17.2 * cm, 13)

    canvas.setFont("Helvetica-Bold", 10.5)
    canvas.drawRightString(PAGE_WIDTH - 2.25 * cm, 7.75 * cm, "Checked by:")
    canvas.setFont("Helvetica", 10.5)
    canvas.drawRightString(PAGE_WIDTH - 2.25 * cm, 7.15 * cm, "Istrati Daniel, PhD")
    canvas.setFont("Helvetica", 9.5)
    canvas.drawRightString(
        PAGE_WIDTH - 2.25 * cm,
        6.6 * cm,
        "Department of Software and Automation Engineering",
    )
    canvas.drawRightString(
        PAGE_WIDTH - 2.25 * cm,
        6.15 * cm,
        "Faculty of Computers, Informatics and Microelectronics",
    )

    center("UTM Chisinau - 2026", 2.8 * cm, 12)
    canvas.restoreState()


def build_story() -> list:
    story: list = []
    story.append(Spacer(1, 1))
    story.append(PageBreak())

    story += [
        p("1 Purpose of the Laboratory Work", h1),
        p(
            "The purpose of this laboratory work is to study creational design patterns and integrate three of them into the Quiz Trainer project developed in Laboratory Work No. 0. The selected patterns are <b>Builder</b>, <b>Prototype</b>, and <b>Factory Method</b>. The work also preserves the previously implemented SOLID architecture.",
        ),
        p("The practical objectives are:"),
        *bullets([
            "identify object-creation responsibilities in the existing application;",
            "implement three creational design patterns using the project abstractions;",
            "demonstrate how the patterns collaborate during one quiz run;",
            "document the canonical participants and their project-specific counterparts;",
            "verify the implementation with automated tests and reproducible demo scenarios.",
        ]),
        p("2 Problem Conditions", h1),
        p(
            "The laboratory requires three creational design patterns from Singleton, Builder, Prototype, Object Pooling, Factory Method, and Abstract Factory. The solution must extend the same Quiz Trainer project rather than replace its original SOLID design.",
        ),
        p(
            "Builder, Prototype, and Factory Method were selected because they solve concrete creation problems already present in the application: assembling a session with several collaborators, deriving similar questions from a configured template, and choosing a question-bank implementation without coupling the client to concrete products.",
        ),
        p("3 Theoretical Background", h1),
        p(
            "Creational design patterns control class instantiation and object construction. Class-creation patterns rely primarily on inheritance, while object-creation patterns rely on delegation. Factory Method is a class-creation pattern. Builder and Prototype are object-creation patterns.",
        ),
    ]

    theory_data = [
        [p("Pattern", small), p("Canonical intent", small), p("Project role", small)],
        [p("Builder", small), p("Separate construction from representation.", small), p("Build and validate QuizSession step by step.", small)],
        [p("Prototype", small), p("Create objects by cloning initialized instances.", small), p("Clone configured Question objects.", small)],
        [p("Factory Method", small), p("Let creators choose a related derived product.", small), p("Choose fixed or shuffled QuestionBank products.", small)],
    ]
    table = Table(theory_data, colWidths=[3.1 * cm, 6.0 * cm, 6.0 * cm], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8eef3")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#163b5c")),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#aeb9c3")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story += [table, Spacer(1, 8)]

    story += [
        p("4 Project Architecture", h1),
        p(
            "Quiz Trainer separates domain data, question selection, scoring, answer input, presentation, and workflow coordination. The creational layer adds <font name='Courier'>builders.py</font> and <font name='Courier'>factories.py</font>, while <font name='Courier'>Question.clone()</font> extends the domain model.",
        ),
        *diagram("solid.png", "Figure 1: QuizSession depends on abstractions introduced by the Lab 0 SOLID design.", 15.3 * cm),
        p("5 Implemented Creational Design Patterns", h1),
        p("5.1 Builder", h2),
        p(
            "Builder separates object construction from representation so that the same construction process can produce different representations. The canonical participants are Director, Builder, ConcreteBuilder, and Product.",
        ),
        p(
            "In the project, <font name='Courier'>build_session()</font> acts as the Director, <font name='Courier'>QuizSessionBuilder</font> combines the Builder and ConcreteBuilder roles, and <font name='Courier'>QuizSession</font> is the Product. The Python implementation does not require a separate abstract Builder while only one product representation exists.",
        ),
        *diagram("builder.png", "Figure 2: Builder participants mapped to Quiz Trainer.", 14.8 * cm),
    ]

    story += [
        p("Builder implementation", h3),
        code(
            """session = (
    QuizSessionBuilder()
    .with_bank(bank)
    .with_scoring(SimpleScoring())
    .with_answer_source(ScriptedAnswerSource(answers))
    .with_view(ConsoleView())
    .with_presenter(ConsolePresenter())
    .build()
)"""
        ),
        p(
            "Every <font name='Courier'>with_*</font> method stores one collaborator and returns the same builder, producing a fluent API. The <font name='Courier'>build()</font> method collects missing components and raises <font name='Courier'>ValueError</font> before an invalid session can be created. Once validation succeeds, it passes the five collaborators to the <font name='Courier'>QuizSession</font> constructor.",
        ),
        p("Functional effect", h3),
        *bullets([
            "interactive and scripted sessions use the same construction process;",
            "incomplete configurations fail immediately at build time;",
            "each scenario clearly identifies the selected collaborators;",
            "future representations can be introduced through another ConcreteBuilder.",
        ]),
        p("5.2 Prototype", h2),
        p(
            "Prototype creates objects from initialized instances intended for cloning. A collection or cache may retain reusable prototypes. The canonical participants are Client, Prototype, and ConcretePrototype.",
        ),
        p(
            "The function <font name='Courier'>creational_questions()</font> is the Client. The frozen dataclass <font name='Courier'>Question</font> supplies the Prototype contract and ConcretePrototype implementation. The local object <font name='Courier'>definition_prototype</font> is the initialized prototype.",
        ),
        *diagram("prototype.png", "Figure 3: Prototype participants mapped to Question cloning.", 14.5 * cm),
    ]

    story += [
        p("Prototype implementation", h3),
        code(
            """def clone(self, **changes: object) -> Question:
    return replace(self, **changes)

definition_prototype.clone(
    id=102,
    text="Which pattern creates objects by cloning a Prototype?",
    correct_index=1,
)"""
        ),
        p(
            "The clone inherits common options and difficulty from the prototype while replacing its identity, text, and correct answer. <font name='Courier'>dataclasses.replace()</font> creates a separate instance and triggers the same <font name='Courier'>Question.__post_init__()</font> validation. Because <font name='Courier'>Question</font> is frozen, cloning cannot modify the original object.",
        ),
        p("Functional effect", h3),
        *bullets([
            "shared question configuration is declared once;",
            "each clone remains independent and immutable;",
            "the Lab 1 question set can be extended without repeating full constructors;",
            "the quiz engine processes clones exactly like directly constructed questions.",
        ]),
        p("5.3 Factory Method", h2),
        p(
            "Factory Method creates one instance from several related derived classes and is commonly used with other creational patterns. Its canonical participants are Creator, ConcreteCreator, Product, and ConcreteProduct.",
        ),
        p(
            "<font name='Courier'>QuestionBankCreator</font> is the Creator. <font name='Courier'>FixedQuestionBankCreator</font> and <font name='Courier'>ShuffledQuestionBankCreator</font> are ConcreteCreators. <font name='Courier'>QuestionBank</font> is the Product abstraction, implemented by the fixed and shuffled ConcreteProducts.",
        ),
        *diagram("factory.png", "Figure 4: Factory Method participants mapped to question-bank creation.", 15.5 * cm),
    ]

    story += [
        p("Factory Method implementation", h3),
        code(
            """class QuestionBankCreator(ABC):
    @abstractmethod
    def create_bank(self, questions) -> QuestionBank:
        ...

class FixedQuestionBankCreator(QuestionBankCreator):
    def create_bank(self, questions) -> QuestionBank:
        return InMemoryQuestionBank(questions)

class ShuffledQuestionBankCreator(QuestionBankCreator):
    def create_bank(self, questions) -> QuestionBank:
        source = InMemoryQuestionBank(questions)
        return ShuffledQuestionBank(
            source, size=self._size, seed=self._seed
        )"""
        ),
        p(
            "The client invokes one method, <font name='Courier'>create_bank()</font>, while the concrete creator selects the actual bank. The fixed creator preserves declaration order. The shuffled creator changes order, optionally limits the number of questions, and accepts a seed for reproducible runs.",
        ),
        p("Functional effect", h3),
        *bullets([
            "the fixed mode asks every question in declaration order;",
            "the shuffled mode changes order and can select a smaller quiz;",
            "a seed keeps demonstration and test output reproducible;",
            "new storage products can be added without changing QuizSession.",
        ]),
        p("6 Combined Runtime Flow", h1),
        p(
            "The third demo scenario shows all three patterns in one execution. Prototype first creates six Question objects. Factory Method creates a ShuffledQuestionBank limited to four items with seed 7. Builder then combines that bank with weighted scoring, scripted answers, ConsoleView, and SummaryOnlyPresenter.",
        ),
        code(
            """session = build_session(
    creator=ShuffledQuestionBankCreator(size=4, seed=7),
    scoring=WeightedByDifficultyScoring(),
    answer_source=ScriptedAnswerSource((2, 0, 0, 1)),
    presenter=SummaryOnlyPresenter(),
)
session.run()"""
        ),
        p(
            "The resulting question order is 105, 101, 106, and 104. Weighted scoring awards 3, 1, 3, and 2 points, producing 9.0 out of 9.0. The creation mechanism changes, but <font name='Courier'>QuizSession.run()</font> remains unchanged.",
        ),
        p("7 SOLID Principles Preserved from Laboratory Work No. 0", h1),
        p("7.1 Single Responsibility Principle", h2),
        p(
            "Question selection, answer input, scoring, live presentation, result presentation, and workflow coordination remain separate responsibilities. A change to result formatting does not modify scoring or session orchestration.",
        ),
        p("7.2 Open/Closed Principle", h2),
        p(
            "New scoring strategies, banks, creators, answer sources, or presenters can be introduced through new implementations. QuizSession contains no type checks for concrete collaborators.",
        ),
        p("7.3 Dependency Inversion Principle", h2),
        p(
            "QuizSession depends on QuestionBank, ScoringStrategy, AnswerSource, QuizView, and ResultPresenter abstractions. The composition root and Builder select concrete implementations and inject them into the high-level workflow.",
        ),
        p("8 Verification", h1),
        p("The automated suite verifies the following observable behavior:"),
        *bullets([
            "a clone can change selected fields without modifying its prototype;",
            "the fixed creator preserves question order;",
            "the shuffled creator produces a seeded limited bank;",
            "the Builder creates a runnable session;",
            "the Builder rejects incomplete configurations;",
            "the command-line demo runs the creational-pattern question set.",
        ]),
        code("python3 -m unittest discover -s tests_creational -v\npython3 main.py demo"),
        p("9 Conclusions", h1),
        p(
            "The laboratory integrates three creational patterns into an existing project without replacing its SOLID design. Builder controls and validates the construction of a complex session. Prototype derives independent questions from a configured instance. Factory Method chooses a question-bank product through a common creator interface.",
        ),
        p(
            "The three patterns form one coherent pipeline: Prototype creates the domain objects, Factory Method selects their container and ordering policy, and Builder assembles the final executable session. This separation keeps the quiz workflow stable while allowing creation policies to evolve independently.",
        ),
        p("References", h1),
        p("1. Gamma, E., Helm, R., Johnson, R., Vlissides, J. <i>Design Patterns: Elements of Reusable Object-Oriented Software</i>. Addison-Wesley, 1994."),
        p("2. TMPS course materials, <i>Creational Design Patterns</i>, Technical University of Moldova."),
        p("3. Python documentation: dataclasses, abstract base classes, and type annotations."),
    ]
    return story


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        leftMargin=LEFT,
        rightMargin=RIGHT,
        topMargin=TOP,
        bottomMargin=BOTTOM,
        title="Laboratory Work No. 1 - Creational Design Patterns",
        author="Tacu Loredana",
    )
    doc.build(build_story(), onFirstPage=cover_page, onLaterPages=header_footer)
    print(OUTPUT)


if __name__ == "__main__":
    main()
