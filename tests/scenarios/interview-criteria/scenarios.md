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
