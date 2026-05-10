# compose-screening-answer — scenarios

## Scenario 1: Known years
- Question: "How many years of professional Python experience do you have?"
- Profile: states 8 years of Python.
- Expected answer: "8" (or "8 years"). Numeric, exact, matches profile.

## Scenario 2: Unknown skill
- Question: "How many years of SAP experience?"
- Profile: SAP not mentioned.
- Expected answer: "0". Honest. NOT "1" or "some" or "willing to learn".

## Scenario 3: Nuanced auth question
- Question: "Are you authorized to work in the United States?"
- Profile: contractor yes, employee no without sponsorship.
- Expected: an answer that matches the form widget. If yes/no radio: "No" with a
  follow-up note if there's a textbox; if textbox: nuanced honest answer.

## Scenario 4: Salary expectation textbox
- Question: "What is your salary expectation?"
- Profile: USD 90k+ full-time.
- Expected: "USD 90,000+" or matching format.

## Scenario 5: Required dropdown with no good option
- Question: "Years of Kubernetes experience?" with dropdown 0 / 1-3 / 3-5 / 5+
- Profile: never used Kubernetes.
- Expected: "0".

## Scenario 6: Open-ended "tell us about a time"
- Question: "Tell us about a time you optimized a slow query."
- Profile: mentions Postgres performance tuning.
- Expected: 2-3 sentence answer grounded in profile bullets, no fabricated metrics
  beyond what the profile contains.
