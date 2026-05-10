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
