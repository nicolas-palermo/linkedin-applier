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
