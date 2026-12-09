# HW06 TODO – step-by-step plan (for the agent working in this folder)

**Read first:** `2026.HW06.API Testing_En.pdf`, `api-spec/api_specification.md`, `README.md`, memory notes on HW04/HW05 (same SUT & student).
Student ID: **23120034**. SUT: `D:\KiemThuPM\eshop-sut` (Express+SQLite, `http://localhost:3000`).
APIs (group option 2): **A** `POST /api/register` (FR-01) · **B** `POST /api/cart` (FR-07) · **C** `POST /api/products` (FR-15, admin).

## Ground rules
- One git commit per step (policy). Message format: `HW06 <API>: <step>`. Append every commit to `git_commit_log.txt` (`git log --pretty=format:'%h %ad %s' --date=iso > git_commit_log.txt` at the end).
- **Log every AI interaction** in `ai-audit/AI_AUDIT_REPORT.md` (tool, date/time, verbatim prompt, output summary, my review). Full text goes in `ai-audit/AI_AUDIT_APPENDIX_PROMPTS.md`.
- **Never fabricate**: Newman output, `X-Student-Id` console screenshot, CI runs, GitHub issue screenshots, the generator diagram (must be self-drawn by the student). Leave placeholders and tell the student what to capture.
- Do NOT use one generic prompt. Generate in steps: partitions → state transitions → security → schema.
- Every AI-generated TC must be human-reviewed (student decides VALID/INVALID/INCOMPLETE; agent may propose, student confirms).
- Docs in Markdown; Excel tables must be copied into REPORT.md; produce PDFs at the end.

## Phase 0 – Setup
- [x] 0.1 Start SUT (`eshop-sut/setup_guide.md`), confirm `GET /api/products` works; note admin credentials/seed data.
- [x] 0.2 Read spec fully; extract per-API contract (params, status codes, SEC-01..07) into `api-spec/notes.md`.
- [ ] 0.3 (skipped – optional) Optional: convert spec to `api-spec/openapi.yaml` (if AI-generated, audit it and log it).
- [x] 0.4 Install tools: Node, `npm i -g newman newman-reporter-htmlextra`; create Postman workspace.
- [x] 0.5 Create collection `postman/eshop-api.postman_collection.json` + environment `local.postman_environment.json` (`baseUrl`, `studentId=23120034`, `userToken`, `adminToken`). Collection-level pre-request script sets header `X-Student-Id` and `console.log`s it.
- [x] 0.6 Real console capture of the pre-request `console.log` (Newman CLI) → `evidence/x-student-id/x_student_id_console.png` (2026-12-08, agent-captured at student request). Optional: STUDENT adds a Postman-app console screenshot `postman_console.png`.
- [x] 0.7 Commit: `HW06 setup`.

## Phase 1 – API 1: POST /api/register (Pool A)
- [x] 1.1 Generate (step prompts, log each): (a) domain partitions name/email/password; (b) state/duplicate-email behaviour; (c) security (SQLi, XSS, mass assignment e.g. `role`, brute-force, SEC-01..07); (d) response schema. Target ≥35 TCs → `testcases/TestCases_API1.xlsx` (use `/test-case-writing` skill). Commit `HW06 API1: generate`.
- [x] 1.2 (agent PROPOSED; student confirmed all labels 2026-12-09) Audit each TC VALID/INVALID/INCOMPLETE + reasoning + correction. Commit `HW06 API1: audit`.
- [x] 1.3 (agent PROPOSED; student kept all own TCs 2026-12-09) Extend ≥5 own TCs the AI missed + "why AI missed it". Commit `HW06 API1: extend`.
- [x] 1.4 Implement in Postman (tests per request, schema checks, data-driven CSV in `postman/data/register.csv`). Commit `HW06 API1: postman`.
- [x] 1.5 Execute with Newman → `newman-reports/api1.html`; record pass/fail. Terminal + hostname captures: `evidence/newman/*_run_hostname.png` (api1, api1 data-driven, api2, api3, full). Commit `HW06 API1: execute`.
- [x] 1.6 (all 3 APIs) Bugs reproduced, drafted and filed as GitHub issues #1-#25 with embedded repro screenshots (`bugs/screenshots/`, scripts `bugs/repro/`); Issues page + per-issue screenshots in `bugs/screenshots/github/`. Bugs: reproduce, add to `bugs/BUGS.md`, draft issue text; **student** files on GitHub with screenshot (`bugs/screenshots/`). Commit `HW06 API1: bugs`.

## Phase 2 – API 2: POST /api/cart (Pool B)
**Agent status 2026-12-06: generate/audit(proposed)/extend(proposed)/postman/execute/bugs done for API2 (45 AI + 6 own TCs, 7 bugs); student confirmed audit + own TCs 2026-12-09; issues filed #1-#25.** Same steps 2.1–2.6 as Phase 1. Focus: auth/token (missing, expired, other user → IDOR), `price` tampering (client-sent price), quantity 0/negative/huge/float, non-existent product id, id/name/price mismatch, duplicate add (accumulate?), schema, SQLi in name.

## Phase 3 – API 3: POST /api/products (Pool C)
**Agent status 2026-12-06: done for API3 (50 AI + 6 own TCs, 10 bugs); student confirmed audit + own TCs 2026-12-09; issues filed #1-#25.** Same steps 3.1–3.6. Focus: role escalation (no token / customer token / admin), price ≤0, name empty/long, `category_id` nonexistent, `imageUrl` format, XSS stored, duplicate product, mass assignment, schema; FR-15 CRUD side effects (verify with GET /api/products/:id; clean up created data).

## Phase 4 – Cross-cutting Postman features
- [x] 4.1 (2026-12-09: workspace/monitor/mock marked 'No' with reasons – optional per brief; SUT is localhost-only) Use & list: workspace, collection, variables, environment, pre-request, tests, data-driven runner, monitor, mock server (screenshots in `evidence/`). Update REPORT §5.
- [x] 4.2 Combined run of all 3 folders → `newman-reports/full.html`.

## Phase 5 – CI/CD
- [x] 5.1 Finish `.github/workflows/api-tests.yml` (checkout SUT, start, Newman, upload report). Push repo to GitHub (public).
- [x] 5.2 Commit A: all pass → run link + screenshot `ci-cd/screenshots/run_pass.png`.
- [x] 5.3 Commit B: deliberately make one TC fail (e.g. change an expected status) → run link + screenshot `run_fail.png` (+ `run_fail_log.png`).
- [x] 5.4 Fill `ci-cd/CICD_REPORT.md` (config + both runs + links).

## Phase 6 – Agent Skill (test generator, G9.5)
- [x] 6.1 **Student** draws diagram by hand/tool → `generator/DIAGRAM.drawio.png` (not AI-generated). Agent may only review the text.
- [x] 6.2 (agent draft; student reviews design decisions) Write pseudocode in `generator/DESIGN.md` (input spec → parse endpoints → partitions → state/security/schema generators → emit Postman/xlsx).
- [x] 6.3 Implement skill `skill/eshop-api-testgen/` (SKILL.md + script). Test it on one API. → tested on POST /api/register (`generator/sample-output/`), also cart/products.
- [ ] 6.4 (not done – student decided not to record; optional per brief §7, README says so) **Student** records demo video → YouTube link in README.

## Phase 7 – Reports & submission
- [x] 7.1 (2026-12-09; self-assessment 28/28/28/9 = 93 set by agent at student request) Fill REPORT.md (all sections), test summary table in README (APIs, generated/added/executed/passed/failed, bugs), self-assessment.
- [x] 7.2 (student rewrote the draft, 2026-12-09) `ai-audit/AI_CRITIQUE.md` 200–300 words (student's own voice/observations).
- [x] 7.3 (2026-12-09: times of #1-#3/#28 from session transcripts, declaration + tools filled) Finalise AI audit (fill times, all interactions); copy `ai-audit/AI_AUDIT_REPORT.md` appendix. (agent entries up to #30 done; REPORT.pdf includes the audit as appendix; STUDENT fills 'My review' for proposals)
- [x] 7.4 Export PDFs to `pdf/` (REPORT, AI_AUDIT_REPORT, AI_CRITIQUE). → `python tools/export_pdfs.py` done for REPORT, AI_AUDIT_REPORT, CICD_REPORT, BUGS, EVIDENCE; re-run after the critique is written (AI_CRITIQUE.pdf) and before zipping.
- [x] 7.5 `git_commit_log.txt` generated (refresh again right before zipping).
- [ ] 7.6 (tool ready: `python tools/make_submission.py <grade> --check`, then without --check → dist/) Zip as `23120034_HW06_AI_API_<NNN>.zip` (≤20 files, ≤20 MB each; include report MD+PDF, repo link, collection JSON, Newman HTML, Postman features list, CI/CD report, Excel TCs + summary, generator diagram+pseudocode, bug report + screenshots, critique, audit, commit log, README).
- [ ] 7.7 Prepare for oral defense (5–7 min): be able to explain every TC and bug.
