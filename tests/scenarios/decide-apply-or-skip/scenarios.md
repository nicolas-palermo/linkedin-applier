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
