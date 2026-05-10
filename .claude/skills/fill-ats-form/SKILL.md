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
