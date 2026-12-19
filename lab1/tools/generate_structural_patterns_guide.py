"""Create a comprehensive Structural Design Patterns learning guide PDF."""

from __future__ import annotations

import subprocess
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    HRFlowable,
    Image,
    KeepTogether,
    CondPageBreak,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "tmp" / "pdfs" / "structural-patterns-guide"
OUTPUT = ROOT / "output" / "pdf" / "structural_design_patterns_learning_guide.pdf"
LOGO = ROOT / "docs" / "assets" / "utm-logo.png"

NAVY = colors.HexColor("#111827")
BLUE = colors.HexColor("#006A9E")
PALE = colors.HexColor("#EDF5FA")
PALE_GREEN = colors.HexColor("#EAF7F0")
PALE_ORANGE = colors.HexColor("#FFF4E5")
LINE = colors.HexColor("#A8BDD1")
MUTED = colors.HexColor("#526171")
CODE_BG = colors.HexColor("#F7F9FC")
WHITE = colors.white


def source_lines(path: Path, first: int, last: int) -> str:
    lines = path.read_text(encoding="utf-8").splitlines()
    return "\n".join(lines[first - 1 : last])


def render_diagram(name: str, dot_source: str) -> Path:
    BUILD.mkdir(parents=True, exist_ok=True)
    dot_path = BUILD / f"{name}.dot"
    png_path = BUILD / f"{name}.png"
    dot_path.write_text(dot_source, encoding="utf-8")
    subprocess.run(
        ["dot", "-Tpng", "-Gdpi=180", str(dot_path), "-o", str(png_path)],
        check=True,
    )
    return png_path


def diagram_sources() -> dict[str, str]:
    common = 'node [shape=record, style="rounded,filled", fillcolor="#F8FAFC", color="#8FA9C2", fontname="Arial", fontsize=10]; edge [color="#176A96", fontname="Arial", fontsize=9];'
    return {
        "overview": f'''digraph G {{ rankdir=LR; bgcolor="transparent"; {common}
          client [label="Client", shape=box, fillcolor="#EDF5FA"];
          facade [label="Facade", fillcolor="#DDF0FA"];
          proxy [label="Proxy", fillcolor="#EAF7F0"];
          session [label="QuizSession"];
          limit [label="Limit Decorator", fillcolor="#FFF4E5"];
          shuffle [label="Shuffle Decorator", fillcolor="#FFF4E5"];
          bank [label="Base QuestionBank"];
          client -> facade -> proxy -> session -> limit -> shuffle -> bank;
        }}''',
        "adapter": f'''digraph G {{ rankdir=LR; bgcolor="transparent"; {common}
          client [label="Client", shape=box]; target [label="{{Target|+ request()}}", fillcolor="#EDF5FA"];
          adapter [label="{{Adapter|- adaptee|+ request()}}", fillcolor="#FFF4E5"];
          adaptee [label="{{Adaptee|+ specific_request()}}"];
          client -> target; adapter -> target [arrowhead=empty, label="implements"];
          adapter -> adaptee [label="translates"];
        }}''',
        "bridge": f'''digraph G {{ rankdir=LR; bgcolor="transparent"; {common}
          abstraction [label="{{Abstraction|- implementor|+ operation()}}", fillcolor="#EDF5FA"];
          refined [label="RefinedAbstraction"];
          implementor [label="{{Implementor|+ operation_impl()}}", fillcolor="#EAF7F0"];
          concrete [label="ConcreteImplementor"];
          refined -> abstraction [arrowhead=empty]; abstraction -> implementor [label="delegates"];
          concrete -> implementor [arrowhead=empty];
        }}''',
        "composite": f'''digraph G {{ rankdir=TB; bgcolor="transparent"; {common}
          component [label="{{Component|+ operation()}}", fillcolor="#EDF5FA"];
          leaf [label="{{Leaf|+ operation()}}"];
          composite [label="{{Composite|- children|+ add()|+ operation()}}", fillcolor="#FFF4E5"];
          leaf -> component [arrowhead=empty]; composite -> component [arrowhead=empty];
          composite -> component [dir=both, arrowtail=diamond, arrowhead=none, label="children"];
        }}''',
        "decorator": f'''digraph G {{ rankdir=TB; bgcolor="transparent"; {common}
          bank [label="{{QuestionBank|+ get_questions()}}", fillcolor="#EDF5FA"];
          memory [label="InMemoryQuestionBank"];
          decorator [label="{{QuestionBankDecorator|- source: QuestionBank|+ get_questions()}}", fillcolor="#FFF4E5"];
          shuffle [label="ShuffledQuestionBank"];
          limit [label="LimitedQuestionBank"];
          memory -> bank [arrowhead=empty]; decorator -> bank [arrowhead=empty];
          shuffle -> decorator [arrowhead=empty]; limit -> decorator [arrowhead=empty];
          decorator -> bank [dir=both, arrowtail=odiamond, arrowhead=none, label="wraps"];
        }}''',
        "facade": f'''digraph G {{ rankdir=LR; bgcolor="transparent"; {common}
          client [label="Client", shape=box]; facade [label="{{QuizApplicationFacade|+ run_quiz(role)}}", fillcolor="#DDF0FA"];
          factory [label="QuestionBankCreator"]; transform [label="Bank transformations"];
          builder [label="QuizSessionBuilder"]; proxy [label="AuthorizedQuizProxy"];
          client -> facade; facade -> factory [label="creates"]; facade -> transform [label="decorates"];
          facade -> builder [label="assembles"]; facade -> proxy [label="protects"];
        }}''',
        "flyweight": f'''digraph G {{ rankdir=LR; bgcolor="transparent"; {common}
          client [label="Client", shape=box]; factory [label="{{FlyweightFactory|- cache|+ get(key)}}", fillcolor="#EDF5FA"];
          shared [label="{{Flyweight|intrinsic state|+ operation(extrinsic)}}", fillcolor="#EAF7F0"];
          context [label="{{Context|extrinsic state}}"];
          client -> factory; factory -> shared [label="reuses"];
          context -> shared [label="supplies extrinsic state"];
        }}''',
        "proxy": f'''digraph G {{ rankdir=LR; bgcolor="transparent"; {common}
          runner [label="{{QuizRunner|+ run()}}", fillcolor="#EDF5FA"];
          session [label="QuizSession"]; proxy [label="{{AuthorizedQuizProxy|- subject|- policy|- role|+ run()}}", fillcolor="#EAF7F0"];
          policy [label="{{AccessPolicy|+ allows(role)}}"];
          session -> runner [arrowhead=empty]; proxy -> runner [arrowhead=empty];
          proxy -> session [label="delegates if allowed"]; proxy -> policy [label="checks"];
        }}''',
    }


def build_styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle("Title", parent=base["Title"], fontName="Helvetica-Bold", fontSize=27, leading=31, textColor=NAVY, alignment=TA_CENTER, spaceAfter=10),
        "subtitle": ParagraphStyle("Subtitle", parent=base["Normal"], fontName="Helvetica", fontSize=15, leading=19, textColor=BLUE, alignment=TA_CENTER),
        "h1": ParagraphStyle("H1", parent=base["Heading1"], fontName="Helvetica-Bold", fontSize=20, leading=24, textColor=NAVY, spaceBefore=8, spaceAfter=9),
        "h2": ParagraphStyle("H2", parent=base["Heading2"], fontName="Helvetica-Bold", fontSize=14, leading=17, textColor=BLUE, spaceBefore=7, spaceAfter=5),
        "h3": ParagraphStyle("H3", parent=base["Heading3"], fontName="Helvetica-Bold", fontSize=11.5, leading=14, textColor=NAVY, spaceBefore=6, spaceAfter=3),
        "body": ParagraphStyle("Body", parent=base["BodyText"], fontName="Helvetica", fontSize=10.2, leading=14.3, textColor=NAVY, spaceAfter=6),
        "small": ParagraphStyle("Small", parent=base["BodyText"], fontName="Helvetica", fontSize=8.5, leading=11.2, textColor=MUTED),
        "caption": ParagraphStyle("Caption", parent=base["BodyText"], fontName="Helvetica", fontSize=8.5, leading=11, textColor=MUTED, alignment=TA_CENTER, spaceBefore=3, spaceAfter=6),
        "callout": ParagraphStyle("Callout", parent=base["BodyText"], fontName="Helvetica", fontSize=9.6, leading=13.2, textColor=NAVY),
        "code": ParagraphStyle("Code", parent=base["Code"], fontName="Courier", fontSize=6.9, leading=8.7, textColor=colors.HexColor("#48566A")),
        "cover": ParagraphStyle("Cover", parent=base["BodyText"], fontName="Helvetica", fontSize=12, leading=16, textColor=NAVY, alignment=TA_CENTER),
    }


def p(text: str, styles, style: str = "body") -> Paragraph:
    return Paragraph(text, styles[style])


def callout(title: str, text: str, styles, color=PALE) -> Table:
    box = Table([[p(f"<b>{title}</b> {text}", styles, "callout")]], colWidths=[16.6 * cm])
    box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), color),
        ("BOX", (0, 0), (-1, -1), 0.5, LINE),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return box


def info_table(rows, widths, styles, header=True, font_size=8.7) -> Table:
    normalized = []
    for row_index, row in enumerate(rows):
        normalized.append([
            value if hasattr(value, "wrap") else Paragraph(str(value), ParagraphStyle(
                f"cell-{row_index}", parent=styles["small"], fontSize=font_size,
                leading=font_size + 2.6, textColor=NAVY,
                fontName="Helvetica-Bold" if header and row_index == 0 else "Helvetica",
            ))
            for value in row
        ])
    table = Table(normalized, colWidths=widths, repeatRows=1 if header else 0)
    commands = [
        ("GRID", (0, 0), (-1, -1), 0.45, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    if header:
        commands.append(("BACKGROUND", (0, 0), (-1, 0), PALE))
    table.setStyle(TableStyle(commands))
    return table


def code_block(code: str, caption: str, styles) -> KeepTogether:
    code_table = Table([[Preformatted(code.rstrip(), styles["code"])]], colWidths=[16.6 * cm])
    code_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CODE_BG),
        ("BOX", (0, 0), (-1, -1), 0.5, LINE),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return KeepTogether([code_table, p(f"<b>Code:</b> {caption}", styles, "caption")])


def figure(path: Path, caption: str, styles, width=15.8 * cm, height=6.4 * cm) -> KeepTogether:
    image = Image(str(path), width=width, height=height, kind="proportional")
    image.hAlign = "CENTER"
    return KeepTogether([image, p(caption, styles, "caption")])


def bullets(items: list[str], styles) -> list:
    result = []
    for item in items:
        result.append(Table([[p("<b>•</b>", styles), p(item, styles)]], colWidths=[0.45 * cm, 16.1 * cm], style=[("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return result


def section_title(number: str, title: str, styles) -> Paragraph:
    return p(f"{number}  {title}", styles, "h1")


def pattern_intro(number: str, title: str, intent: str, styles, diagram: Path) -> list:
    return [
        CondPageBreak(16 * cm),
        section_title(number, title, styles),
        callout("Intent.", intent, styles),
        Spacer(1, 7),
        figure(diagram, f"Figure: Core {title} structure.", styles),
    ]


def header_footer(canvas, doc):
    if doc.page == 1:
        return
    canvas.saveState()
    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(0.4)
    canvas.line(1.85 * cm, A4[1] - 1.22 * cm, A4[0] - 1.85 * cm, A4[1] - 1.22 * cm)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(1.85 * cm, A4[1] - 0.92 * cm, "Structural Design Patterns - Quiz Trainer Learning Guide")
    canvas.drawRightString(A4[0] - 1.85 * cm, 0.8 * cm, str(doc.page - 1))
    canvas.restoreState()


def build_pdf() -> None:
    BUILD.mkdir(parents=True, exist_ok=True)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    styles = build_styles()
    diagrams = {name: render_diagram(name, source) for name, source in diagram_sources().items()}

    doc = SimpleDocTemplate(
        str(OUTPUT), pagesize=A4, rightMargin=1.85 * cm, leftMargin=1.85 * cm,
        topMargin=1.65 * cm, bottomMargin=1.35 * cm,
        title="Structural Design Patterns Learning Guide",
        author="Tacu Loredana",
        subject="All seven GoF structural patterns and their application in Quiz Trainer",
    )
    story = []

    # Cover
    story.extend([
        Spacer(1, 1.0 * cm),
        p("TECHNICAL UNIVERSITY OF MOLDOVA", styles, "cover"),
        p("Faculty of Computers, Informatics and Microelectronics", styles, "cover"),
        Spacer(1, 0.65 * cm),
        Image(str(LOGO), width=5.2 * cm, height=2.65 * cm, kind="proportional", hAlign="CENTER"),
        Spacer(1, 1.0 * cm),
        p("STRUCTURAL DESIGN PATTERNS", styles, "title"),
        p("A practical learning guide using your Quiz Trainer project", styles, "subtitle"),
        Spacer(1, 0.8 * cm),
        callout("What this guide gives you.", "All seven GoF structural patterns, Python examples, comparison rules, common mistakes, exercises, and an exact map of Decorator, Proxy, and Facade in your code.", styles),
        Spacer(1, 2.2 * cm),
        p("Prepared for Tacu Loredana - FAF-242", styles, "cover"),
        p("Laboratory Work No. 2 companion guide", styles, "cover"),
        Spacer(1, 2.0 * cm),
        p("UTM Chisinau - 2026", styles, "cover"),
    ])

    story.extend([
        PageBreak(),
        section_title("1", "What structural patterns are", styles),
        p("Structural design patterns explain how classes and objects are connected to form larger structures. Their goal is not to create objects - that is the job of creational patterns - and not primarily to organize algorithms - that is the job of behavioral patterns. Structural patterns make relationships flexible so that one part can change without forcing a rewrite of the whole application.", styles),
        figure(diagrams["overview"], "Your implemented Lab 2 path: Facade -> Proxy -> QuizSession -> Decorators -> base bank.", styles, height=4.4 * cm),
        p("There are seven classic GoF structural patterns:", styles, "h2"),
        info_table([
            ["Pattern", "One-sentence purpose", "Implemented in Quiz Trainer?"],
            ["Adapter", "Convert one interface into another expected by a client.", "No - learning example only"],
            ["Bridge", "Separate an abstraction from its implementation so both vary independently.", "No - learning example only"],
            ["Composite", "Treat individual objects and object groups through one interface.", "No - learning example only"],
            ["Decorator", "Add stackable behavior while preserving an object's interface.", "Yes - question-bank transformations"],
            ["Facade", "Expose one simple entry point over a complex subsystem.", "Yes - quiz construction and execution"],
            ["Flyweight", "Share intrinsic state to reduce the memory cost of many similar objects.", "No - learning example only"],
            ["Proxy", "Control access to another object through the same interface.", "Yes - role authorization"],
        ], [2.2 * cm, 9.2 * cm, 5.2 * cm], styles),
        Spacer(1, 8),
        callout("Your Lab 2 in one sentence.", "The client calls a Facade; the Facade constructs a decorated QuestionBank and a QuizSession; a protection Proxy authorizes the call before execution.", styles, PALE_GREEN),
        p("Learning roadmap", styles, "h2"),
        p("Read Adapter, Bridge, Composite, and Flyweight to understand the full family. Spend extra time on Decorator, Facade, and Proxy because those are the patterns you can defend directly from your repository. Finish with the comparison matrix, code map, and exercises.", styles),
    ])

    # Adapter
    story.extend(pattern_intro("2", "Adapter", "Convert the interface of an existing class into the interface a client expects.", styles, diagrams["adapter"]))
    story.extend([
        p("The problem", styles, "h2"),
        p("You have a useful class, library, or external API, but its method names or data shape do not match your application's abstraction. Changing every client would create coupling, and changing third-party code may be impossible.", styles),
        p("Roles", styles, "h2"),
        info_table([
            ["Role", "Meaning"], ["Target", "Interface expected by your application"],
            ["Adaptee", "Existing incompatible class"], ["Adapter", "Implements Target and translates calls to Adaptee"],
            ["Client", "Depends only on Target"],
        ], [4 * cm, 12.6 * cm], styles),
        code_block('''class AnswerSource(ABC):
    @abstractmethod
    def read_answer(self, question) -> int: ...

class WebForm:
    def selected_option(self) -> str:
        return "c"

class WebFormAnswerAdapter(AnswerSource):
    def __init__(self, form: WebForm):
        self._form = form

    def read_answer(self, question) -> int:
        letter = self._form.selected_option().lower()
        return ord(letter) - ord("a")''', "A possible Quiz Trainer adapter for an incompatible web form.", styles),
        p("When to use it", styles, "h2"),
    ])
    story.extend(bullets([
        "Integrating legacy code or a third-party SDK without leaking its API into your domain.",
        "Reusing a class whose behavior is correct but whose interface is wrong.",
        "Keeping the rest of the application dependent on your own stable abstraction.",
    ], styles))
    story.extend([
        p("Do not confuse it with", styles, "h2"),
        p("Decorator preserves the interface and adds behavior. Adapter changes the interface. Facade creates a simpler interface for a whole subsystem, while Adapter normally translates one existing interface into another.", styles),
        callout("Quiz Trainer status.", "Adapter is not implemented in Lab 2. The example above shows where it could fit if a new input system did not implement AnswerSource.", styles, PALE_ORANGE),
    ])

    # Bridge
    story.extend(pattern_intro("3", "Bridge", "Split an abstraction from the implementation hierarchy so the two dimensions can evolve independently.", styles, diagrams["bridge"]))
    story.extend([
        p("The problem", styles, "h2"),
        p("Inheritance becomes difficult when a concept varies in two independent dimensions. For example, if reports vary by format and delivery channel, subclasses such as DetailedEmailReport, DetailedFileReport, SummaryEmailReport, and SummaryFileReport multiply quickly.", styles),
        p("Bridge solution", styles, "h2"),
        p("Put one dimension in the Abstraction hierarchy and the other in the Implementor hierarchy. The abstraction stores an implementor object and delegates platform-specific work to it. Composition replaces a Cartesian product of subclasses.", styles),
        code_block('''class OutputPort(ABC):
    @abstractmethod
    def write(self, text: str) -> None: ...

class ConsolePort(OutputPort):
    def write(self, text: str) -> None:
        print(text)

class QuizReport:
    def __init__(self, output: OutputPort):
        self._output = output

    def publish(self, result) -> None:
        self._output.write(self.format(result))

class SummaryReport(QuizReport):
    def format(self, result) -> str:
        return f"Score: {result.percentage:.1f}%"''', "A report abstraction bridged to an output implementation.", styles),
        p("Recognition rule", styles, "h2"),
        callout("Ask this question.", "Do I have two independent dimensions that would otherwise create many combined subclasses? If yes, Bridge is a strong candidate.", styles),
        p("Bridge vs Strategy", styles, "h2"),
        p("Both use composition. Strategy usually swaps an algorithm for one responsibility. Bridge is an architectural split between two class hierarchies that are expected to evolve independently.", styles),
        callout("Quiz Trainer status.", "Bridge is not part of Lab 2. Your existing view/presenter abstractions use composition, but the submitted implementation does not define an explicit Abstraction-Implementor pair as a Bridge pattern.", styles, PALE_ORANGE),
    ])

    # Composite
    story.extend(pattern_intro("4", "Composite", "Compose objects into tree structures and treat a leaf and a group through the same component interface.", styles, diagrams["composite"]))
    story.extend([
        p("The problem", styles, "h2"),
        p("Clients often need to process individual items and groups of items uniformly. Without Composite, the client repeatedly asks whether an object is a single item or a container and duplicates traversal logic.", styles),
        p("Roles", styles, "h2"),
        info_table([
            ["Role", "Responsibility"], ["Component", "Common operation for leaves and composites"],
            ["Leaf", "Performs the real operation and has no children"],
            ["Composite", "Stores Components and combines child results"],
            ["Client", "Uses Component without branching on leaf/group type"],
        ], [4 * cm, 12.6 * cm], styles),
        code_block('''class QuizNode(ABC):
    @abstractmethod
    def question_count(self) -> int: ...

class QuestionLeaf(QuizNode):
    def question_count(self) -> int:
        return 1

class QuizSection(QuizNode):
    def __init__(self, children: list[QuizNode]):
        self._children = children

    def question_count(self) -> int:
        return sum(child.question_count()
                   for child in self._children)''', "A possible quiz tree where questions and sections are treated uniformly.", styles),
        p("When it works well", styles, "h2"),
    ])
    story.extend(bullets([
        "Menus and menu groups, files and folders, GUI components, organization trees, or quiz sections.",
        "Recursive operations such as total size, rendering, searching, validation, or scoring.",
        "Clients should not care whether they received one object or a group.",
    ], styles))
    story.extend([
        p("Trade-off", styles, "h2"),
        p("A very general Component interface can make it hard to restrict which child types a Composite accepts. Keep the common interface focused on operations that are genuinely meaningful for both leaves and groups.", styles),
        callout("Quiz Trainer status.", "Composite is not implemented in Lab 2 because the current quiz is a flat tuple of questions, not a recursive tree of sections and questions.", styles, PALE_ORANGE),
    ])

    # Decorator deep dive
    story.extend(pattern_intro("5", "Decorator - implemented", "Add responsibilities to an object dynamically by wrapping it with another object that keeps the same interface.", styles, diagrams["decorator"]))
    story.extend([
        p("Why it fits your project", styles, "h2"),
        p("A question bank may be shuffled, limited, filtered, cached, or logged. Creating a subclass for every combination would produce names such as ShuffledLimitedFilteredQuestionBank. Decorator lets each responsibility stay in one class and lets runtime configuration choose the order.", styles),
        info_table([
            ["GoF role", "Your class", "Location"],
            ["Component", "QuestionBank", "quiz_trainer/question_banks.py:16"],
            ["Concrete Component", "InMemoryQuestionBank", "question_banks.py:24"],
            ["Base Decorator", "QuestionBankDecorator", "question_banks.py:36"],
            ["Concrete Decorator", "ShuffledQuestionBank", "question_banks.py:46"],
            ["Concrete Decorator", "LimitedQuestionBank", "question_banks.py:76"],
        ], [3.5 * cm, 5.3 * cm, 7.8 * cm], styles),
        p("Actual project code", styles, "h2"),
        code_block(source_lines(ROOT / "quiz_trainer/question_banks.py", 36, 43) + "\n\n" + source_lines(ROOT / "quiz_trainer/question_banks.py", 76, 86), "The base Decorator forwards to another QuestionBank; the limit decorator adds one responsibility.", styles),
        p("How the stack executes", styles, "h2"),
        callout("Configured stack.", "LimitedQuestionBank(ShuffledQuestionBank(InMemoryQuestionBank(...)))", styles, PALE_GREEN),
        p("The session calls get_questions() on the outer limit decorator. That decorator calls the shuffle decorator, which calls the base bank. Results then return outward: base questions -> shuffled tuple -> limited tuple. Changing the wrapper order changes behavior without changing any class.", styles),
        p("Why this is real Decorator", styles, "h2"),
    ])
    story.extend(bullets([
        "The wrapper and wrapped object share the QuestionBank abstraction.",
        "The decorator stores a QuestionBank, not a concrete InMemoryQuestionBank.",
        "Decorators are stackable and substitutable wherever QuestionBank is expected.",
        "The original component is not modified.",
    ], styles))
    story.extend([
        p("Tests that prove it", styles, "h2"),
        p("<b>tests_structural/test_decorator.py</b> checks seeded order, reverse stacking, an oversized limit, and invalid input. These are behavioral tests: they prove composition, not merely that class names exist.", styles),
        callout("Common mistake.", "A helper that transforms a list but does not implement QuestionBank is not a Decorator. The shared interface and wrapped component are essential.", styles, PALE_ORANGE),
    ])

    # Facade
    story.extend(pattern_intro("6", "Facade - implemented", "Provide one simple application-level interface over a subsystem containing many collaborating classes.", styles, diagrams["facade"]))
    story.extend([
        p("Why it fits your project", styles, "h2"),
        p("Before the Facade, a client would need to know how to create a bank, apply transformations in order, configure scoring and input/output collaborators, use the Builder, construct an access Proxy, and finally execute the session. Those details form a subsystem that should not be repeated by every client.", styles),
        info_table([
            ["Facade role", "Your implementation"],
            ["Facade", "QuizApplicationFacade - quiz_trainer/facade.py:50"],
            ["Simple operation", "run_quiz(role) - facade.py:73"],
            ["Subsystems", "QuestionBankCreator, transformations, QuizSessionBuilder, AuthorizedQuizProxy"],
            ["Extension point", "QuestionBankTransformation - facade.py:22"],
        ], [4.2 * cm, 12.4 * cm], styles),
        p("Actual project code", styles, "h2"),
        code_block(source_lines(ROOT / "quiz_trainer/facade.py", 73, 93), "The Facade creates, decorates, assembles, protects, and executes the quiz through one method.", styles),
        p("What the Facade should and should not do", styles, "h2"),
    ])
    story.extend(bullets([
        "It should coordinate subsystem objects and expose a use-case-oriented entry point.",
        "It should not calculate scores, read answers, or format results; those remain domain responsibilities.",
        "It should accept abstractions so tests can inject fakes and future features can add implementations.",
        "Advanced clients may still use subsystem classes directly when they need lower-level control.",
    ], styles))
    story.extend([
        p("Tests that prove it", styles, "h2"),
        p("<b>tests_structural/test_facade.py</b> proves the final decorated order and result propagation. It also proves that denied access happens before result presentation. <b>test_integration.py</b> proves all three structural patterns cooperate in one execution path.", styles),
        callout("Common mistake.", "A God Object contains all business logic. A Facade stays thin and delegates real work to focused subsystem classes.", styles, PALE_ORANGE),
    ])

    # Flyweight
    story.extend(pattern_intro("7", "Flyweight", "Share reusable intrinsic state among many logical objects while keeping context-specific extrinsic state outside.", styles, diagrams["flyweight"]))
    story.extend([
        p("The problem", styles, "h2"),
        p("An application may create thousands or millions of similar objects. If every object duplicates the same immutable data, memory use grows unnecessarily. Flyweight stores shared intrinsic state once and receives varying extrinsic state when an operation runs.", styles),
        info_table([
            ["State type", "Meaning", "Quiz example"],
            ["Intrinsic", "Stable and shareable", "Question wording, answer options, correct index"],
            ["Extrinsic", "Varies by context", "Attempt number, selected answer, points awarded"],
        ], [3.0 * cm, 6.4 * cm, 7.2 * cm], styles),
        code_block('''@dataclass(frozen=True)
class QuestionTemplate:
    text: str
    options: tuple[str, ...]
    correct_index: int

class QuestionTemplateFactory:
    def __init__(self):
        self._cache = {}

    def get(self, key, create):
        if key not in self._cache:
            self._cache[key] = create()
        return self._cache[key]

@dataclass
class Attempt:
    template: QuestionTemplate   # shared
    selected_index: int          # extrinsic''', "A possible split between shared question definitions and per-attempt state.", styles),
        p("Use it only with evidence", styles, "h2"),
        p("Flyweight adds indirection and state separation. Use it when profiling shows that a very large number of similar objects consumes significant memory. It is unnecessary for the small in-memory question collection in the current laboratory.", styles),
        callout("Quiz Trainer status.", "Flyweight is not implemented in Lab 2. The immutable Question objects are reusable, but there is no Flyweight factory or explicit intrinsic/extrinsic state split.", styles, PALE_ORANGE),
    ])

    # Proxy
    story.extend(pattern_intro("8", "Proxy - implemented", "Place a stand-in in front of a real subject to control access while preserving the same interface.", styles, diagrams["proxy"]))
    story.extend([
        p("Why it fits your project", styles, "h2"),
        p("A guest must not start a protected quiz. Putting authorization inside QuizSession would mix access policy with quiz execution. A protection Proxy checks the role first and delegates only when access is allowed.", styles),
        info_table([
            ["GoF role", "Your class", "Location"],
            ["Subject", "QuizRunner", "quiz_trainer/session.py:14"],
            ["Real Subject", "QuizSession", "session.py:22"],
            ["Proxy", "AuthorizedQuizProxy", "quiz_trainer/access.py:30"],
            ["Policy collaborator", "AccessPolicy / RoleAccessPolicy", "access.py:12 / 20"],
        ], [3.4 * cm, 5.2 * cm, 8.0 * cm], styles),
        p("Actual project code", styles, "h2"),
        code_block(source_lines(ROOT / "quiz_trainer/access.py", 30, 46), "The protection Proxy checks policy and returns the real subject result unchanged.", styles),
        p("Execution outcomes", styles, "h2"),
        info_table([
            ["Role", "Proxy action", "Subject side effects"],
            ["student / instructor", "allows(role) is true; delegate run()", "Quiz executes once"],
            ["guest", "Raise PermissionError", "QuizSession.run() is never called"],
        ], [4 * cm, 6.6 * cm, 6 * cm], styles),
        p("Other kinds of Proxy", styles, "h2"),
    ])
    story.extend(bullets([
        "Virtual Proxy: delay creation of an expensive object until it is used.",
        "Remote Proxy: represent an object located in another process or machine.",
        "Caching Proxy: store results and avoid repeated expensive calls.",
        "Logging or smart-reference Proxy: count references, audit calls, or manage lifecycle behavior.",
    ], styles))
    story.extend([
        p("Tests that prove it", styles, "h2"),
        p("<b>tests_structural/test_proxy.py</b> proves authorized delegation, denied execution with zero subject calls, and stable policy state after the caller mutates the original role collection.", styles),
        callout("Common mistake.", "If the wrapper exposes a different interface, it is closer to Adapter. If it adds stackable domain behavior, it is closer to Decorator. Proxy keeps the subject interface and controls access to the subject.", styles, PALE_ORANGE),
    ])

    # Comparison
    story.extend([
        PageBreak(), section_title("9", "How to choose the correct pattern", styles),
        p("Patterns can have similar class diagrams because many use composition. Choose by intent: what problem are you solving?", styles),
        info_table([
            ["Question", "Pattern"],
            ["The interface is incompatible; I need translation.", "Adapter"],
            ["Two independent dimensions create too many subclasses.", "Bridge"],
            ["I need to treat a single item and a tree of items uniformly.", "Composite"],
            ["I need stackable optional behavior with the same interface.", "Decorator"],
            ["Clients need one simple entry point over many subsystem classes.", "Facade"],
            ["Huge numbers of similar objects duplicate memory-heavy state.", "Flyweight"],
            ["I need to control, delay, cache, or remotely represent access to an object.", "Proxy"],
        ], [11.8 * cm, 4.8 * cm], styles),
        p("Decorator vs Proxy vs Adapter vs Facade", styles, "h2"),
        info_table([
            ["Pattern", "Interface", "Main intent", "Object wrapped?"],
            ["Decorator", "Same", "Add behavior", "Yes, often many layers"],
            ["Proxy", "Same", "Control access", "Yes, normally one stand-in"],
            ["Adapter", "Different outward interface", "Translate", "Usually one adaptee"],
            ["Facade", "New simplified interface", "Simplify subsystem", "Coordinates many objects"],
        ], [3.0 * cm, 4.0 * cm, 4.6 * cm, 5.0 * cm], styles),
        Spacer(1, 8),
        callout("Defense shortcut.", "Start every answer with the intent, then identify the GoF roles in your classes, and finally trace one runtime call. This is stronger than memorizing definitions.", styles, PALE_GREEN),
        p("Anti-pattern warning signs", styles, "h2"),
    ])
    story.extend(bullets([
        "A class has a pattern name but does not fulfill the pattern's roles.",
        "A wrapper depends on a concrete class even though an abstraction exists.",
        "The Facade contains all business logic instead of coordinating focused classes.",
        "Decorators cannot be stacked or do not preserve the component interface.",
        "The Proxy performs access checks after the real subject has already produced side effects.",
    ], styles))

    # Code map
    story.extend([
        PageBreak(), section_title("10", "Where the patterns are applied in your code", styles),
        info_table([
            ["Pattern / role", "File and line", "What it does"],
            ["Decorator component", "quiz_trainer/question_banks.py:16", "QuestionBank defines get_questions()."],
            ["Decorator base", "question_banks.py:36-43", "Stores and forwards to another QuestionBank."],
            ["Shuffle decorator", "question_banks.py:46-73", "Adds seeded runtime ordering."],
            ["Limit decorator", "question_banks.py:76-86", "Keeps at most a configured number of questions."],
            ["Proxy subject", "quiz_trainer/session.py:14-19", "QuizRunner defines run()."],
            ["Real subject", "session.py:22-63", "QuizSession performs the real quiz workflow."],
            ["Proxy policy", "quiz_trainer/access.py:12-27", "AccessPolicy abstracts authorization; RoleAccessPolicy implements it."],
            ["Protection Proxy", "access.py:30-46", "Checks role, blocks or delegates."],
            ["Facade extensions", "quiz_trainer/facade.py:22-47", "Transformation objects apply question-bank decorators."],
            ["Facade", "facade.py:50-93", "Creates, decorates, builds, protects, and runs a quiz."],
            ["Composition root", "main.py:105-119", "Configures all three patterns for structural-demo."],
            ["Decorator tests", "tests_structural/test_decorator.py", "Four composition and boundary tests."],
            ["Proxy tests", "tests_structural/test_proxy.py", "Three authorization and state tests."],
            ["Facade tests", "tests_structural/test_facade.py", "Two coordination and denial tests."],
            ["Integration tests", "tests_structural/test_integration.py", "Two end-to-end path and CLI tests."],
        ], [3.5 * cm, 5.8 * cm, 7.3 * cm], styles, font_size=8.0),
        p("The actual runtime path", styles, "h2"),
        figure(diagrams["overview"], "Runtime sequence used by python3 main.py structural-demo.", styles, height=4.2 * cm),
        p("1. main.py creates QuizApplicationFacade with a Factory Method creator, two transformations, scoring, input/output objects, and RoleAccessPolicy. 2. run_quiz() creates the base bank and applies ShuffleQuestions and LimitQuestions. 3. QuizSessionBuilder builds the real subject. 4. AuthorizedQuizProxy wraps the session. 5. Proxy authorizes student. 6. QuizSession asks the decorated bank for questions and runs the quiz.", styles),
        callout("Important correction for oral defense.", "The exact object-call order is Facade -> Proxy -> QuizSession -> LimitedQuestionBank -> ShuffledQuestionBank -> InMemoryQuestionBank. Decorators supply questions to the session; the session is not inside the decorator chain.", styles, PALE_GREEN),
    ])

    # Tests + extension
    story.extend([
        PageBreak(), section_title("11", "How the implementation satisfies Lab 2", styles),
        info_table([
            ["Requirement", "Evidence"],
            ["At least three structural patterns", "Decorator, Proxy, and Facade"],
            ["Complete roles", "Interfaces, concrete subjects/components, wrappers, policies, and subsystem collaborators are explicit"],
            ["Patterns interact", "Facade builds decorators and wraps the session in Proxy in one run_quiz() path"],
            ["Clients depend on abstractions", "QuestionBank, QuizRunner, AccessPolicy, QuestionBankTransformation"],
            ["Open for extension", "Add decorators/transformations or AccessPolicy implementations without editing the engine"],
            ["Reuse Lab 1", "QuestionBankCreator (Factory Method) and QuizSessionBuilder remain active"],
            ["At least two tests per pattern", "Decorator 4, Proxy 3, Facade 2, plus 2 integration tests"],
        ], [5.1 * cm, 11.5 * cm], styles),
        p("Safe extensions you can explain", styles, "h2"),
        code_block('''class DifficultyFilterBank(QuestionBankDecorator):
    def __init__(self, source, difficulty):
        super().__init__(source)
        self._difficulty = difficulty

    def get_questions(self):
        return tuple(
            q for q in self._source.get_questions()
            if q.difficulty == self._difficulty
        )

class InstructorOnlyPolicy(AccessPolicy):
    def allows(self, role: str) -> bool:
        return role == "instructor"''', "New Decorator and Proxy policy extensions that do not modify existing classes.", styles),
        p("What would change in a production application?", styles, "h2"),
    ])
    story.extend(bullets([
        "Roles would come from authenticated identity, not a caller-provided string.",
        "A fresh answer source and view would normally be created per concurrent request.",
        "Persistent question repositories could be adapted behind QuestionBank.",
        "Logging, metrics, or caching might be additional proxies or decorators depending on intent.",
    ], styles))
    story.append(callout("Run it yourself.", "From the lab1 directory: python3 -m unittest discover -v, then python3 main.py structural-demo.", styles))

    # Exercises and cheat sheet
    story.extend([
        PageBreak(), section_title("12", "Study exercises and defense questions", styles),
        p("Exercises", styles, "h2"),
    ])
    story.extend(bullets([
        "Draw the Decorator chain for limit(shuffle(base)) and write the order in which get_questions() is called and returned.",
        "Add a DifficultyFilterBank decorator and two tests. Confirm it works both before and after LimitedQuestionBank.",
        "Create an InstructorOnlyPolicy and prove a student is denied before QuizSession.run().",
        "Design a Composite with QuizSection and QuestionLeaf. Which operations genuinely belong on the common interface?",
    ], styles))
    story.extend([
        p("Short defense answers", styles, "h2"),
        info_table([
            ["Question", "Strong answer"],
            ["Why Decorator?", "Question-bank effects are optional and stackable; wrappers preserve QuestionBank and avoid subclasses for every combination."],
            ["Why Proxy?", "Authorization must happen before execution without contaminating QuizSession; Proxy and real subject share QuizRunner."],
            ["Why Facade?", "Clients should not repeat creator, decorator, Builder, policy, Proxy, and execution wiring."],
            ["How do they interact?", "Facade creates decorated bank, builds session, wraps session with Proxy, and runs through Proxy."],
            ["How is OCP satisfied?", "New decorators, transformations, and policies are added as classes without editing the quiz engine."],
            ["What was reused?", "Factory Method creates the base bank and Builder assembles the session."],
        ], [4.4 * cm, 12.2 * cm], styles, font_size=8.2),
        p("One-page memory model", styles, "h2"),
        info_table([
            ["Pattern", "Memory hook"], ["Adapter", "Change the plug"], ["Bridge", "Split two dimensions"],
            ["Composite", "Part and whole look alike"], ["Decorator", "Wrap to add"],
            ["Facade", "One front door"], ["Flyweight", "Share the heavy part"], ["Proxy", "Guard the real object"],
        ], [4.0 * cm, 12.6 * cm], styles),
        Spacer(1, 8),
        callout("Final takeaway.", "Class diagrams help you recognize structure, but intent selects the pattern. In your project: Decorator adds bank behavior, Proxy controls access to quiz execution, and Facade simplifies the entire use case.", styles, PALE_GREEN),
        p("<b>References.</b> [1] E. Gamma, R. Helm, R. Johnson, and J. Vlissides, <i>Design Patterns: Elements of Reusable Object-Oriented Software</i>, 1994. [2] R. C. Martin, <i>Agile Software Development: Principles, Patterns, and Practices</i>, 2002. [3] Quiz Trainer source code and Laboratory Work No. 2 implementation.", styles, "small"),
    ])

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    print(OUTPUT)


if __name__ == "__main__":
    build_pdf()
