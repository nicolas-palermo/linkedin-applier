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
