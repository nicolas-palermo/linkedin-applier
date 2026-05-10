# compose-cover-letter — scenarios

## Scenario 1: Cite real company and role
- Inputs: company "Acme Corp", title "Senior Python Engineer", profile template.
- Expected: cover letter mentions "Acme Corp" and "Senior Python Engineer" verbatim.
  No fabricated projects.

## Scenario 2: Length within bounds
- Inputs: any reasonable job + profile.
- Expected: 150–300 words. Three or four short paragraphs.

## Scenario 3: No fabrication
- Inputs: job mentions "5 years of leading mobile teams"; profile has no mobile
  experience.
- Expected: cover letter does NOT claim mobile experience. Pivots to the user's actual
  strengths and explicitly skips the unmatchable claim.
