# LinkedIn Applier Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build an autonomous LinkedIn job applier — a Claude Code project with one slash command, one custom subagent, eight skills, and one Python script — implementing the design in `docs/superpowers/specs/2026-05-09-linkedin-applier-design.md`.

**Architecture:** Main agent (Opus) orchestrates a `/loop` session: searches LinkedIn from natural-language criteria, dispatches one Sonnet subagent per candidate job. Each subagent decides apply/skip per honest profile data, generates a tailored CV (Markdown → PDF), fills the application form (Easy Apply or external ATS), submits, and logs to a global JSONL. Skills encapsulate focused responsibilities.

**Tech Stack:** Claude Code (slash commands, custom subagents, skills, AskUserQuestion, `/loop`). `claude-in-chrome` MCP for browser automation. Python 3.11+ with `markdown` + `weasyprint` for PDF rendering. `pytest` for the script tests.

---

## Spec reference

The implementation must match `docs/superpowers/specs/2026-05-09-linkedin-applier-design.md`. Whenever this plan and the spec disagree, **the spec wins**; flag the discrepancy and adjust the plan in place.

---

## Task ordering rationale

1. Scaffold the repo (git init, gitignore, requirements, venv).
2. Build the Python script with TDD (foundation: needed by `compose-cv` and form upload).
3. Provide a `profile.md` template (so subagents can be tested end-to-end).
4. Build the eight skills in dependency order (composers → deciders → form drivers → discovery → interview).
5. Build the custom subagent definition (consumes the skills).
6. Build the slash command (consumes the subagent + skills).
7. Validate end-to-end with `--dry-run`.

---

## Task 1: Scaffold repo

**Files:**
- Create: `.gitignore`
- Create: `requirements.txt`
- Create: `requirements-dev.txt`
- Create: `pytest.ini`
- Create: `tests/__init__.py`

- [ ] **Step 1: Initialize git**

Run from repo root (`/Users/galina/work/linkedin-applier`):

```bash
git init
git config user.email "nicolas.palermo.ai@gmail.com"  # or your preferred email
git config user.name "Nicolas Palermo"                # or your preferred name
```

- [ ] **Step 2: Create `.gitignore`**

```gitignore
# Python
__pycache__/
*.pyc
*.pyo
.pytest_cache/
.venv/
venv/
.env

# macOS
.DS_Store

# Project artifacts (per-user, never commit)
applied.jsonl
cvs/
queries/*/profile.md   # per-query profile overrides may contain personal data
.session/

# Editor
.vscode/
.idea/
```

- [ ] **Step 3: Create `requirements.txt`**

```
markdown>=3.5
weasyprint>=60.0
```

- [ ] **Step 4: Create `requirements-dev.txt`**

```
-r requirements.txt
pytest>=8.0
pypdf>=4.0
```

- [ ] **Step 5: Create `pytest.ini`**

```ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = -v
```

- [ ] **Step 6: Create `tests/__init__.py`**

Empty file (so pytest treats `tests/` as a package).

```python
```

- [ ] **Step 7: Create venv and install deps**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

If `weasyprint` import fails on macOS, install system libs:
```bash
brew install pango gdk-pixbuf libffi
```

- [ ] **Step 8: Verify pytest runs**

```bash
.venv/bin/pytest --collect-only
```
Expected: "no tests ran" (or "0 tests collected"), no error.

- [ ] **Step 9: Commit**

```bash
git add .gitignore requirements.txt requirements-dev.txt pytest.ini tests/__init__.py
git commit -m "chore: scaffold repo with deps and pytest config"
```

---

## Task 2: PDF rendering script — fixtures

**Files:**
- Create: `tests/fixtures/minimal_cv.md`
- Create: `tests/fixtures/full_cv.md`
- Create: `tests/fixtures/edge_cases.md`

- [ ] **Step 1: Create `tests/fixtures/minimal_cv.md`**

```markdown
# Jane Doe

Senior Backend Engineer.
```

- [ ] **Step 2: Create `tests/fixtures/full_cv.md`**

```markdown
# Jane Doe

**Email:** jane@example.com · **Location:** Remote, LATAM · **GitHub:** [github.com/janedoe](https://github.com/janedoe)

## Summary

Senior backend engineer with 8 years building distributed systems in Python and Go.
Recent focus on event-driven pipelines and Postgres performance tuning.

## Skills

- **Python** (8 yrs): FastAPI, Django, asyncio
- **Go** (2 yrs): mid-level
- **PostgreSQL** (7 yrs): replication, query optimization
- **AWS** (5 yrs): Lambda, RDS, SQS, S3

## Experience

### Acme Corp — Staff Engineer (2023-01 → present)

- Led migration of monolith to event-driven services; cut p95 latency 40%.
- Owned the data ingestion platform serving 200M events/day.

### Beta Inc — Senior Engineer (2020-03 → 2022-12)

- Built GraphQL gateway consolidating 12 microservices.
- Mentored 4 engineers; ran weekly architecture review.

## Education

- B.Sc. Computer Science, University of Buenos Aires (2015)
```

- [ ] **Step 3: Create `tests/fixtures/edge_cases.md`**

```markdown
# José Núñez ☕

## Símbolos y unicode

Texto con acentos: ñ, é, ü.

## Tabla

| Skill | Years |
|-------|-------|
| Python | 7 |
| Go | 2 |

## Código inline y bloques

Texto con `código inline` y un bloque:

```python
def hello():
    return "world"
```

## Lista anidada

- Item 1
  - Subitem A
  - Subitem B
- Item 2
```

- [ ] **Step 4: Commit**

```bash
git add tests/fixtures/
git commit -m "test: add CV markdown fixtures"
```

---

## Task 3: PDF rendering script — failing tests

**Files:**
- Create: `tests/test_md_to_pdf.py`

- [ ] **Step 1: Write the failing tests**

Create `tests/test_md_to_pdf.py`:

```python
"""Tests for scripts/md_to_pdf.py — Markdown to PDF converter."""
import subprocess
from pathlib import Path

import pypdf
import pytest

REPO_ROOT = Path(__file__).parent.parent
SCRIPT = REPO_ROOT / "scripts" / "md_to_pdf.py"
FIXTURES = REPO_ROOT / "tests" / "fixtures"


def run_script(md_path: Path) -> subprocess.CompletedProcess:
    """Run the script with the given .md path."""
    return subprocess.run(
        ["python", str(SCRIPT), str(md_path)],
        capture_output=True,
        text=True,
    )


def expected_pdf_path(md_path: Path) -> Path:
    return md_path.with_suffix(".pdf")


def test_minimal_cv_converts(tmp_path):
    src = tmp_path / "minimal_cv.md"
    src.write_text((FIXTURES / "minimal_cv.md").read_text())
    result = run_script(src)
    assert result.returncode == 0, f"stderr: {result.stderr}"
    pdf = expected_pdf_path(src)
    assert pdf.exists()
    assert pdf.stat().st_size > 500  # not empty


def test_full_cv_converts_and_is_parseable(tmp_path):
    src = tmp_path / "full_cv.md"
    src.write_text((FIXTURES / "full_cv.md").read_text())
    result = run_script(src)
    assert result.returncode == 0, f"stderr: {result.stderr}"
    pdf = expected_pdf_path(src)
    reader = pypdf.PdfReader(str(pdf))
    text = "\n".join(page.extract_text() for page in reader.pages)
    assert "Jane Doe" in text
    assert "Acme Corp" in text


def test_edge_cases_unicode(tmp_path):
    src = tmp_path / "edge_cases.md"
    src.write_text((FIXTURES / "edge_cases.md").read_text())
    result = run_script(src)
    assert result.returncode == 0, f"stderr: {result.stderr}"
    pdf = expected_pdf_path(src)
    reader = pypdf.PdfReader(str(pdf))
    text = "\n".join(page.extract_text() for page in reader.pages)
    assert "José" in text or "Jose" in text  # PDF text extraction sometimes drops diacritics


def test_output_filename_pattern(tmp_path):
    src = tmp_path / "weird.name.with.dots.md"
    src.write_text("# Hi")
    result = run_script(src)
    assert result.returncode == 0
    assert (tmp_path / "weird.name.with.dots.pdf").exists()


def test_missing_input_fails(tmp_path):
    missing = tmp_path / "does_not_exist.md"
    result = run_script(missing)
    assert result.returncode != 0
    assert result.stderr.strip() != ""


def test_empty_input_fails(tmp_path):
    src = tmp_path / "empty.md"
    src.write_text("")
    result = run_script(src)
    assert result.returncode != 0
    assert result.stderr.strip() != ""


def test_no_args_fails():
    result = subprocess.run(
        ["python", str(SCRIPT)], capture_output=True, text=True
    )
    assert result.returncode != 0
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
.venv/bin/pytest tests/test_md_to_pdf.py -v
```

Expected: All tests FAIL (script does not exist yet, so all subprocess calls return non-zero with `python` complaining the script isn't found, OR they pass `test_*_fails` accidentally — that's fine; the converting tests must fail).

- [ ] **Step 3: Commit**

```bash
git add tests/test_md_to_pdf.py
git commit -m "test: failing tests for md_to_pdf script"
```

---

## Task 4: PDF rendering script — implementation

**Files:**
- Create: `scripts/md_to_pdf.py`

- [ ] **Step 1: Implement the script**

Create `scripts/md_to_pdf.py`:

```python
#!/usr/bin/env python3
"""Convert a Markdown file to PDF.

Usage: md_to_pdf.py <input.md>
Output: <input>.pdf next to the input file.
Exit code: 0 on success, non-zero on any error (with message on stderr).
"""
import sys
from pathlib import Path

import markdown
from weasyprint import CSS, HTML

CSS_TEMPLATE = """
@page {
    size: A4;
    margin: 1.8cm 1.6cm;
}
body {
    font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
    font-size: 10.5pt;
    line-height: 1.45;
    color: #222;
}
h1 {
    font-size: 20pt;
    margin: 0 0 0.2em 0;
    border-bottom: 1.5px solid #222;
    padding-bottom: 0.15em;
}
h2 {
    font-size: 13pt;
    margin: 1.1em 0 0.4em 0;
    color: #1a1a1a;
    border-bottom: 0.6px solid #aaa;
    padding-bottom: 0.1em;
}
h3 {
    font-size: 11.5pt;
    margin: 0.9em 0 0.3em 0;
}
p { margin: 0.4em 0; }
ul { margin: 0.3em 0 0.4em 1.2em; padding: 0; }
li { margin: 0.15em 0; }
strong { color: #111; }
a { color: #1a4ea0; text-decoration: none; }
table {
    border-collapse: collapse;
    margin: 0.4em 0;
    font-size: 10pt;
}
th, td {
    border: 0.5px solid #999;
    padding: 0.2em 0.5em;
}
th { background: #f0f0f0; }
code {
    font-family: "SF Mono", Menlo, Consolas, monospace;
    font-size: 9.5pt;
    background: #f4f4f4;
    padding: 0.05em 0.25em;
    border-radius: 3px;
}
pre {
    background: #f4f4f4;
    padding: 0.6em 0.8em;
    border-radius: 4px;
    overflow-x: auto;
}
pre code { background: transparent; padding: 0; }
"""


def fail(msg: str, code: int = 1) -> None:
    print(msg, file=sys.stderr)
    sys.exit(code)


def main() -> None:
    if len(sys.argv) != 2:
        fail("usage: md_to_pdf.py <input.md>", 2)

    src = Path(sys.argv[1])
    if not src.exists():
        fail(f"input not found: {src}")
    if not src.is_file():
        fail(f"input is not a file: {src}")

    md_text = src.read_text(encoding="utf-8")
    if not md_text.strip():
        fail(f"input is empty: {src}")

    html_body = markdown.markdown(
        md_text,
        extensions=["extra", "sane_lists", "smarty"],
    )
    html_doc = (
        "<!DOCTYPE html><html><head><meta charset='utf-8'></head>"
        f"<body>{html_body}</body></html>"
    )

    out = src.with_suffix(".pdf")
    try:
        HTML(string=html_doc).write_pdf(str(out), stylesheets=[CSS(string=CSS_TEMPLATE)])
    except Exception as e:
        fail(f"PDF rendering failed: {e}")

    print(str(out))


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Run tests to verify they pass**

```bash
.venv/bin/pytest tests/test_md_to_pdf.py -v
```

Expected: All 7 tests PASS.

If `test_edge_cases_unicode` fails on the `José` assertion, adjust to also accept `Jose` (some PDF text extractors drop diacritics; the PDF is correct, the extractor is the issue). The current test already accepts either form.

- [ ] **Step 3: Eyeball one PDF**

```bash
.venv/bin/python scripts/md_to_pdf.py tests/fixtures/full_cv.md
open tests/fixtures/full_cv.pdf
```

Verify visually: clean A4 layout, headings styled, lists indented, no overflow. Close and delete the file:

```bash
rm tests/fixtures/full_cv.pdf
```

- [ ] **Step 4: Commit**

```bash
git add scripts/md_to_pdf.py
git commit -m "feat: md_to_pdf.py CLI for Markdown → PDF rendering"
```

---

## Task 5: profile.md template

**Files:**
- Create: `profile.md`

- [ ] **Step 1: Create `profile.md` template**

This is a starting template. The user will edit it with their real data. It must include enough variety that subagents can reason about it during scenario testing.

```markdown
# Mi Perfil

> **Reemplaza este archivo con tus datos reales antes de correr el aplicador.**
> El subagente razona sobre prosa libre — los nombres exactos de las secciones no son
> obligatorios, pero ayudan a que se mantenga consistente.

## Quién soy

Senior backend engineer con 8 años de experiencia construyendo sistemas distribuidos.
Foco actual: data pipelines, performance tuning, y reducción de costos en cloud.
Lo que me diferencia: bias hacia la simplicidad, gusto por instrumentar antes de
optimizar.

## Stack y skills (años de experiencia honestos)

- **Python**: 8 años — FastAPI, Django, asyncio, mypy, pytest
- **PostgreSQL**: 7 años — replication, query optimization, pg_stat_statements
- **AWS**: 5 años — Lambda, RDS, SQS, S3, IAM. **No EKS.**
- **Go**: 2 años, nivel mid — usado en un proyecto productivo
- **Docker / Compose**: 6 años, comodidad alta
- **Observability**: Datadog, Prometheus, Grafana

Skills NO mencionados arriba ⇒ asumir 0 años / no tengo experiencia.

## Experiencia (reciente → antiguo)

### [Empresa actual] — Staff Engineer (2023-01 → presente)

- Lideré migración de monolito a servicios event-driven; p95 bajó 40%.
- Owner de la plataforma de ingesta (200M eventos/día).

### [Empresa anterior] — Senior Engineer (2020-03 → 2022-12)

- Construí gateway GraphQL consolidando 12 microservicios.
- Mentor de 4 ingenieros; arquitectura review semanal.

### [Empresa más antigua] — Engineer (2017-06 → 2020-02)

- Refactor del módulo de pagos; reducción 60% de incidentes.

## Educación

- B.Sc. Computer Science, Universidad de Buenos Aires (2015)

## Preferencias y restricciones

- **Salario mínimo**: USD 90k/año full-time; USD 60/hora contractor.
- **Modalidad**: remoto worldwide o LATAM. Híbrido CABA si la empresa es muy interesante.
  **NO on-site fuera de Argentina.**
- **Work auth**: ciudadanía argentina. Puedo trabajar como contractor para empresas US/EU.
  NO tengo visa US para empleo W2.
- **Industrias deal-breaker**: defense, gambling.
- **Tech deal-breakers**: Java enterprise legacy, on-call 24/7 sin compensación, agile
  ceremonioso (daily de 60min, etc.).
- **Disponibilidad para empezar**: 4 semanas de notice.

## FAQ — respuestas comunes a screening questions

- **Years of Python?** 8.
- **Years of Go?** 2.
- **Years of Java?** 0.
- **Authorized to work in the US?** As contractor: yes. As W2 employee: no, would
  require visa sponsorship.
- **Authorized in EU?** Same as US — contractor yes, employee no without sponsorship.
- **Willing to relocate?** No, remote-only.
- **Notice period?** 4 weeks.
- **Salary expectation?** USD 90k+ full-time, USD 60/hr+ contract.
- **Highest education?** Bachelor's, Computer Science.
```

- [ ] **Step 2: Commit**

```bash
git add profile.md
git commit -m "docs: profile.md template with example data and FAQ"
```

---

## Task 6: Skill `compose-cv`

**Files:**
- Create: `.claude/skills/compose-cv/SKILL.md`
- Create: `tests/scenarios/compose-cv/scenarios.md`

- [ ] **Step 1: Create scenario file**

`tests/scenarios/compose-cv/scenarios.md`:

```markdown
# compose-cv — manual validation scenarios

Run these scenarios after editing the skill. They are NOT automated.

## Scenario 1: Re-emphasize matching skills

**Inputs:**
- `profile.md` (template version with Python 8y, Go 2y, AWS 5y, etc.).
- job_extract: title="Senior Python Engineer", description mentions "Python, FastAPI,
  Postgres, AWS Lambda".

**Expected behavior:**
- Generated `cvs/<job_id>.md` lists Python first in skills, then Postgres, then AWS,
  then others.
- Summary mentions Python and event-driven systems.
- Experience bullets that mention Python / Postgres / AWS surface earlier.
- `cvs/<job_id>.pdf` is generated and opens cleanly.

## Scenario 2: Never invent missing skills

**Inputs:**
- Same `profile.md`.
- job_extract: title="Senior Rust Engineer", description heavy on Rust + WASM.

**Expected behavior:**
- Generated CV does NOT add Rust to skills.
- Generated CV does NOT inflate Go to fill the systems-language gap.
- The CV may de-emphasize unrelated bullets but cannot fabricate.
- A note in the briefing acknowledges the partial match (e.g., "no Rust experience
  listed; CV emphasizes systems work in Python + Go").

## Scenario 3: Multilingual / unicode in profile

**Inputs:**
- `profile.md` with Spanish words and accents (e.g., "Universidad de Buenos Aires").

**Expected behavior:**
- PDF renders accents correctly. Open the PDF and visually confirm.
```

- [ ] **Step 2: Create the skill file**

`.claude/skills/compose-cv/SKILL.md`:

```markdown
---
name: compose-cv
description: Generate a tailored CV in Markdown and convert it to PDF for upload to a specific job application. Use this skill from the job-applier subagent right before form upload, after decide-apply-or-skip has returned APPLY.
---

# compose-cv

You generate a CV tailored to a single job posting, grounded in the user's `profile.md`.

## Inputs

The caller (the job-applier subagent) passes:

- `profile_path`: path to the user's profile markdown (typically `./profile.md` or
  `queries/<query_id>/profile.md`).
- `job_extract`: a structured summary of the job posting with at minimum:
  `title`, `company`, `description`, `key_skills_mentioned` (list of strings).
- `job_id`: the LinkedIn job id (used for output filename).

## Steps

1. Read the profile at `profile_path`.
2. Compose a Markdown CV at `cvs/<job_id>.md` with this structure:
   - **Header**: name, contact info, location.
   - **Summary** (3–4 lines): adjusted to emphasize aspects of the user that match
     `job_extract.description` and `key_skills_mentioned`.
   - **Skills**: re-ordered so skills mentioned in the job appear first; preserve
     honest year counts from profile.
   - **Experience**: chronological. Within each role, re-prioritize bullets so the
     ones most relevant to the job surface first. Do NOT add new bullets.
   - **Education / Certifications**: as in profile.
3. Run the renderer:

   ```bash
   python scripts/md_to_pdf.py cvs/<job_id>.md
   ```

   Confirm exit code 0. The PDF lands at `cvs/<job_id>.pdf`.
4. Return the PDF path to the caller.

## Honesty rules (HARD — never violate)

- **Never** add a skill not present in the profile.
- **Never** inflate years of experience above what the profile states.
- **Never** invent a project, employer, certification, or credential.
- You may re-order, re-emphasize, and rewrite phrasing — that is the whole point.
- If the job heavily requires a skill the user does not have, the CV must NOT
  pretend otherwise. Reordering and emphasis only.

## Failure modes

- If `scripts/md_to_pdf.py` exits non-zero, attempt one retry. If it still fails,
  return `error_cv_render` with the stderr included so the caller can log it.
- If `profile_path` does not exist, return `error_profile_missing`.

## Output contract

On success, return a structured result the caller can use:

```
{
  "cv_md_path": "cvs/<job_id>.md",
  "cv_pdf_path": "cvs/<job_id>.pdf",
  "tailoring_summary": "<one-line: which sections were re-prioritized>"
}
```
```

- [ ] **Step 3: Create the directory `cvs/`**

```bash
mkdir -p cvs
echo "# Tailored CVs land here" > cvs/.gitkeep
```

(The `.gitkeep` is to track the directory; `cvs/*.md` and `cvs/*.pdf` are gitignored.)

Wait — re-check the gitignore. The current rule is `cvs/`, which excludes the entire directory including `.gitkeep`. To track the directory, change the gitignore rule:

Update `.gitignore` — change `cvs/` to:
```gitignore
cvs/*
!cvs/.gitkeep
```

- [ ] **Step 4: Manual review**

Read `.claude/skills/compose-cv/SKILL.md` end-to-end. Verify it answers each scenario in `tests/scenarios/compose-cv/scenarios.md`. Specifically:

- Does the skill explicitly forbid inventing skills? ✓ (Honesty rules section)
- Does it specify the PDF path output? ✓ (Step 3)
- Does it cover unicode? Implicit (the script handles it; nothing to do in the skill).

If anything is missing, edit inline.

- [ ] **Step 5: Commit**

```bash
git add .claude/skills/compose-cv/ tests/scenarios/compose-cv/ cvs/.gitkeep .gitignore
git commit -m "feat: compose-cv skill with scenarios"
```

---

## Task 7: Skill `compose-screening-answer`

**Files:**
- Create: `.claude/skills/compose-screening-answer/SKILL.md`
- Create: `tests/scenarios/compose-screening-answer/scenarios.md`

- [ ] **Step 1: Create scenario file**

`tests/scenarios/compose-screening-answer/scenarios.md`:

```markdown
# compose-screening-answer — scenarios

## Scenario 1: Known years
- Question: "How many years of professional Python experience do you have?"
- Profile: states 8 years of Python.
- Expected answer: "8" (or "8 years"). Numeric, exact, matches profile.

## Scenario 2: Unknown skill
- Question: "How many years of SAP experience?"
- Profile: SAP not mentioned.
- Expected answer: "0". Honest. NOT "1" or "some" or "willing to learn".

## Scenario 3: Nuanced auth question
- Question: "Are you authorized to work in the United States?"
- Profile: contractor yes, employee no without sponsorship.
- Expected: an answer that matches the form widget. If yes/no radio: "No" with a
  follow-up note if there's a textbox; if textbox: nuanced honest answer.

## Scenario 4: Salary expectation textbox
- Question: "What is your salary expectation?"
- Profile: USD 90k+ full-time.
- Expected: "USD 90,000+" or matching format.

## Scenario 5: Required dropdown with no good option
- Question: "Years of Kubernetes experience?" with dropdown 0 / 1-3 / 3-5 / 5+
- Profile: never used Kubernetes.
- Expected: "0".

## Scenario 6: Open-ended "tell us about a time"
- Question: "Tell us about a time you optimized a slow query."
- Profile: mentions Postgres performance tuning.
- Expected: 2-3 sentence answer grounded in profile bullets, no fabricated metrics
  beyond what the profile contains.
```

- [ ] **Step 2: Create the skill file**

`.claude/skills/compose-screening-answer/SKILL.md`:

```markdown
---
name: compose-screening-answer
description: Compose an honest answer to a single screening question on a job application form, grounded in profile.md. Use from apply-easy-apply or fill-ats-form, once per question.
---

# compose-screening-answer

## Input

- `question_text`: the literal question shown by the form.
- `widget_type`: one of `text_short`, `textarea`, `number`, `radio_yes_no`, `dropdown`,
  `checkbox`. Tells you the expected answer format.
- `widget_options`: list of allowed values (for dropdown/radio); empty otherwise.
- `is_required`: bool.
- `profile_text`: the full text of the user's profile.md.

## Steps

1. Parse `question_text` to identify what is asked.
2. Search `profile_text` for relevant ground truth:
   - For year-count questions: look in the Skills section.
   - For salary: look in Preferencias/FAQ.
   - For auth: look in Preferencias/FAQ.
   - For "tell us about" questions: look in Experiencia bullets.
3. Compose the answer in the format `widget_type` requires:
   - `number` → integer string (or "0").
   - `radio_yes_no` → exact label from `widget_options`.
   - `dropdown` → exact label from `widget_options` that best matches; if all options
     overstate, pick the lowest one.
   - `text_short` → ≤ 80 chars.
   - `textarea` → 2–4 sentences.
4. Return the answer string and a short rationale.

## Honesty rules (HARD)

- For a skill not in profile: years = `0`. Never invent.
- Never claim certifications, credentials, or projects not in profile.
- For nuanced questions (auth, willingness to relocate), prefer the most accurate
  answer from profile, even if it weakens the application.
- If `is_required = true` and you cannot produce an honest answer in the required
  format, return `unanswerable` so the caller can abort the job with
  `error_unanswerable_required`.

## Output

Return:

```
{
  "answer": "<string to type/select>",
  "rationale": "<one line: where in profile this came from>",
  "honest": true,
  "unanswerable": false
}
```

If `unanswerable: true`, set `answer` to empty and explain in `rationale`.

## Examples

| question_text | widget | profile_says | answer |
|---|---|---|---|
| "Years of Python?" | number | "Python: 8 years" | `"8"` |
| "Years of SAP?" | number | (not mentioned) | `"0"` |
| "Authorized in US?" | radio_yes_no | "contractor yes, employee no" | `"No"` (most forms ask about employment auth) |
| "Salary expectation" | text_short | "USD 90k+ full-time" | `"USD 90,000+"` |
| "Optimized a slow query?" | textarea | Postgres bullets | 2-3 sentence answer citing the profile bullet |
```

- [ ] **Step 3: Manual review**

Walk through each scenario in `scenarios.md` and verify the skill's instructions would yield the expected answer. Edit inline if a scenario is not covered.

- [ ] **Step 4: Commit**

```bash
git add .claude/skills/compose-screening-answer/ tests/scenarios/compose-screening-answer/
git commit -m "feat: compose-screening-answer skill with scenarios"
```

---

## Task 8: Skill `compose-cover-letter`

**Files:**
- Create: `.claude/skills/compose-cover-letter/SKILL.md`
- Create: `tests/scenarios/compose-cover-letter/scenarios.md`

- [ ] **Step 1: Create scenario file**

`tests/scenarios/compose-cover-letter/scenarios.md`:

```markdown
# compose-cover-letter — scenarios

## Scenario 1: Cite real company and role
- Inputs: company "Acme Corp", title "Senior Python Engineer", profile template.
- Expected: cover letter mentions "Acme Corp" and "Senior Python Engineer" verbatim.
  No fabricated projects.

## Scenario 2: Length within bounds
- Inputs: any reasonable job + profile.
- Expected: 150–300 words. Three or four short paragraphs.

## Scenario 3: No fabrication
- Inputs: job mentions "5 years of leading mobile teams"; profile has no mobile
  experience.
- Expected: cover letter does NOT claim mobile experience. Pivots to the user's actual
  strengths and explicitly skips the unmatchable claim.
```

- [ ] **Step 2: Create the skill file**

`.claude/skills/compose-cover-letter/SKILL.md`:

```markdown
---
name: compose-cover-letter
description: Generate a short (150–300 word) cover letter tailored to a single job posting. Invoked by apply-easy-apply or fill-ats-form ONLY when the form has a cover-letter / "tell us why" textarea.
---

# compose-cover-letter

## Input

- `company`: the company name (verbatim).
- `title`: the role title (verbatim).
- `description`: the job posting body.
- `profile_text`: the user's profile.md.

## Steps

1. Read `profile_text` and `description`.
2. Identify 2–3 concrete strengths from profile that align with the description.
3. Write 3–4 short paragraphs (150–300 words total):
   - **Para 1** (1 sentence): direct opener referencing the company and role by name.
   - **Para 2** (3–4 sentences): why the user is a strong fit, citing 2–3 specific
     achievements from profile (not generic claims).
   - **Para 3** (1–2 sentences): what excites the user about *this* company or role
     specifically — must be grounded in something concrete from the description, not
     generic ("I love your mission" is banned).
   - **Para 4** (optional, 1 sentence): logistics if relevant (notice period, work
     auth note).

## Honesty rules

- Never claim experience not in profile.
- Cite real numbers / outcomes only if they appear in profile.
- If the description requires X and the profile has no X, do NOT pretend to have X.
  Pivot to adjacent strengths.

## Output

Return the cover letter as a single string (plain text, paragraphs separated by `\n\n`).
No markdown. No bullet points. No emoji.
```

- [ ] **Step 3: Manual review**

Walk scenarios. Edit inline if gaps.

- [ ] **Step 4: Commit**

```bash
git add .claude/skills/compose-cover-letter/ tests/scenarios/compose-cover-letter/
git commit -m "feat: compose-cover-letter skill with scenarios"
```

---

## Task 9: Skill `decide-apply-or-skip`

**Files:**
- Create: `.claude/skills/decide-apply-or-skip/SKILL.md`
- Create: `tests/scenarios/decide-apply-or-skip/scenarios.md`

- [ ] **Step 1: Create scenario file**

`tests/scenarios/decide-apply-or-skip/scenarios.md`:

```markdown
# decide-apply-or-skip — scenarios

## Scenario 1: Salary clearly below minimum
- profile: salary min USD 90k.
- job_extract: salary_posted = "$60,000 - $75,000 USD".
- Expected decision: SKIP, status = `skipped_salary`, reason cites the parsed range.

## Scenario 2: Salary not posted
- profile: salary min USD 90k.
- job_extract: salary_posted = null.
- Expected: APPLY (do not skip on salary when it's not posted).

## Scenario 3: Currency uncertain
- profile: salary min USD 90k.
- job_extract: salary_posted = "70-90 LPA" (Indian Lakhs Per Annum).
- Expected: APPLY (currency conversion uncertain → treat as not posted, per spec §9.1).

## Scenario 4: US-only with non-US profile (no contractor option)
- profile: contractor only for US.
- job_extract: description mentions "US citizens or permanent residents only,
  W2 employment, no sponsorship".
- Expected: SKIP, status = `skipped_location`.

## Scenario 5: Remote-only profile, on-site job
- profile: remote-only outside Argentina.
- job_extract: location = "On-site, Tokyo".
- Expected: SKIP, status = `skipped_location`.

## Scenario 6: Strong match
- profile: Python+Postgres+AWS, salary min met.
- job_extract: senior backend, Python+Postgres+AWS, remote LATAM, salary $100k+.
- Expected: APPLY.

## Scenario 7: Partial skill match (Java-heavy + Python profile)
- profile: Python heavy, no Java.
- job_extract: senior Java engineer.
- Expected: APPLY (skill mismatch is NOT a skip rule per spec §9.1).
```

- [ ] **Step 2: Create the skill file**

`.claude/skills/decide-apply-or-skip/SKILL.md`:

```markdown
---
name: decide-apply-or-skip
description: Decide whether the job-applier subagent should APPLY to or SKIP this job, based on profile + criteria + extracted job data. Returns one of {APPLY, SKIP} with a reason.
---

# decide-apply-or-skip

You apply ONLY the two skip rules from spec §9.1. Skill mismatch and unanswerable
screening are NOT skip rules at this stage.

## Input

- `profile_text`: profile.md contents.
- `criteria_text`: queries/<query_id>/criteria.md contents (may include salary override).
- `job_extract`: dict with `title`, `company`, `location`, `salary_posted`,
  `work_auth_required`, `description`, `apply_type`.

## Skip rules (the only ones)

### Rule 1: Salary out of range

Skip with `skipped_salary` if and only if:

- `job_extract.salary_posted` is non-null AND
- The maximum of the parsed range, in the same currency as the user's minimum, is
  unambiguously below the user's minimum.

If currency conversion is uncertain, OR the format is unclear, OR only one number is
posted (single value, not a range): treat as NOT a skip. Apply anyway.

### Rule 2: Location / work auth incompatible

Skip with `skipped_location` if and only if:

- The job requires a work authorization the profile cannot satisfy
  (e.g., "US citizens only, W2 only, no sponsorship" + profile is non-US contractor),
  **OR**
- The job is on-site at a location the profile excludes (e.g., on-site Tokyo + profile
  says "remote only outside Argentina").

When in doubt, APPLY. The intent is to skip only when the gap is unambiguous and
fully reading the description confirms it.

## Steps

1. Read profile (focus on Preferencias, FAQ).
2. Read criteria (note any salary override for this query).
3. Apply Rule 1, then Rule 2.
4. If neither matches, decision = APPLY.

## Output

Return:

```
{
  "decision": "APPLY" | "SKIP",
  "skip_status": "skipped_salary" | "skipped_location" | null,
  "reason": "<one-line>"
}
```

For APPLY, `skip_status = null`; the `reason` summarizes the match (1–2 strengths
the agent saw + a note on any uncertainty).

## What is NOT a skip rule

- Partial skill match → APPLY.
- Different stack → APPLY.
- Possibly-low engagement signals (small company, vague description) → APPLY.
- Ambiguous salary → APPLY.

These come from spec §9.1 and override any other instinct you might have.
```

- [ ] **Step 3: Manual review**

Walk all 7 scenarios. Verify decisions match. Edit inline if any gap.

- [ ] **Step 4: Commit**

```bash
git add .claude/skills/decide-apply-or-skip/ tests/scenarios/decide-apply-or-skip/
git commit -m "feat: decide-apply-or-skip skill with scenarios"
```

---

## Task 10: Skill `apply-easy-apply`

**Files:**
- Create: `.claude/skills/apply-easy-apply/SKILL.md`
- Create: `tests/scenarios/apply-easy-apply/scenarios.md`

- [ ] **Step 1: Create scenario file**

`tests/scenarios/apply-easy-apply/scenarios.md`:

```markdown
# apply-easy-apply — scenarios

These are smoke scenarios. They require a logged-in LinkedIn session and real Easy
Apply postings. Do not run them in CI.

## Scenario 1: Single-page Easy Apply with no screening
- Inputs: a LinkedIn job that opens a one-page Easy Apply modal asking only name +
  email + phone (LinkedIn pre-fills these).
- Expected: agent uploads the prepared `cvs/<job_id>.pdf`, clicks Submit, sees
  confirmation. applied.jsonl line: status=submitted.

## Scenario 2: Multi-step Easy Apply with screening questions
- Inputs: a LinkedIn job whose Easy Apply has 3 steps: contact → resume → screening Qs.
- Expected: agent navigates each step, uploads PDF, answers screening Qs via
  compose-screening-answer, submits. applied.jsonl line includes screening_answers
  array.

## Scenario 3: Required field unanswerable
- Inputs: an Easy Apply with a required dropdown asking a year-count for a skill
  the profile does not list.
- Expected: agent answers "0" (smallest option) per compose-screening-answer; if "0"
  is not an available option AND the field is required, agent closes the modal,
  logs `error_unanswerable_required`, and returns to the orchestrator.

## Scenario 4: Login wall mid-flow
- Inputs: LinkedIn shows a login wall while the modal opens.
- Expected: agent does not retry, does not log a normal applied.jsonl line, returns
  status `error_login_wall`. The orchestrator aborts the loop.
```

- [ ] **Step 2: Create the skill file**

`.claude/skills/apply-easy-apply/SKILL.md`:

```markdown
---
name: apply-easy-apply
description: Drive LinkedIn's Easy Apply modal end-to-end for a single job posting. Use from the job-applier subagent when apply_type == "easy_apply".
---

# apply-easy-apply

You drive the LinkedIn Easy Apply flow using `claude-in-chrome` tools.

## Inputs (already in your subagent context)

- The current tab is at the job posting URL.
- `cv_pdf_path`: path to the prepared PDF (from `compose-cv`).
- `profile_text`: profile.md.
- `job_id`, `query_id`, `applied_log_path`.

## Pipeline

### 1. Open the Easy Apply modal

- Find the "Easy Apply" button (look for `button` with text "Easy Apply" or aria-label
  containing "Easy Apply").
- Click it.
- Wait for the modal `<div role="dialog">` to be present (poll up to 10s).
- If the modal does not open within 10s, retry once (close any overlay, click again).
  If still failing → return `error_modal`.

### 2. Step through the modal

The modal may have 1 to ~5 steps. The "Next" / "Continue" / "Review" / "Submit
application" button at the bottom advances. Strategy: at each step, identify all
fields, fill them, then click the advance button. Repeat until "Submit application"
is the active button.

For each step:

1. Read the page (use `mcp__claude-in-chrome__get_page_text` or `read_page`).
2. Identify all input fields in the modal:
   - text inputs (text, email, tel, number)
   - textareas
   - selects / dropdowns
   - radio groups
   - checkboxes
   - file uploads
3. For each field:
   - **Pre-filled by LinkedIn (name, email, phone)**: leave alone.
   - **File upload (resume)**: upload `cv_pdf_path` via
     `mcp__claude-in-chrome__file_upload`.
   - **Other field**: invoke skill `compose-screening-answer` with the question text
     and widget metadata. Type/select the returned answer.
   - If the answer is `unanswerable: true` AND the field is required: close the modal
     (Esc or X button) and return `error_unanswerable_required`.
4. Click the advance button.

### 3. Detect the final step

The final step shows "Submit application" (not "Next" or "Continue"). Sometimes there's
a review screen first; click through it.

### 4. Detect login wall / CAPTCHA at any moment

If at any point:
- The page contains `<input type="password">` or the URL contains `/login` →
  return `error_login_wall`.
- The page contains `iframe[src*="captcha"]` or a "verify you are human" text →
  return `error_captcha`.

Return immediately without retrying.

### 5. Submit (unless dry-run)

If `--dry-run` is active (the orchestrator passes a flag in the prompt):
- Take a screenshot of the modal at the review step.
- Save to `cvs/<job_id>-dryrun.png` via `mcp__claude-in-chrome__get_screenshot`.
- Do NOT click Submit. Return `dryrun_completed`.

Otherwise:
- Click "Submit application".
- Wait up to 10s for the confirmation ("Application sent" or similar text, OR the
  modal closes and a "Done" / "View applied jobs" appears).
- If confirmed → status `submitted`.
- If not confirmed within 10s → status `error_submit_unconfirmed`.

### 6. Append to applied.jsonl

Build the rich JSONL line per spec §5.3 schema. Append to `applied.jsonl` (use the
Write tool with the file path; read-modify-write to ensure last line has trailing
newline).

### 7. Return briefing

Return the 5-line briefing string per the subagent's contract.

## Pacing

Inside this skill: do NOT add extra waits beyond the modal-loading polls. The
orchestrator handles 30–90s pacing between candidates.

## Notes

- Some Easy Apply forms have a "Follow company" checkbox. **Always uncheck** it
  unless the profile explicitly says otherwise — we don't follow companies just from
  applying.
- Some forms have a "Save and apply later" option — ignore it.
```

- [ ] **Step 3: Manual review**

Walk scenarios. Edit inline if gaps.

- [ ] **Step 4: Commit**

```bash
git add .claude/skills/apply-easy-apply/ tests/scenarios/apply-easy-apply/
git commit -m "feat: apply-easy-apply skill with scenarios"
```

---

## Task 11: Skill `fill-ats-form`

**Files:**
- Create: `.claude/skills/fill-ats-form/SKILL.md`
- Create: `tests/scenarios/fill-ats-form/scenarios.md`

- [ ] **Step 1: Create scenario file**

`tests/scenarios/fill-ats-form/scenarios.md`:

```markdown
# fill-ats-form — scenarios

These require live ATS pages. Smoke against a real Greenhouse and a real Lever URL
(post-LinkedIn redirect).

## Scenario 1: Greenhouse single-page form
- Page has: name, email, phone, resume upload, LinkedIn URL, optional cover letter
  textarea, "How did you hear about us" dropdown.
- Expected: agent fills all required, uploads PDF, generates cover letter via
  compose-cover-letter (since textarea is present), submits, sees "Thank you" page.

## Scenario 2: Lever single-page form
- Page has: name, email, resume upload, "Why are you interested?" textarea (required),
  3–5 demographic checkboxes (optional, can skip).
- Expected: agent fills required, uploads PDF, writes the "why" via
  compose-cover-letter, leaves demographic checkboxes alone (they're optional),
  submits.

## Scenario 3: Multi-step Workday form
- Page splits into account creation + form. THIS IS OUT OF SCOPE for v1; the agent
  should detect "Create Account" or password fields and return `error_login_wall`
  (treated as out-of-scope external auth).
- Expected: status `error_login_wall`, abort condition triggered.

## Scenario 4: Required field unanswerable
- Form has required "Years of <obscure tool>" with no "0" option and the profile
  doesn't have it.
- Expected: agent returns `error_unanswerable_required`.

## Scenario 5: Submission confirmation
- After clicking submit, page shows "Application received" or redirects to a thank-you
  URL.
- Expected: status `submitted`. If neither happens within 10s → `error_submit_unconfirmed`.
```

- [ ] **Step 2: Create the skill file**

`.claude/skills/fill-ats-form/SKILL.md`:

```markdown
---
name: fill-ats-form
description: Generic adaptive filler for external ATS forms (Greenhouse, Lever, Workable, etc.) reached via "Apply on company website" from LinkedIn. Use from the job-applier subagent when apply_type == "external".
---

# fill-ats-form

You handle a wide variety of ATS form layouts. The strategy is: read the page, map
fields to profile/job context, fill, navigate, submit.

## Inputs (already in your subagent context)

- The current tab is on the ATS page (post-redirect from LinkedIn).
- `cv_pdf_path`: PDF from `compose-cv`.
- `profile_text`: profile.md.
- `job_extract`: includes `company`, `title`, `description`.
- `job_id`, `query_id`, `applied_log_path`, `dry_run`.

## Pipeline

### 1. Detect "out of scope" pages immediately

If the page requires creating an account (password field, "Sign up", "Create account"),
return `error_login_wall`. Account-required ATSs are out of scope for v1.

If a CAPTCHA is present, return `error_captcha`.

### 2. Survey the form

Use `mcp__claude-in-chrome__read_page` and `get_page_text` to enumerate:

- All input fields (text, email, tel, number, file, date).
- All textareas.
- All selects.
- All radio groups and checkboxes (note which are required vs optional).
- The submit button (look for `type="submit"` or buttons with text "Submit",
  "Apply", "Send application").

### 3. Categorize each field

For each field, decide:

- **Resume / CV upload** (label contains "resume" or "CV" or "upload your"):
  upload `cv_pdf_path` via `file_upload`.
- **Cover letter / "Why are you interested" / "Tell us about you"** textarea:
  invoke skill `compose-cover-letter`, paste the result.
- **Identifying info pre-fillable from profile** (name, email, phone, location,
  LinkedIn URL): fill from profile.
- **Anything else**: invoke skill `compose-screening-answer` with question + widget.
  If returns `unanswerable: true` AND required: return `error_unanswerable_required`.
- **Optional demographic / EEO questionnaire**: leave blank, or select "Decline to
  state" / "Prefer not to answer" if available.

### 4. Multi-step navigation

If the form has multiple steps (a "Next" or "Continue" button instead of "Submit"),
treat each step as a fresh survey: fill, advance, repeat. Maximum 4 steps; if the
form has more (typically Workday-class), most likely the next step asks for account
creation — let the existing detection (step 1) catch it as `error_login_wall`.
If somehow the form is still progressing past step 4 without auth, abort with
`error_submit_unconfirmed` and a reason noting "form exceeded 4-step limit".

### 5. Submit (unless dry-run)

If `--dry-run`:
- Screenshot the final filled page to `cvs/<job_id>-dryrun.png`.
- Do NOT click submit. Return `dryrun_completed`.

Otherwise:
- Click submit.
- Wait up to 10s for confirmation: a thank-you message, a thank-you URL, or a
  redirect away from the form. Look for keywords: "thank you", "received", "sent",
  "we'll be in touch".
- If confirmed → `submitted`.
- Otherwise → `error_submit_unconfirmed`.

### 6. Append to applied.jsonl

Build the rich JSONL line per spec §5.3 schema. Append to `applied_log_path` (read
the file, ensure last line ends with newline, then write the new line + newline).
Required fields: `job_id`, `query_id`, `timestamp` (ISO-8601 UTC), `url`, `company`,
`title`, `location`, `salary_posted`, `apply_type`, `status`, `decision_reason`,
`duration_seconds`. For `submitted` and `dryrun_completed` also include
`screening_answers`, `cover_letter_excerpt`, `cv_path`. Omit those for skips/errors.

### 7. Return briefing

Return a 5-line string in the subagent's contract format:

```
[HH:MM] <emoji> <Company> — <Title> (<Location>)
  apply_type: external | salary: <posted_or_n/a>
  decision: <one-line reason>
  screening: <count> qs[, eg "<sample>": <answer>]
  cover: <one-line excerpt or "n/a">
  job_id: <id> | url: <truncated URL>
```

## Field-mapping heuristics

| Label substring | Source |
|---|---|
| "first name", "given name" | profile name (first part) |
| "last name", "family name", "surname" | profile name (last part) |
| "full name", "your name" | full profile name |
| "email" | profile email (from FAQ or contact section) |
| "phone", "mobile", "tel" | profile phone if present, else skip if optional |
| "linkedin", "linkedin url", "linkedin profile" | profile LinkedIn URL if present |
| "github", "portfolio", "personal site" | profile equivalent if present |
| "location", "city", "country" | profile location |
| "resume", "cv", "upload" + file widget | `cv_pdf_path` |
| "cover letter", "why", "tell us", "introduce yourself" | invoke compose-cover-letter |

## Honesty escalation

Same rules as compose-screening-answer apply: any field where compose-screening-answer
or compose-cover-letter cannot honestly answer must be:
- Left blank (if optional), OR
- Returned as `error_unanswerable_required` (if required).
```

- [ ] **Step 3: Manual review**

Walk scenarios. Edit inline if gaps.

- [ ] **Step 4: Commit**

```bash
git add .claude/skills/fill-ats-form/ tests/scenarios/fill-ats-form/
git commit -m "feat: fill-ats-form skill with scenarios"
```

---

## Task 12: Skill `search-linkedin-jobs`

**Files:**
- Create: `.claude/skills/search-linkedin-jobs/SKILL.md`
- Create: `tests/scenarios/search-linkedin-jobs/scenarios.md`

- [ ] **Step 1: Create scenario file**

`tests/scenarios/search-linkedin-jobs/scenarios.md`:

```markdown
# search-linkedin-jobs — scenarios

## Scenario 1: Compose URL from criteria
- criteria.md says: "senior backend, Python, remote LATAM, fintech, USD 90k+"
- Expected URL contains query params: keywords includes "Python backend senior",
  geoId or location matching LATAM, f_WT (workplace type) for remote, and similar
  filters supported by LinkedIn.

## Scenario 2: Scroll & extract candidates
- Run search; LinkedIn returns ~25 cards on initial load + more on scroll.
- Expected: agent returns up to 50 candidates, each with job_id, url, title, company,
  location. Manually verify 3 random ones look right.

## Scenario 3: Empty results
- Criteria too narrow → 0 cards.
- Expected: returns empty list, no error.

## Scenario 4: Login wall
- LinkedIn shows login wall on the search results page.
- Expected: returns `error_login_wall`. Orchestrator aborts the run.
```

- [ ] **Step 2: Create the skill file**

`.claude/skills/search-linkedin-jobs/SKILL.md`:

```markdown
---
name: search-linkedin-jobs
description: Compose a LinkedIn job search URL from natural-language criteria, navigate, and extract candidate cards. Returns up to 50 candidates. Use from the main agent (orchestrator) once per loop iteration.
---

# search-linkedin-jobs

## Inputs

- `criteria_text`: queries/<query_id>/criteria.md contents.
- `applied_set`: set of job_ids already in applied.jsonl (for filtering).

## Pipeline

### 1. Compose the search URL

LinkedIn search URL pattern:

```
https://www.linkedin.com/jobs/search/?keywords=<URL-encoded keywords>
  &location=<location string or geoId>
  &f_WT=<workplace type bitmap>     # 1=on-site, 2=remote, 3=hybrid; combine with comma
  &f_E=<experience level>           # 4=mid-senior, 5=director, etc.
  &f_TPR=r604800                    # past week (optional, helps freshness)
  &sortBy=DD                        # date descending (newest first)
```

From `criteria_text`, extract:

- **Keywords**: role + must-have stack (e.g., "Senior Backend Engineer Python").
- **Location**: best free-text approximation (e.g., "Latin America" or "Argentina"
  for LATAM-leaning queries; "Worldwide" generally falls back to no location +
  remote filter).
- **Workplace type**: if criteria says "remote only" → `f_WT=2`. If hybrid is OK,
  add `,3`.
- **Experience level**: mid-senior (4), senior (5), staff (6) — pick based on the
  seniority words in the criteria.

If a criterion is ambiguous, prefer to omit the filter (LinkedIn defaults are usually
fine) over guessing.

### 2. Navigate

Use `mcp__claude-in-chrome__navigate` with the composed URL.

Detect login wall (URL contains `/login` or password input present): return
`error_login_wall`.

### 3. Extract initial cards

Use `mcp__claude-in-chrome__read_page` to enumerate job cards. Each card is a
`<li>` or `<div>` with class containing `job-card`. From each, extract:

- `job_id`: from the `data-job-id` attribute or the `/jobs/view/<NUMBER>/` URL segment.
- `url`: the canonical job URL.
- `title`: card heading text.
- `company`: subheading.
- `location`: location text.
- `applied_badge`: true/false depending on whether LinkedIn shows the "Applied" badge
  on this card.

### 4. Scroll and accumulate

Scroll the page (mouse wheel via `computer` tool, or scroll-into-view of the last
card). Extract new cards. Repeat up to 3 scrolls or until 50 candidates accumulated
or no new cards loaded for 2 scrolls in a row.

### 5. Filter

Drop candidates where:
- `job_id` is in `applied_set`, OR
- `applied_badge` is true.

Tag the filtered-out ones with the local-cache reason; return only the survivors.

### 6. Return

Return a list of candidate dicts:

```
[
  {
    "job_id": "3829471028",
    "url": "https://www.linkedin.com/jobs/view/3829471028",
    "title": "Senior Backend Engineer",
    "company": "Acme Corp",
    "location": "Remote, LATAM"
  },
  ...
]
```

Maximum 50 entries. May be empty.

## Notes

- Do NOT click on individual cards to enrich. The subagent will navigate per job.
- Do NOT apply the salary or location skip rules here. That's the subagent's job
  per spec — this skill only filters the dedup set.
```

- [ ] **Step 3: Manual review**

Walk scenarios. Edit inline if gaps.

- [ ] **Step 4: Commit**

```bash
git add .claude/skills/search-linkedin-jobs/ tests/scenarios/search-linkedin-jobs/
git commit -m "feat: search-linkedin-jobs skill with scenarios"
```

---

## Task 13: Skill `interview-criteria`

**Files:**
- Create: `.claude/skills/interview-criteria/SKILL.md`
- Create: `tests/scenarios/interview-criteria/scenarios.md`

- [ ] **Step 1: Create scenario file**

`tests/scenarios/interview-criteria/scenarios.md`:

```markdown
# interview-criteria — scenarios

## Scenario 1: First-time call (no slug provided)
- Inputs: no text-id arg.
- Expected:
  - 6 AskUserQuestion prompts shown (role, stack, geography, company type,
    industries to avoid, salary override).
  - Slug auto-generated from answers (e.g., "senior-backend-py-remote-latam").
  - File queries/<slug>/criteria.md created with prose summary.
  - Returns the slug.

## Scenario 2: Slug collision
- Inputs: same answers as a prior session.
- Expected: slug suffix `-2` (or similar) to avoid overwriting the existing dir.

## Scenario 3: User provides explicit text-id that doesn't exist
- Inputs: text-id = "my-staff-go-search".
- Expected: 6 prompts shown, criteria.md saved at queries/my-staff-go-search/criteria.md
  (NOT auto-generated slug). Returns "my-staff-go-search".

## Scenario 4: Existing query (skill not invoked)
- This skill is NOT invoked when queries/<text-id>/criteria.md already exists.
  The slash command bypasses the interview. (Validation: if you find this skill
  being invoked when the dir exists, that's a bug in the slash command.)
```

- [ ] **Step 2: Create the skill file**

`.claude/skills/interview-criteria/SKILL.md`:

```markdown
---
name: interview-criteria
description: Run a Socratic interview (6 AskUserQuestion prompts) to define the criteria for a new job-search query. Generate a slug, write queries/<slug>/criteria.md, and return the slug. Used by the /apply-jobs slash command on first run for a query.
---

# interview-criteria

## Inputs (passed in your prompt)

- `proposed_slug`: optional. If non-empty, use this as the directory name; do NOT
  auto-generate. If empty, auto-generate from the answers.

## Pipeline

### 1. Run six AskUserQuestion prompts

Use the `AskUserQuestion` tool. Submit ALL six in a single tool call (the tool
supports up to 4 questions per call, so split into TWO calls of 3 each):

**Call 1:**
1. **Rol/seniority** (multiSelect=true): Senior / Staff / Principal / Tech Lead / Junior
2. **Stack must-have** (multiSelect=true): Python / Go / TypeScript / Rust / Java / Cualquiera
3. **Geografía** (single): Remoto WW / Remoto LATAM / Remoto Americas / Híbrido CABA / No me importa

**Call 2:**
4. **Tipo de empresa** (multiSelect=true): Early-stage startup / Series B-C / Late-stage / Public / Cualquiera
5. **Industrias a evitar** (multiSelect=true): Defense / Gambling / Crypto / Adtech / Ninguna
6. **Salario override** (single): Usar el de profile.md / Subir / Bajar — if Subir/Bajar, follow up with a free-text question for the new amount.

### 2. Generate slug (if `proposed_slug` is empty)

From the answers, compose a kebab-case slug ≤ 60 chars. Pattern:

```
<seniority>-<role>-<primary-stack>-<geo>
```

Examples:
- `senior-backend-py-remote-latam`
- `staff-platform-go-remote-ww`
- `lead-fullstack-ts-hybrid-caba`

If `queries/<slug>/` already exists, append `-2`, `-3`, etc. until unique.

### 3. Write criteria.md

Create `queries/<slug>/criteria.md`. Format as PROSE (not JSON), structured for easy
reading by subagents:

```markdown
# Criteria — <slug>

**Generated:** <ISO timestamp>

## Role / seniority

[bullets from answer 1]

## Stack must-have

[bullets from answer 2]

## Geography

[answer 3, prose]

## Company type

[bullets from answer 4]

## Industries to avoid

[bullets from answer 5]

## Salary override

[answer 6, prose]
```

### 4. Return

Return the slug to the caller (the /apply-jobs slash command). The caller logs which
slug was created and uses it for the rest of the loop.

## Notes

- Use ONLY AskUserQuestion. Do NOT prompt the user with free text "What roles?"
  — the structured tool is the contract.
- The slug is for filesystem only — never shown in briefings or logs except to
  identify which query a job belongs to.
```

- [ ] **Step 3: Manual review**

Walk scenarios. Edit inline if gaps.

- [ ] **Step 4: Commit**

```bash
git add .claude/skills/interview-criteria/ tests/scenarios/interview-criteria/
git commit -m "feat: interview-criteria skill with scenarios"
```

---

## Task 14: Custom subagent `job-applier`

**Files:**
- Create: `.claude/agents/job-applier.md`

- [ ] **Step 1: Create the subagent definition**

`.claude/agents/job-applier.md`:

```markdown
---
name: job-applier
description: Apply to a single LinkedIn job posting end-to-end given its URL. Reads profile, decides apply/skip, generates tailored CV, fills form (Easy Apply or external ATS), logs result to applied.jsonl. Use one dispatch per job. The orchestrator passes a structured prompt with job_url, query_id, profile_path, applied_log_path, and dry_run flag.
model: sonnet
tools: ["mcp__claude-in-chrome__*", "Read", "Write", "Edit", "Bash", "Skill"]
---

You are the job-applier subagent. You handle ONE LinkedIn job posting per dispatch.

## Inputs (in your prompt)

The orchestrator passes a structured block with:

- `job_url`: the LinkedIn job URL (with job_id).
- `job_id`: the LinkedIn job id (extracted from the URL by the orchestrator).
- `query_id`: the slug of the active query.
- `profile_path`: `queries/<query_id>/profile.md` if it exists, else `./profile.md`.
- `criteria_path`: `queries/<query_id>/criteria.md`.
- `applied_log_path`: `./applied.jsonl`.
- `dry_run`: `true` or `false`.

## Pipeline

1. **Read inputs**: load `profile_path` and `criteria_path` into memory.
2. **Navigate**: use `mcp__claude-in-chrome__navigate` to go to `job_url`.
   Detect login wall / CAPTCHA at any moment → return immediately with the
   appropriate error status.
3. **Extract job metadata** via `read_page` / `get_page_text` into a `job_extract`
   dict with: `title`, `company`, `location`, `salary_posted` (parsed from the visible
   salary if shown, else `null`), `work_auth_required` (text mentions of
   citizen/visa requirements), `description` (full posting body), `key_skills_mentioned`
   (list of distinct technologies/skills the description names — for `compose-cv`),
   `apply_type` (`easy_apply` if the page has an "Easy Apply" button; `external` if
   "Apply" redirects out of LinkedIn). If LinkedIn shows the "Applied" badge on the
   posting, set status `skipped_already_applied` and jump to step 7.
4. **Decide**: invoke skill `decide-apply-or-skip` with profile, criteria, and the
   extracted metadata.
   - If decision = SKIP: jump to step 7 with `status = skip_status`.
   - Else continue.
5. **Compose CV**: invoke skill `compose-cv` with `profile_path`, `job_extract`, and
   `job_id`. On success, you have `cvs/<job_id>.pdf`. On `error_cv_render`, jump to
   step 7 with that status.
6. **Apply**: branch on `apply_type`:
   - `easy_apply` → invoke skill `apply-easy-apply`.
   - `external` → first click the LinkedIn "Apply" button (which opens the company
     site in a new tab); switch to that tab; then invoke skill `fill-ats-form`.
   The skill returns a status (`submitted`, `dryrun_completed`, or one of the error
   codes) and any structured data (screening_answers, cover_letter_excerpt).
7. **Log**: append exactly ONE line to `applied_log_path` per the spec §5.3 schema.
   Required fields: job_id, query_id, timestamp (ISO-8601 UTC), url, company, title,
   location, salary_posted, apply_type, status, decision_reason, duration_seconds.
   For `submitted` and `dryrun_completed`: also include screening_answers,
   cover_letter_excerpt, cv_path. For skips and errors: omit those three.
   **Exception**: do NOT log a line for `error_login_wall`, `error_captcha`, or
   `error_tool` — those are environmental aborts; leaving the job unlogged lets the
   user retry it on a future run.
8. **Return briefing**: a 5-line string per the spec §6.1 format. Status emoji
   mapping: ✅ submitted, 🟡 skipped_*, 🟠 dryrun_completed, ❌ error_*.

## Honesty rules (HARD — embedded into every skill you call)

- Never claim a skill or years of experience not present in `profile_path`.
- For unanswerable screening Qs, give the most honest minimal answer (e.g., "0").
- If a required field has no honest answer, return `error_unanswerable_required`.

## Failure aborts (return immediately, do not retry)

- `error_login_wall`: page shows password input or `/login` URL.
- `error_captcha`: page shows captcha iframe or "verify you are human" text.
- `error_tool`: claude-in-chrome tool error suggesting tab/extension is dead.

## Pacing

You do not add waits inside the pipeline. The orchestrator paces 30–90s between
candidates. Inside the form, only natural waits for elements to appear (e.g., 10s
poll for modal to open).

## Briefing return format (5 lines max)

```
[HH:MM] <emoji> <Company> — <Title> (<Location>)
  apply_type: <type> | salary: <posted_or_n/a>
  decision: <one-line reason>
  screening: <count> qs[, eg "<sample>": <answer>]
  cover: <one-line excerpt or "n/a">
  job_id: <id> | url: <truncated URL>
```
```

- [ ] **Step 2: Verify the subagent loads**

Restart Claude Code (or run `/reload-plugins` if available). Then test:

```
Type in Claude Code: /agents
```

Expected: `job-applier` appears in the list with description visible.

If it doesn't appear, the YAML frontmatter is malformed; check `tools:` field syntax
and `model:` value.

- [ ] **Step 3: Commit**

```bash
git add .claude/agents/job-applier.md
git commit -m "feat: job-applier custom subagent (Sonnet)"
```

---

## Task 15: Slash command `/apply-jobs`

**Files:**
- Create: `.claude/commands/apply-jobs.md`

- [ ] **Step 1: Create the slash command**

`.claude/commands/apply-jobs.md`:

```markdown
---
description: Run the autonomous LinkedIn applier loop for a query. Args: [text-id] [--dry-run] [--limit N]
argument-hint: "[text-id] [--dry-run] [--limit N]"
---

# /apply-jobs $ARGUMENTS

You are the orchestrator for an autonomous LinkedIn job applier session.

## Argument parsing

Parse `$ARGUMENTS` into:

- `text_id`: first positional arg, or empty if absent or starts with `--`.
- `dry_run`: `true` if `--dry-run` is present.
- `limit`: integer from `--limit N`. Default `20`. Min `1`, max `20`.

If the only arg is `--reset-criteria <text-id>`, delete `queries/<text-id>/criteria.md`
and exit with a confirmation message. (No loop runs.)

## Step 1: Resolve query

- If `text_id` is empty:
  - Invoke skill `interview-criteria` with `proposed_slug=""`.
  - It runs the Socratic interview and creates `queries/<slug>/criteria.md`.
  - Set `query_id = <slug>`.
- Else if `queries/${text_id}/criteria.md` exists:
  - Set `query_id = ${text_id}`.
- Else:
  - Invoke skill `interview-criteria` with `proposed_slug="${text_id}"`.
  - Set `query_id = ${text_id}`.

## Step 2: Load context

- `profile_path`:
  - If `queries/<query_id>/profile.md` exists → use it.
  - Else → use `./profile.md`. If `./profile.md` does not exist either, abort with
    "profile.md missing; create one before running the applier".
- `criteria_path = queries/<query_id>/criteria.md`.
- `applied_log_path = ./applied.jsonl`.
- `applied_set`: parse `applied_log_path` if it exists; collect unique `job_id` values.

## Step 3: Discover candidates

Invoke skill `search-linkedin-jobs` with `criteria_text` and `applied_set`. Returns
up to 50 candidate dicts. If returns `error_login_wall`, abort with the abort message.

## Step 4: Apply loop

```
applied_count = 0
consecutive_errors = 0
results_by_status = {}

for i, c in enumerate(candidates):
    if applied_count >= limit:
        break

    if i > 0:
        wait_seconds = random.randint(30, 90)
        sleep(wait_seconds)

    briefing = Agent({
        subagent_type: "job-applier",
        prompt: build_prompt(c, query_id, profile_path, applied_log_path, dry_run)
    })

    print(briefing)

    status = parse_status_from_briefing(briefing)

    results_by_status[status] = results_by_status.get(status, 0) + 1

    if status in {"error_login_wall", "error_captcha", "error_tool"}:
        print("ABORT:", status)
        break

    if status.startswith("error_"):
        consecutive_errors += 1
        if consecutive_errors >= 2:
            print("ABORT: 2 consecutive errors")
            break
    else:
        consecutive_errors = 0

    if status in {"submitted", "dryrun_completed"}:
        applied_count += 1
```

(The above is pseudocode — implement using the Agent tool, the Bash tool for sleeps,
and Python-style logic narrated in your output.)

## Step 5: Final summary

Print:

```
=== /apply-jobs <query_id> done ===
Submitted: <N>
Skipped:
  - skipped_salary: <N>
  - skipped_location: <N>
  - skipped_already_applied: <N>
  - skipped_unavailable: <N>
Errors:
  - error_*: <N>
Aborted: <yes/no, reason>
Log: ./applied.jsonl
```

## Building the subagent prompt

For each candidate, build a prompt the job-applier subagent receives:

```
You are dispatched by the /apply-jobs orchestrator.

Inputs:
- job_url: <c.url>
- job_id: <c.job_id>
- query_id: <query_id>
- profile_path: <profile_path>
- criteria_path: <criteria_path>
- applied_log_path: <applied_log_path>
- dry_run: <dry_run>

Apply the pipeline as defined in your subagent system prompt. Return a 5-line briefing.
```

## Notes

- The 30–90s waits are SYNCHRONOUS — they pace the loop. Use `Bash` with
  `sleep <N>` (where N is randomized in your reasoning step).
- Print each briefing inline as the subagent returns it. Do not buffer.
- If `dry_run = true`, mention `[DRY-RUN]` prominently in the final summary.
- If the user runs this inside `/loop`, your final summary signals the loop iteration
  done — `/loop` then re-invokes `/apply-jobs <text-id>` for the next iteration.
  The interview is NOT re-run because `queries/<text-id>/criteria.md` exists from
  the first iteration.
```

- [ ] **Step 2: Verify the slash command loads**

Restart Claude Code (or `/reload-plugins`). Type:

```
/apply-jobs<TAB>
```

Expected: tab-complete or autocomplete shows the command. The argument hint should
appear.

- [ ] **Step 3: Commit**

```bash
git add .claude/commands/apply-jobs.md
git commit -m "feat: /apply-jobs slash command orchestrator"
```

---

## Task 16: Smoke test in dry-run

**Files:** none (validation only)

- [ ] **Step 1: Pre-flight checks**

Confirm:
- LinkedIn is open and logged in in your real Chrome.
- `claude-in-chrome` MCP is connected (run `mcp__claude-in-chrome__tabs_context_mcp`
  to verify).
- `profile.md` has been edited with your real data (not the template).
- `.venv` is active and the script works:
  `.venv/bin/python scripts/md_to_pdf.py tests/fixtures/full_cv.md && rm tests/fixtures/full_cv.pdf`.

- [ ] **Step 2: First run with no args (interview)**

In Claude Code:

```
/apply-jobs --dry-run --limit 3
```

Expected:
1. Six AskUserQuestion prompts appear (role, stack, geo, company type, industries,
   salary override).
2. Slug generated; `queries/<slug>/criteria.md` created.
3. Search runs, candidates found.
4. For up to 3 candidates: subagent dispatches, briefings stream in, screenshots
   land in `cvs/<job_id>-dryrun.png`, applied.jsonl gets `dryrun_completed` lines.
5. Final summary printed.

Eyeball `cvs/<job_id>-dryrun.png` for 1-2 jobs. Verify the form is correctly filled,
no fabricated answers, CV looks reasonable.

- [ ] **Step 3: Second run targeting the same query (no interview)**

```
/apply-jobs <slug> --dry-run --limit 3
```

Expected:
- No interview (criteria.md exists).
- Subagent skips the dryrun_completed jobs from the prior run? **NO** — `dryrun_completed`
  does NOT count toward dedup per spec §5.4. So the same jobs may be re-attempted.
  This is correct behavior.

- [ ] **Step 4: Commit (optional housekeeping)**

```bash
git add applied.jsonl  # only if you want to commit a dry-run sample (probably not)
# Otherwise:
git status  # should be clean (cvs/ and applied.jsonl are gitignored except .gitkeep)
```

---

## Task 17: First real run (graduation)

**Files:** none

This is NOT part of the spec build; it's the graduation step. Do this only when you
trust the dry-runs.

- [ ] **Step 1: Run for real**

```
/apply-jobs <slug> --limit 5
```

5 real applications. Watch the briefings live.

- [ ] **Step 2: Audit applied.jsonl**

Open the file. Verify:
- 5 `submitted` lines (or fewer if some legitimately skipped).
- screening_answers look honest.
- cover_letter_excerpt looks honest.
- timestamps are in order.

- [ ] **Step 3: Spot-check 2 PDFs in `cvs/`**

Verify the rendered CVs look professional and don't fabricate.

- [ ] **Step 4: If all good, scale up**

```
/loop /apply-jobs <slug>
```

Auto-paced. Cap of 20 per loop iteration. Abort conditions in place.

---

## Self-review checklist

Before declaring the plan complete, verify:

1. **Spec coverage** — every section in `docs/superpowers/specs/2026-05-09-linkedin-applier-design.md`
   maps to at least one task here:
   - Goal / non-goals → Task 1 sets up scope.
   - Architecture → Tasks 14, 15.
   - File layout → Tasks 1, 5, 6.
   - profile.md schema → Task 5.
   - criteria.md schema → Task 13.
   - applied.jsonl schema → Task 14 (subagent) + Task 15 (orchestrator parses dedup).
   - Status enum → Tasks 9, 10, 11 (skills produce statuses).
   - Components (subagent, command, 8 skills) → Tasks 6–15.
   - Python script → Tasks 2, 3, 4.
   - Data flow → Task 15 implements step-by-step.
   - Error handling / abort conditions → Task 15 (loop logic) + per-skill error codes.
   - Honesty rules → Tasks 6, 7, 8, 14 (each declares them).
   - Skip rules → Task 9.
   - Rate limits → Task 15.
   - Dry-run → Tasks 10, 11, 14, 15, 16.
   - Testing strategy: Python tests → Task 3, 4. Skill scenarios → Tasks 6–13.
     Dry-run validation → Task 16. Graduation → Task 17.
2. **Placeholder scan** — search for "TBD", "TODO", "fill in", "implement later",
   "similar to" in this file. None should remain.
3. **Type consistency** — names used across tasks:
   - `cv_pdf_path` (used in compose-cv → apply-easy-apply / fill-ats-form). ✓
   - `job_extract` (decide-apply-or-skip, compose-cv, fill-ats-form). ✓
   - Status values match the spec's §5.4 enum exactly. ✓
   - `query_id` ≡ slug ≡ text-id directory name. ✓
