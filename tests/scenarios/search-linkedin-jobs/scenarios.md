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
