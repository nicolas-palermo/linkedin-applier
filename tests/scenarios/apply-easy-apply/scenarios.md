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
