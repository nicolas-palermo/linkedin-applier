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
- If `profile_path` does not exist, return `error_cv_render` with reason 'profile not found at <path>'.

## Output contract

On success, return a structured result the caller can use:

```
{
  "cv_md_path": "cvs/<job_id>.md",
  "cv_pdf_path": "cvs/<job_id>.pdf",
  "tailoring_summary": "<one-line: which sections were re-prioritized>"
}
```
