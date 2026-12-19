"""Generate the template-matched Laboratory Work No. 2 report PDF.

The visual system follows the supplied Laboratory Work No. 5 report: a formal
UTM cover, compact numbered sections, navy/blue hierarchy, pale-blue evidence
panels and tables, boxed code listings, and captioned figures. Source excerpts
and execution evidence are read from the project so the report stays aligned
with the implementation.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "tmp" / "pdfs" / "lab2-template-build"
OUTPUT = ROOT / "output" / "pdf" / "lab2_structural_patterns_report.pdf"
LOGO = ROOT / "docs" / "assets" / "utm-logo.png"


def read_lines(path: Path, first: int, last: int) -> str:
    """Return an inclusive, one-based source excerpt."""
    lines = path.read_text(encoding="utf-8").splitlines()
    return "\n".join(lines[first - 1 : last]).rstrip()


def write_diagram(filename: str, source: str) -> Path:
    dot_path = BUILD / f"{filename}.dot"
    pdf_path = BUILD / f"{filename}.pdf"
    dot_path.write_text(source, encoding="utf-8")
    subprocess.run(
        ["dot", "-Tpdf", str(dot_path), "-o", str(pdf_path)],
        check=True,
        cwd=ROOT,
    )
    return pdf_path


def build_report() -> None:
    BUILD.mkdir(parents=True, exist_ok=True)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    if not LOGO.exists():
        raise FileNotFoundError(f"missing UTM logo asset: {LOGO}")

    decorator_code = read_lines(ROOT / "quiz_trainer/question_banks.py", 36, 43)
    decorator_code += "\n\n" + read_lines(
        ROOT / "quiz_trainer/question_banks.py", 76, 86
    )
    proxy_code = read_lines(ROOT / "quiz_trainer/access.py", 30, 46)
    facade_code = read_lines(ROOT / "quiz_trainer/facade.py", 73, 93)
    tests_log = (ROOT / "output/evidence/lab2_tests.txt").read_text(encoding="utf-8")
    demo_log = (ROOT / "output/evidence/lab2_demo.txt").read_text(encoding="utf-8")
    test_tail = "\n".join(tests_log.splitlines()[-8:])
    demo_tail = "\n".join(demo_log.splitlines()[-10:])

    decorator_diagram = write_diagram(
        "decorator",
        r'''digraph Decorator {
  graph [rankdir=TB, bgcolor="transparent", nodesep=0.32, ranksep=0.48];
  node [shape=record, fontname="Arial", fontsize=11, color="#91A8C0", penwidth=1.2];
  edge [fontname="Arial", fontsize=10, color="#27678E"];
  bank [label="{QuestionBank|+ get_questions() : tuple}", style="rounded,filled", fillcolor="#EEF4F9"];
  memory [label="{InMemoryQuestionBank|+ get_questions() : tuple}", style="rounded,filled", fillcolor="#F8FAFC"];
  base [label="{QuestionBankDecorator|- source : QuestionBank|+ get_questions() : tuple}", style="rounded,filled", fillcolor="#EEF4F9"];
  shuffle [label="{ShuffledQuestionBank|+ get_questions() : tuple}", style="rounded,filled", fillcolor="#F8FAFC"];
  limit [label="{LimitedQuestionBank|+ get_questions() : tuple}", style="rounded,filled", fillcolor="#F8FAFC"];
  memory -> bank [arrowhead=empty, label="implements"];
  base -> bank [arrowhead=empty, label="implements"];
  shuffle -> base [arrowhead=empty, label="extends"];
  limit -> base [arrowhead=empty, label="extends"];
  base -> bank [dir=both, arrowtail=odiamond, arrowhead=none, label="wraps", constraint=false];
}''',
    )
    proxy_diagram = write_diagram(
        "proxy",
        r'''digraph Proxy {
  graph [rankdir=LR, bgcolor="transparent", nodesep=0.34, ranksep=0.48];
  node [shape=record, fontname="Arial", fontsize=11, color="#91A8C0", penwidth=1.2];
  edge [fontname="Arial", fontsize=10, color="#27678E"];
  runner [label="{QuizRunner|+ run() : QuizResult}", style="rounded,filled", fillcolor="#EEF4F9"];
  session [label="{QuizSession|+ run() : QuizResult}", style="rounded,filled", fillcolor="#F8FAFC"];
  proxy [label="{AuthorizedQuizProxy|- subject : QuizRunner\l- policy : AccessPolicy\l- role : str\l|+ run() : QuizResult}", style="rounded,filled", fillcolor="#EEF4F9"];
  policy [label="{AccessPolicy|+ allows(role) : bool}", style="rounded,filled", fillcolor="#EEF4F9"];
  role [label="{RoleAccessPolicy|+ allows(role) : bool}", style="rounded,filled", fillcolor="#F8FAFC"];
  session -> runner [arrowhead=empty, label="implements"];
  proxy -> runner [arrowhead=empty, label="implements"];
  proxy -> session [dir=both, arrowtail=odiamond, arrowhead=none, label="delegates"];
  proxy -> policy [label="checks"];
  role -> policy [arrowhead=empty, label="implements"];
}''',
    )
    facade_diagram = write_diagram(
        "facade",
        r'''digraph Facade {
  graph [rankdir=LR, bgcolor="transparent", nodesep=0.28, ranksep=0.48];
  node [shape=record, fontname="Arial", fontsize=10.5, color="#91A8C0", penwidth=1.2];
  edge [fontname="Arial", fontsize=9.5, color="#27678E"];
  client [label="Client", shape=box, style="rounded,filled", fillcolor="#F8FAFC"];
  facade [label="{QuizApplicationFacade|+ run_quiz(role) : QuizResult}", style="rounded,filled", fillcolor="#E5F2FA"];
  factory [label="{QuestionBankCreator|+ create_bank()}", style="rounded,filled", fillcolor="#F8FAFC"];
  transform [label="{QuestionBankTransformation|+ apply(bank)}", style="rounded,filled", fillcolor="#F8FAFC"];
  builder [label="{QuizSessionBuilder|+ build()}", style="rounded,filled", fillcolor="#F8FAFC"];
  proxy [label="{AuthorizedQuizProxy|+ run()}", style="rounded,filled", fillcolor="#F8FAFC"];
  client -> facade [label="one entry point"];
  facade -> factory [label="creates"];
  facade -> transform [label="decorates"];
  facade -> builder [label="assembles"];
  facade -> proxy [label="protects"];
}''',
    )

    tex = rf'''
\documentclass[11pt,a4paper]{{article}}
\usepackage[a4paper,top=1.75cm,bottom=1.75cm,left=1.85cm,right=1.85cm]{{geometry}}
\usepackage{{fontspec}}
\setmainfont{{Arial}}
\setmonofont{{Menlo}}
\usepackage{{graphicx}}
\usepackage[table]{{xcolor}}
\usepackage{{listings}}
\usepackage{{booktabs}}
\usepackage{{array}}
\usepackage{{tabularx}}
\usepackage{{longtable}}
\usepackage{{caption}}
\usepackage{{hyperref}}
\usepackage{{setspace}}
\usepackage{{float}}
\hypersetup{{hidelinks}}
\definecolor{{navy}}{{HTML}}{{111827}}
\definecolor{{accent}}{{HTML}}{{006A9E}}
\definecolor{{panel}}{{HTML}}{{EDF5FA}}
\definecolor{{cell}}{{HTML}}{{F2F6FA}}
\definecolor{{line}}{{HTML}}{{A8BDD1}}
\definecolor{{codebg}}{{HTML}}{{F8FAFC}}
\definecolor{{codetext}}{{HTML}}{{556170}}
\setlength{{\parindent}}{{0pt}}
\setlength{{\parskip}}{{5.2pt}}
\setlength{{\emergencystretch}}{{3em}}
\setstretch{{1.08}}
\raggedbottom
\pagestyle{{empty}}
\makeatletter
\renewcommand\section{{\@startsection{{section}}{{1}}{{0pt}}{{9pt}}{{5pt}}{{\color{{navy}}\bfseries\fontsize{{18}}{{21}}\selectfont}}}}
\renewcommand\subsection{{\@startsection{{subsection}}{{2}}{{0pt}}{{7pt}}{{3pt}}{{\color{{accent}}\bfseries\fontsize{{13}}{{15}}\selectfont}}}}
\makeatother
\setlength{{\leftmargini}}{{1.1cm}}
\setlength{{\leftmarginii}}{{0.65cm}}
\setlength{{\itemsep}}{{2pt}}
\setlength{{\topsep}}{{3pt}}
\captionsetup{{font=small,labelfont=bf,textfont={{color=codetext}},skip=4pt}}
\lstset{{language=Python,basicstyle=\ttfamily\fontsize{{7.4}}{{9.2}}\selectfont\color{{codetext}},backgroundcolor=\color{{codebg}},frame=single,framerule=0.5pt,rulecolor=\color{{line}},breaklines=true,columns=fullflexible,showstringspaces=false,xleftmargin=0.22em,xrightmargin=0.22em,aboveskip=6pt,belowskip=4pt,captionpos=b}}
\newcommand{{\evidencebox}}[1]{{\noindent\colorbox{{panel}}{{\parbox{{0.955\linewidth}}{{\color{{navy}}#1}}}}}}
\newcolumntype{{L}}[1]{{>{{\raggedright\arraybackslash}}p{{#1}}}}
\newcolumntype{{Y}}{{>{{\raggedright\arraybackslash}}X}}

\begin{{document}}
\begin{{titlepage}}
\centering
\vspace*{{0.15cm}}
{{\bfseries\fontsize{{13}}{{15}}\selectfont MINISTRY OF EDUCATION AND RESEARCH OF THE\par REPUBLIC OF MOLDOVA\par}}
\vspace{{0.85cm}}
{{\bfseries\fontsize{{19}}{{22}}\selectfont Technical University of Moldova\par}}
\vspace{{0.2cm}}
{{\fontsize{{12}}{{15}}\selectfont Faculty of Computers, Informatics and Microelectronics\par}}
{{\fontsize{{12}}{{15}}\selectfont Department of Software and Automation Engineering\par}}
\vspace{{0.65cm}}
\includegraphics[width=5.0cm]{{{LOGO.as_posix()}}}\par
\vspace{{0.35cm}}
{{\bfseries\fontsize{{15}}{{18}}\selectfont Tacu Loredana\par}}
{{\fontsize{{13}}{{16}}\selectfont FAF-242\par}}
\vspace{{1.25cm}}
{{\bfseries\fontsize{{25}}{{29}}\selectfont REPORT\par}}
\vspace{{0.55cm}}
{{\bfseries\fontsize{{17}}{{20}}\selectfont Laboratory Work No. 2\par}}
\vspace{{0.35cm}}
{{\fontsize{{15}}{{18}}\selectfont Structural Design Patterns\par}}
\vfill
\begin{{flushright}}
\begin{{minipage}}{{6.2cm}}
\centering
\textbf{{Checked by:}}\\[4pt]
Istrati Daniel\\
Universitary Assistant\\
Department of Software and Automation\\
Engineering
\end{{minipage}}
\end{{flushright}}
\vfill
{{\fontsize{{12}}{{15}}\selectfont UTM Chisinau - 2026\par}}
\end{{titlepage}}

\section{{Purpose of the Laboratory Work}}
The purpose of this laboratory work is to extend the existing Quiz Trainer with
structural design patterns that solve practical composition, access-control,
and subsystem-complexity problems. Decorator, Proxy, and Facade are implemented
as cooperating class structures while the Builder and Factory Method from
Laboratory Work No. 1 remain in active use.

The practical objectives are:
\begin{{enumerate}}
\item implement at least three structural patterns with complete class roles;
\item connect the patterns in one real execution path rather than isolated demos;
\item make clients depend on abstractions and preserve open/closed extension points;
\item reuse earlier creational-pattern work in the same Python project;
\item verify every structural pattern with at least two automated tests.
\end{{enumerate}}

\section{{Problem Conditions}}
The solution must remain part of the existing Quiz Trainer, use class-based OOP,
include UML for each pattern, contain concise implementation excerpts, and
provide measurable execution evidence. The client must reach the subsystem
through a simple API, authorization must happen before quiz execution, and
question-bank effects must remain composable.

\evidencebox{{\textbf{{Implementation choice.}} The project request explicitly requires Python. Abstract base classes provide the contracts; constructor injection supplies collaborators; deterministic seeds and scripted answers make the experiment reproducible.}}

\section{{Domain and Existing Project}}
Quiz Trainer creates multiple-choice quizzes, selects and orders questions,
collects answers, applies a scoring strategy, and presents a final result.
Laboratory Work No. 1 already introduced \texttt{{QuestionBank}},
\texttt{{QuizSessionBuilder}}, and \texttt{{QuestionBankCreator}}. The present
work adds runtime transformations, protected execution, and a single application
entry point without replacing those components.

\begin{{center}}
\setlength{{\fboxsep}}{{10pt}}
\fcolorbox{{line}}{{cell}}{{\parbox{{0.91\linewidth}}{{\centering\bfseries
Client $\rightarrow$ Facade $\rightarrow$ Proxy $\rightarrow$ QuizSession\\[3pt]
$\rightarrow$ LimitedQuestionBank $\rightarrow$ ShuffledQuestionBank
$\rightarrow$ InMemoryQuestionBank}}}}
\captionof{{figure}}{{Integrated runtime path implemented in Quiz Trainer.}}
\end{{center}}

\section{{Theoretical Background}}
\subsection{{Decorator}}
Decorator attaches responsibilities dynamically while preserving the component
interface. Every bank decorator implements and wraps \texttt{{QuestionBank}},
avoiding a subclass for every combination of transformations.

Its formal roles are Component, Concrete Component, base Decorator, and Concrete
Decorator. In this project they map to \texttt{{QuestionBank}},
\texttt{{InMemoryQuestionBank}}, \texttt{{QuestionBankDecorator}}, and the
shuffle/limit classes. Decoration order is explicit and meaningful: limiting a
shuffled bank is not necessarily the same operation as shuffling a limited bank.

\subsection{{Proxy}}
Proxy provides a stand-in with the same subject interface. The protection proxy
checks an access policy before delegating to the real quiz session, so access
logic stays outside the quiz engine.

The Subject contract is \texttt{{QuizRunner}}, the Real Subject is
\texttt{{QuizSession}}, and the authorization object is the Proxy. Both
objects expose \texttt{{run()}}, so a caller does not need a different API.
Delegating the decision to \texttt{{AccessPolicy}} also separates the structural
mechanism from any particular list of roles.

\subsection{{Facade}}
Facade exposes one high-level operation for a subsystem with many collaborators.
The \texttt{{run\_quiz}} operation coordinates creation, decoration, Builder
assembly, proxy creation, and execution without absorbing domain behavior.

Unlike Proxy, Facade does not preserve the interface of one subject. It defines
a simpler application-level interface over several subsystem interfaces. Its
dependencies are injected, which keeps the Facade testable and allows a new
creator, scoring strategy, presenter, or access policy to be substituted.

\begin{{center}}
\arrayrulecolor{{line}}
\begin{{tabularx}}{{\linewidth}}{{|L{{2.6cm}}|L{{4.3cm}}|Y|}}
\hline
\rowcolor{{cell}}\textbf{{Pattern}} & \textbf{{Structural relation}} & \textbf{{Reason selected}} \\
\hline Decorator & Same interface; wraps a component & Compose bank effects at runtime \\
\hline Proxy & Same interface; controls a subject & Block execution before side effects \\
\hline Facade & New simplified subsystem interface & Hide construction and coordination steps \\
\hline
\end{{tabularx}}
\captionof{{table}}{{Theoretical distinction among the selected structural patterns.}}
\end{{center}}

\clearpage
\section{{Python Implementation}}
The solution is organized in \texttt{{quiz\_trainer/question\_banks.py}},
\texttt{{quiz\_trainer/access.py}}, and \texttt{{quiz\_trainer/facade.py}}.
Each excerpt is limited to the core structural role required by the laboratory.

\begin{{lstlisting}}[caption={{Decorator base and limiting decorator.}}]
{decorator_code}
\end{{lstlisting}}

\begin{{lstlisting}}[caption={{Protection Proxy preserving the QuizRunner interface.}}]
{proxy_code}
\end{{lstlisting}}

\begin{{lstlisting}}[caption={{Facade operation that assembles and protects a quiz.}}]
{facade_code}
\end{{lstlisting}}

\clearpage
\section{{Experimental Results}}
\subsection{{Decorator composition}}
\begin{{center}}
\includegraphics[width=0.88\linewidth,height=0.29\textheight,keepaspectratio]{{{decorator_diagram.as_posix()}}}
\captionof{{figure}}{{Decorator roles implemented by the question-bank hierarchy.}}
\end{{center}}
The outer limit decorator asks its wrapped bank for questions; the inner shuffle
decorator applies a deterministic order; and the base bank supplies the original
tuple. Reversing the decorators also works because each object consumes and
returns the same abstraction.

\begin{{center}}
\arrayrulecolor{{line}}
\begin{{tabularx}}{{\linewidth}}{{|L{{4.2cm}}|Y|}}
\hline
\rowcolor{{cell}}\textbf{{Observation}} & \textbf{{Measured result}} \\
\hline Seeded shuffle followed by limit & Question order \texttt{{(4, 2)}} \\
\hline Limit larger than source & Every question returned exactly once \\
\hline Invalid non-positive limit & \texttt{{ValueError}} raised before use \\
\hline
\end{{tabularx}}
\captionof{{table}}{{Decorator execution evidence.}}
\end{{center}}

\subsection{{Proxy authorization}}
\begin{{center}}
\includegraphics[width=\linewidth,height=0.25\textheight,keepaspectratio]{{{proxy_diagram.as_posix()}}}
\captionof{{figure}}{{Protection Proxy and access-policy roles.}}
\end{{center}}
An allowed role receives the exact result produced by the real subject. A denied
role receives \texttt{{PermissionError}} before the subject runs, so no answers
are read and no result is presented.

\begin{{center}}
\arrayrulecolor{{line}}
\begin{{tabularx}}{{\linewidth}}{{|L{{4.2cm}}|Y|}}
\hline
\rowcolor{{cell}}\textbf{{Scenario}} & \textbf{{Measured result}} \\
\hline Authorized role & Subject runs once; its \texttt{{QuizResult}} is returned \\
\hline Unauthorized role & Subject run count remains zero \\
\hline Mutable role collection changed later & Policy remains stable through \texttt{{frozenset}} \\
\hline
\end{{tabularx}}
\captionof{{table}}{{Proxy execution evidence.}}
\end{{center}}

\clearpage
\subsection{{Facade and integrated execution}}
\begin{{center}}
\includegraphics[width=\linewidth,height=0.26\textheight,keepaspectratio]{{{facade_diagram.as_posix()}}}
\captionof{{figure}}{{Facade coordinating the Quiz Trainer subsystem.}}
\end{{center}}
The client calls only \texttt{{run\_quiz(role)}}. The Facade uses the inherited
Factory Method to create the base bank, applies transformation objects that
construct decorators, reuses the Builder to assemble a valid session, and wraps
that session in the protection Proxy.

\begin{{enumerate}}
\item create the base \texttt{{QuestionBank}} through \texttt{{QuestionBankCreator}};
\item apply shuffle and limit transformations in configured order;
\item assemble \texttt{{QuizSession}} through \texttt{{QuizSessionBuilder}};
\item protect the session with \texttt{{AuthorizedQuizProxy}};
\item execute through \texttt{{QuizRunner}} and return the result unchanged.
\end{{enumerate}}

\begin{{lstlisting}}[language={{}},caption={{Deterministic integrated demonstration.}}]
{demo_tail}
\end{{lstlisting}}

\begin{{center}}
\arrayrulecolor{{line}}
\begin{{tabularx}}{{\linewidth}}{{|L{{4.1cm}}|Y|}}
\hline
\rowcolor{{cell}}\textbf{{Metric}} & \textbf{{Observed value}} \\
\hline Questions answered & 4 of 4 \\
\hline Weighted points & 9.0 of 9.0 \\
\hline Final score & 100.0 percent \\
\hline Verdict & PASS \\
\hline
\end{{tabularx}}
\captionof{{table}}{{Integrated Quiz Trainer result.}}
\end{{center}}

\section{{Testing and Validation}}
The full test suite contains 18 tests: 7 inherited creational-pattern tests and
11 structural-pattern tests. The structural set supplies at least two tests per
required pattern and includes integration and command-line verification.

\begin{{center}}
\arrayrulecolor{{line}}
\begin{{tabularx}}{{\linewidth}}{{|L{{3.2cm}}|L{{2.1cm}}|Y|}}
\hline
\rowcolor{{cell}}\textbf{{Area}} & \textbf{{Tests}} & \textbf{{Behavior verified}} \\
\hline Decorator & 4 & order, reverse stacking, oversized limit, invalid limit \\
\hline Proxy & 3 & authorized delegation, denied side effects, immutable policy state \\
\hline Facade & 2 & coordination/result propagation and early access denial \\
\hline Integration/CLI & 2 & single runtime path and runnable command \\
\hline Lab 1 regression & 7 & Builder, Factory Method, Prototype, and original demo \\
\hline
\end{{tabularx}}
\captionof{{table}}{{Automated validation coverage.}}
\end{{center}}
The command \texttt{{python3 -m unittest discover -v}} completed with zero
failures and zero errors:

\begin{{lstlisting}}[language={{}},caption={{Final automated test summary.}}]
{test_tail}
\end{{lstlisting}}

\section{{Design Discussion}}
\begin{{itemize}}
\item \textbf{{Single responsibility.}} Decorators transform banks, the Proxy controls access, the Facade coordinates construction, and the session runs quiz logic.
\item \textbf{{Open/closed design.}} A new bank effect implements a new decorator and transformation; a new authorization rule implements \texttt{{AccessPolicy}}.
\item \textbf{{Dependency inversion.}} Collaborators are typed as \texttt{{QuestionBank}}, \texttt{{QuizRunner}}, \texttt{{AccessPolicy}}, or \texttt{{QuestionBankTransformation}}, rather than concrete implementations.
\item \textbf{{Creational-pattern reuse.}} Factory Method still creates the base bank and Builder still validates and assembles the complete session.
\end{{itemize}}
For a defense change such as ``only instructors may run hard quizzes,'' a new
policy can inspect an injected quiz classification and implement
\texttt{{allows()}}. The Proxy, Facade, and \texttt{{QuizSession}} require no
modification. Difficulty filtering can likewise be added as a new decorator.

\section{{Conclusion}}
The laboratory work integrates three structural patterns into the existing
Python Quiz Trainer. Decorator composes question-bank behavior without a class
for every combination; Proxy performs access control before any quiz side
effect; and Facade replaces complex client assembly with one operation.

The final execution path also reuses Builder and Factory Method from Laboratory
Work No. 1. All 18 automated tests pass, including pattern-specific tests and an
end-to-end CLI demonstration that answers four questions, scores 9.0 of 9.0,
and reports PASS. The result is extensible, testable, and directly connected to
the application domain rather than a collection of disconnected pattern demos.

\clearpage
\section*{{Appendix A - Pattern Role Matrix}}
\begin{{center}}
\arrayrulecolor{{line}}
\begin{{longtable}}{{|L{{3.0cm}}|>{{\raggedright\arraybackslash\ttfamily\fontsize{{7.5}}{{9}}\selectfont}}p{{4.4cm}}|L{{3.6cm}}|L{{3.1cm}}|}}
\hline
\rowcolor{{cell}}\textbf{{Pattern role}} & \textbf{{Project class}} & \textbf{{Collaborator}} & \textbf{{Responsibility}} \\
\hline Decorator component & \texttt{{QuestionBank}} & Client/session & Bank contract \\
\hline Concrete component & \texttt{{InMemoryQuestionBank}} & Stored questions & Base data source \\
\hline Base decorator & \texttt{{QuestionBankDecorator}} & \texttt{{QuestionBank}} & Forward requests \\
\hline Concrete decorators & ShuffledQuestionBank\newline LimitedQuestionBank & Wrapped bank & Add transformations \\
\hline Proxy subject & \texttt{{QuizRunner}} & Facade/client & Execution contract \\
\hline Real subject & \texttt{{QuizSession}} & Quiz collaborators & Run the quiz \\
\hline Protection proxy & \texttt{{AuthorizedQuizProxy}} & Subject and policy & Guard delegation \\
\hline Facade & \texttt{{QuizApplicationFacade}} & Factory, decorators, Builder, Proxy & One entry point \\
\hline
\end{{longtable}}
\captionof{{table}}{{Complete mapping from structural-pattern roles to project classes.}}
\end{{center}}

\section*{{Appendix B - Reproduction Commands}}
Run the following commands from the \texttt{{lab1}} directory:

\begin{{lstlisting}}[language={{}},caption={{Commands used to reproduce the evidence.}}]
python3 -m unittest discover -v
python3 main.py structural-demo
python3 tools/generate_lab2_report.py
\end{{lstlisting}}

\section*{{References}}
[1] Laboratory Work No. 2, \textit{{Structural Design Patterns}}, supplied course handout.

[2] E. Gamma, R. Helm, R. Johnson, and J. Vlissides, \textit{{Design Patterns: Elements of Reusable Object-Oriented Software}}, Addison-Wesley, 1994.

[3] R. C. Martin, \textit{{Agile Software Development: Principles, Patterns, and Practices}}, Prentice Hall, 2002.

\end{{document}}
'''

    tex_path = BUILD / "lab2_structural_patterns_report.tex"
    tex_path.write_text(tex, encoding="utf-8")
    command = [
        "xelatex",
        "-interaction=nonstopmode",
        "-halt-on-error",
        f"-output-directory={BUILD}",
        str(tex_path),
    ]
    for _ in range(2):
        subprocess.run(command, check=True, cwd=ROOT)

    built_pdf = BUILD / "lab2_structural_patterns_report.pdf"
    shutil.copy2(built_pdf, OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    build_report()
