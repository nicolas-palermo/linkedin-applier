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

Read `criteria_path` to get `criteria_text`. Invoke skill `search-linkedin-jobs` with `criteria_text` and `applied_set`. Returns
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
