from __future__ import annotations

import contextlib
import importlib.util
import io
import re
import sys
import types
from pathlib import Path

import pdfplumber
from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[2]
GENERATOR = ROOT / "tmp/pdfs/generate_design_patterns_pdfs.py"
PDFS = {
    "ro": ROOT / "output/pdf/design-patterns-solid-romana.pdf",
    "en": ROOT / "output/pdf/design-patterns-solid-english.pdf",
}

spec = importlib.util.spec_from_file_location("guide_generator", GENERATOR)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
sys.modules[spec.name] = module
spec.loader.exec_module(module)

assert len(module.ENTRIES) == 28, f"Expected 28 chapters, got {len(module.ENTRIES)}"
assert [e.group for e in module.ENTRIES].count("Creational") == 5
assert [e.group for e in module.ENTRIES].count("Structural") == 7
assert [e.group for e in module.ENTRIES].count("Behavioral") == 11
assert [e.group for e in module.ENTRIES].count("SOLID") == 5

code_failures = []
for number, entry in enumerate(module.ENTRIES, 1):
    try:
        compiled = compile(entry.code, f"chapter-{number}-{entry.name}", "exec")
        example_name = f"chapter_{number}"
        example_module = types.ModuleType(example_name)
        sys.modules[example_name] = example_module
        with contextlib.redirect_stdout(io.StringIO()):
            exec(compiled, example_module.__dict__)
    except Exception as exc:
        code_failures.append(f"{number}. {entry.name}: {type(exc).__name__}: {exc}")
assert not code_failures, "Python example failures:\n" + "\n".join(code_failures)

for lang, path in PDFS.items():
    assert path.exists() and path.stat().st_size > 150_000, f"Missing/small PDF: {path}"
    reader = PdfReader(str(path))
    assert len(reader.pages) == 60, f"{lang}: expected 60 pages, got {len(reader.pages)}"
    assert reader.metadata.title == module.TEXT[lang]["title"]

    with pdfplumber.open(path) as pdf:
        texts = [(page.extract_text() or "") for page in pdf.pages]
    normalized_pages = [re.sub(r"\s+", " ", text).strip() for text in texts]

    full = "\n".join(texts)
    required_headings = (
        ["Definiție", "Scop", "Problema rezolvată", "Exemplu din viața reală",
         "Când îl folosim", "Diagramă UML simplificată", "Exemplu Python"]
        if lang == "ro" else
        ["Definition", "Purpose", "Problem it solves", "Real-life analogy",
         "When to use it", "Simplified UML diagram", "Python example"]
    )
    for heading in required_headings:
        count = full.count(heading)
        assert count >= 28, f"{lang}: heading {heading!r} appears only {count} times"

    alignment_heading = ("Aliniere cu catalogul Refactoring.Guru" if lang == "ro"
                         else "Refactoring.Guru catalog alignment")
    assert full.count(alignment_heading) == 23, (
        f"{lang}: expected 23 catalog-alignment sections, got {full.count(alignment_heading)}"
    )
    assert full.count("https://refactoring.guru/design-patterns") >= 24
    supplement = ("Supliment GoF - nu apare în catalogul public Refactoring.Guru" if lang == "ro"
                  else "GoF supplement - not listed in the public Refactoring.Guru catalog")
    assert full.count(supplement) == 1, f"{lang}: Interpreter supplement marker missing or duplicated"

    chapter_pages = []
    for index, entry in enumerate(module.ENTRIES, 1):
        if lang == "ro":
            needle = f"{index}. {entry.ro_title}"
        else:
            needle = f"{index}. {entry.name}" if entry.group != "SOLID" else entry.name
        candidates = [i for i, text in enumerate(normalized_pages) if needle in text and i >= 3]
        assert candidates, f"{lang}: missing chapter {needle}"
        page_index = candidates[0]
        chapter_pages.append(page_index)
        position = normalized_pages[page_index].find(needle)
        assert 0 <= position < 250, f"{lang}: chapter {needle} is not at the top of page {page_index+1}"
    assert len(set(chapter_pages)) == 28, f"{lang}: multiple chapters share a start page"

    print(f"{lang}: 60 pages, 28 distinct chapter starts, 23 alignment sections, all required headings present")

print("Python examples: 28/28 compiled and executed successfully")
print("PDF validation: PASS")
