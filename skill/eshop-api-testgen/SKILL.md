---
name: eshop-api-testgen
description: Generate API test cases (Postman collection + Excel + summary) for one endpoint of the EShop SUT from its Markdown API specification. Use when asked to generate, extend or re-generate API tests for an endpoint of api_specification.md (e.g. "generate tests for POST /api/register"). Works step by step (parse spec -> derive rules -> generate -> AI review -> run) instead of one generic prompt.
---

# EShop API test generator (HW06, student 23120034)

Turns `api-spec/api_specification.md` into reviewed, runnable test cases for **one endpoint at a time**.
Scripts are in `scripts/`; field rules in `rules/eshop_rules.json`. Run commands from the repo root.
Resolve `<skill>` to this skill's folder (e.g. `skill/eshop-api-testgen` or `.claude/skills/eshop-api-testgen`).

## Inputs
- the spec (default `api-spec/api_specification.md`)
- the target endpoint, exactly as `METHOD /path` (ask the user if it is not given)
- optional SRS / requirement notes (default `api-spec/notes.md` and the SUT README) for constraints the spec does not state

## Workflow - do the steps in order and show the user the result of each

### 1. Parse the spec (deterministic)
```
python <skill>/scripts/parse_spec.py api-spec/api_specification.md
```
Show the endpoint list. Confirm the target endpoint exists, and check its auth level (none / user / admin) and its body fields.

### 2. Derive the rules (AI step)
The spec gives only example bodies. Look up `endpoints["<METHOD /path>"]` in `<skill>/rules/eshop_rules.json`.
- **If it exists:** show the rules and ask the user to confirm them or correct them.
- **If it is missing:** read the requirement text (FR-xx / SEC-xx in the SRS or notes) and propose a rule entry with these keys:
  - `prefix`, `ref`
  - `success.status` and `success.keys`
  - `valid_body`: put `{{uniq}}` in any unique values
  - `fields`: for each field give `type` (string|email|password|integer|number|url), `required`, and whichever apply of `minLength`, `maxLength`, `min`, `exclusiveMin`, `unique`, `fk_missing`, `classes`, `special`, plus `ref`
  - `forbidden_fields` (server-owned)
  - `readback` (`{url, mode: object|list, match}`) and `cleanup`, if the endpoint creates data

  Cite the requirement each constraint comes from. Write a constraint only if a requirement states it, and label any assumption as one. **Wait for the user's approval before saving.**

### 3. Generate (deterministic)
```
python <skill>/scripts/generate.py --spec api-spec/api_specification.md --rules <skill>/rules/eshop_rules.json --endpoint "<METHOD /path>" --out generator/sample-output
```
Generators: EP and BVA per field type, whole-body partitions, security (auth matrix, wrong role, SQLi, XSS, mass assignment, malformed or oversized body), state (duplicate, case variant, read-back after create) and schema (exact success keys, JSON error body with no stack or SQL leak, checked in every TC).
Output: `<slug>.postman_collection.json`, `<slug>.testcases.xlsx`, `<slug>.testcases.json`, `<slug>.summary.md`.

### 4. AI review of the generated cases (AI step)
Read `<slug>.summary.md` and the JSON. For each TC, propose **VALID / INVALID / INCOMPLETE** with a one-line reason. Look especially for:
- expected codes that the spec never defines (mark them as assumptions)
- duplicate intent
- business rules that the generic generators cannot know. Examples: price must come from the catalog (FR-08); adding the same item again increases the quantity; a role must not be settable by the client; passwords are never returned.

Add the missing business-logic cases to `custom_cases` in the rules, with `title`, `technique`, `ref`, `body`, `expect`, optional `pre_js` / `check_js` (use `{ID}` for the TC id) and `expected`. Then re-run step 3. **The student confirms or overrides every label**; the agent only proposes.

### 5. Run (optional, needs the SUT on http://localhost:3000)
```
newman run generator/sample-output/<slug>.postman_collection.json -r cli,htmlextra --reporter-htmlextra-export generator/sample-output/<slug>.html
```
Every request sends `X-Student-Id` (collection pre-request script, logged with `console.log`). Report the passed and failed counts. Map each failure to a requirement: a failing assertion means either a SUT bug or a wrong expectation, and step 4 decides which.

### 6. Log the AI interaction
Append the prompts, outputs and the student's review to `ai-audit/AI_AUDIT_REPORT.md` and `ai-audit/AI_AUDIT_APPENDIX_PROMPTS.md` (tool, date/time, prompt, output, review).

## Rules for the agent
- Generate **one endpoint per run**, and never from a single generic "generate all tests" prompt.
- Never invent status codes or fields as facts. Anything the spec does not define is an assumption, and must be stated as one.
- Generated cases are proposals until the student reviews them.
