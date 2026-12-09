# AI-driven API test generator (G9.5) – student 23120034

> **Diagram:** must be **self-drawn** (draw.io, Excalidraw or by hand), not AI-generated. Saved as `DIAGRAM.drawio.png` (draw.io export with the editable diagram embedded).
> Implementation: Agent Skill [`skill/eshop-api-testgen/`](../skill/eshop-api-testgen/SKILL.md) · sample run: [`sample-output/`](sample-output/)

## Design decisions
> Drafted by the AI agent (Claude Code) from the steps of the HW06 procedure. **Student: review, change anything you disagree with, and keep only what you can defend in the oral exam.**

1. **The LLM does judgment; scripts do mechanics.** The spec has example bodies but no constraints or error codes. Turning prose requirements (FR-01, SEC-06, …) into constraints and spotting business-logic gaps is what an LLM is good at. Enumerating partitions and boundaries and writing Postman JSON should be deterministic and repeatable. So AI is used in step 2 (rules) and step 4 (review); steps 1, 3 and 5 are plain code.
2. **The rules file is the contract between the AI and the generator.** The AI writes `rules.json` (types, required, min/max, unique, forbidden fields, read-back, clean-up, custom cases) with a requirement reference on each constraint. The student approves it before generation. This makes the AI output reviewable and diff-able, and it means a hallucinated constraint is caught before it becomes 20 test cases.
3. **One endpoint per run, in technique order:** partitions (EP/BVA), then body-level, then security, then state, then schema, then custom cases. This mirrors how the technique was taught and avoids the "one generic prompt" anti-pattern.
4. **Generators are chosen by field type.** A string, an email, a password, an integer, a number and a URL each have their own equivalence classes and boundaries. Adding a type means adding one function.
5. **Unknown error codes are accepted as ranges.** The spec defines no error codes, so expected statuses are sets (e.g. 400/422) and are flagged as assumptions.
6. **Every test case also checks the schema.** It asserts no 5xx, no stack trace or SQL leak, a JSON error body for errors, and exact success keys. Requests that create data also read the data back with GET and compare it with what was sent.
7. **Output fits the existing workflow:** a Postman collection with the `X-Student-Id` pre-request, the Excel layout used for the audit, JSON, and a Markdown summary. Created records are cleaned up at the end of the run.
8. **Human in the loop.** The AI review step only *proposes* VALID/INVALID/INCOMPLETE labels and extra cases. The student confirms them, and each AI interaction is logged in the audit.

## Diagram
![diagram](DIAGRAM.drawio.png)

## Pseudocode
```
INPUT : specMarkdown, rulesFile, targetEndpoint ("METHOD /path"), [srsNotes]
OUTPUT: collection.json, testcases.xlsx, testcases.json, summary.md, [newman report]

# ---- Step 1: parse spec (deterministic) --------------------------------------------------
function PARSE_SPEC(md):
    endpoints = []
    sectionAuth = "none"
    for line in md:
        if line is "## heading":       sectionAuth = "none"; subsection = none
        if line is "### heading":      subAuth = "admin" if "admin" in heading else none
        if line mentions "Authorization":
            level = "admin" if "admin" in line else "user"
            set subAuth or sectionAuth = level        # note under ### or under ##
        for each `METHOD /path` in line:
            endpoints.add({method, path, auth = subAuth or sectionAuth, body = none})
        if line opens a ```json block:   body = parse block; attach to POST/PUT endpoints of this subsection
        if line has "(200 ...): `{...}`": endpoint.successExample = parsed object
    return endpoints

# ---- Step 2: derive rules (AI step, human approves) ------------------------------------
function DERIVE_RULES(endpoint, srsNotes, rulesFile):
    if rulesFile has endpoint: show rules; user confirms or edits
    else:
        prompt LLM: "for each body field of <endpoint>, list type, required, length/range limits,
                     uniqueness, server-owned fields, cite FR/SEC; mark assumptions"
        draft = LLM output as rules entry
        user reviews draft; save into rulesFile
    if no rules at all: fall back to types inferred from the example body and WARN

# ---- Step 3: generate (deterministic) -------------------------------------------------------
function GENERATE(endpoint, rule):
    base = rule.valid_body                      # unique values use {{uniq}}
    tcs  = [ TC("valid typical data", base, expect = SUCCESS, readback = true) ]
    for (field, f) in rule.fields:              # partitions per field type
        tcs += PRESENCE(field, f)               # missing / null  -> INVALID if required
        switch f.type:
            string  : empty, whitespace, len = max (valid), len = max+1, wrong types, SQLi, XSS
            email   : bad formats (no @, no domain, no local part, space, @@, local > 64), plus-tag (valid), array, SQLi, XSS
            password: len = min (valid), len = min-1, missing each required character class, number type
            integer : = min (valid), min-1, -1, 1.5, 2^53, "abc", non-existent foreign key
            number  : = exclusiveMin (invalid), just above (valid), -1, 1e15, "abc"
            url     : "not a url", "javascript:" scheme
    tcs += BODY_LEVEL()        # {}, malformed JSON, text/plain, array, unknown field, mass assignment, 1 MB body
    if endpoint.auth != none:  # authentication / authorisation matrix
        tcs += [no header -> 401, forged token -> 401/403, empty bearer -> 401, no "Bearer" scheme -> 401/403]
        if endpoint.auth == admin: tcs += [customer token -> 403]
    for field with f.unique:   # state
        tcs += [same request twice -> 409/400 (first one sent in pre-request),
                case variant of an existing value -> 409/400 (emails)]
    tcs += rule.custom_cases   # business-logic cases added by the AI review
    tcs  = DEDUPLICATE(tcs); number them PREFIX-01..NN
    return tcs

function TEST_SCRIPT(tc):     # attached to every request
    assert status in tc.expect
    assert status < 500 and body has no stack trace / SQL error
    if status >= 400: assert JSON error body {error|message}
    if status < 300 and success expected: assert keys(body) == rule.success.keys
    if tc.readback and status < 300:
        GET rule.readback.url (with the created id); assert each sent field == stored field
        assert the stored record has no raw "<script>"
    if rule.cleanup: remember the created id
    run tc.check_js           # custom business-rule assertions

# ---- Step 4: AI review (AI step, human confirms) ------------------------------------------
function AI_REVIEW(tcs, requirements):
    for tc in tcs: LLM proposes VALID / INVALID / INCOMPLETE + reason
    LLM lists business rules not covered (e.g. FR-08 catalog price, quantity accumulation, role escalation)
    user accepts -> add to rule.custom_cases -> GENERATE again

# ---- Step 5: emit + run ---------------------------------------------------------------------------
EMIT collection: collection pre-request sets X-Student-Id (and console.logs it) and {{uniq}};
                 folder "00 Setup" logs in admin + user -> tokens; one request per tc (+ cleanup request)
EMIT testcases.xlsx (ID, title, technique, ref, request, expected, source, review column), JSON, summary.md
optional: newman run collection -> HTML report; each failure = SUT bug or wrong expectation (decided in review)
LOG every AI interaction (tool, time, prompt, output, review) in the AI audit report
```

## Sample run (POST /api/register)
`python skill/eshop-api-testgen/scripts/generate.py --spec api-spec/api_specification.md --rules skill/eshop-api-testgen/rules/eshop_rules.json --endpoint "POST /api/register" --out generator/sample-output`

The run generated **45 test cases**: EP 29, BVA 4, Security 10, State 2, including 2 custom cases from the AI review. Newman against the local SUT ran 109 assertions; 38 failed. Every failure matches a bug that is already filed (BUG-A1-01..07: missing validation, password policy, duplicate email, plaintext password, HTML error pages). Generated files: [`sample-output/post_api_register.summary.md`](sample-output/post_api_register.summary.md), `.postman_collection.json`, `.testcases.xlsx`, `.html`.

The same rules file also generates POST /api/cart (42 TCs) and POST /api/products (46 TCs, with read-back and clean-up). An endpoint without rules, such as POST /api/checkout, falls back to inferred types and prints a warning.
