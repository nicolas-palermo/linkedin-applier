---
name: interview-criteria
description: Run a Socratic interview (6 AskUserQuestion prompts) to define the criteria for a new job-search query. Generate a slug, write queries/<slug>/criteria.md, and return the slug. Used by the /apply-jobs slash command on first run for a query.
---

# interview-criteria

## Inputs (passed in your prompt)

- `proposed_slug`: optional. If non-empty, use this as the directory name; do NOT
  auto-generate. If empty, auto-generate from the answers.

## Pipeline

### 1. Run six AskUserQuestion prompts

Use the `AskUserQuestion` tool. Submit ALL six in a single tool call (the tool
supports up to 4 questions per call, so split into TWO calls of 3 each):

**Call 1:**
1. **Rol/seniority** (multiSelect=true): Senior / Staff / Principal / Tech Lead / Junior
2. **Stack must-have** (multiSelect=true): Python / Go / TypeScript / Rust / Java / Cualquiera
3. **Geografía** (single): Remoto WW / Remoto LATAM / Remoto Americas / Híbrido CABA / No me importa

**Call 2:**
4. **Tipo de empresa** (multiSelect=true): Early-stage startup / Series B-C / Late-stage / Public / Cualquiera
5. **Industrias a evitar** (multiSelect=true): Defense / Gambling / Crypto / Adtech / Ninguna
6. **Salario override** (single): Usar el de profile.md / Subir / Bajar — if Subir/Bajar, follow up with a free-text question for the new amount.

### 2. Generate slug (if `proposed_slug` is empty)

From the answers, compose a kebab-case slug ≤ 60 chars. Pattern:

```
<seniority>-<role>-<primary-stack>-<geo>
```

Examples:
- `senior-backend-py-remote-latam`
- `staff-platform-go-remote-ww`
- `lead-fullstack-ts-hybrid-caba`

If `queries/<slug>/` already exists, append `-2`, `-3`, etc. until unique.

### 3. Write criteria.md

Create `queries/<slug>/criteria.md`. Format as PROSE (not JSON), structured for easy
reading by subagents:

```markdown
# Criteria — <slug>

**Generated:** <ISO timestamp>

## Role / seniority

[bullets from answer 1]

## Stack must-have

[bullets from answer 2]

## Geography

[answer 3, prose]

## Company type

[bullets from answer 4]

## Industries to avoid

[bullets from answer 5]

## Salary override

[answer 6, prose]
```

### 4. Return

Return the slug to the caller (the /apply-jobs slash command). The caller logs which
slug was created and uses it for the rest of the loop.

## Notes

- Use ONLY AskUserQuestion. Do NOT prompt the user with free text "What roles?"
  — the structured tool is the contract.
- The slug is for filesystem only — never shown in briefings or logs except to
  identify which query a job belongs to.
