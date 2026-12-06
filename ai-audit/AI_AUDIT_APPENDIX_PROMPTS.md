# Appendix – full prompt log
**Declaration:** I use AI tools for the following tasks: Scaffolding, API selection, planning (more below as work proceeds)
**Tools:** (AI tool(s), Postman + Newman, …)

## Interaction log
| # | Tool | Date/time | Task | Prompt (verbatim) | Output (summary / link) | My review & corrections |
|---|---|---|---|---|---|---|

## #1 – Read HW06 requirements & scaffold repo
- Tool: Claude Code (Sonnet 5.5, VS Code extension)
- Date/time: 2026-12-06 (time: TODO)
- Prompt:
```
read the hw6 requirements, create a folder with the scaffold for hw6
```
- Output: Read HW06 PDF + homework policies, created repo scaffold `hw06-eshop-api` (README, REPORT, folders, workflow starter, audit/critique templates).

## #2 – Read group-allocation image, fill API selection
- Tool: Claude Code (Sonnet 5.5, VS Code extension)
- Date/time: 2026-12-06 (time: TODO)
- Prompt:
```
read the image, i pick option 2  [attached: group allocation table image]
```
- Output: Read image; option 2 = FR-01 POST /api/register, FR-07 POST /api/cart, FR-15 POST /api/products; updated REPORT.md/README.md.

## #3 – Create agent TODO list + log prompts
- Tool: Claude Code (Sonnet 5.5, VS Code extension)
- Date/time: 2026-12-06 (time: TODO)
- Prompt:
```
create a step-to-step to-do list for agent to read in the homework 6 folder so i can move there, also, write the previous prompt to the ai report
```
- Output: Created TODO.md, CLAUDE.md, and logged interactions #1-#3 here.

## #4 – Phase 0 setup + clarification
- Tool: Claude Code (Sonnet 5.5, VS Code extension)
- Date/time: 2026-12-06 15:00-15:30
- Prompt:
```
you are a tester, read the todo.md and do the task from phase 1 to phase 4, if there is anything that is not clear, ask again, do not do if you are concerning
```
- Clarifying questions asked by the agent and the student's answers: (1) human-review steps -> "Propose, you confirm"; (2) install Newman/start SUT -> "Yes, set up all"; (3) commits/audit log -> "Yes, commit per step".
- Output: SUT started, Newman + htmlextra installed, `api-spec/notes.md` created.

## #5 - API1 /api/register: generate TCs in 4 steps (a partitions, b state, c security, d schema)
- Tool: Claude Code (Sonnet 5.5, VS Code extension)
- Date/time: 2026-12-06 15:30-16:00
- Prompt:
```
[agent step prompts derived from request #4; not typed by the student] (a) From api_specification 1.1 + SRS FR-01 derive domain partitions for name/email/password. (b) Add state/duplicate-email transitions (register->login, duplicate exact/case, seeded email). (c) Add security cases SEC-01/04/05/06, mass assignment, brute-force, malformed input. (d) Add response-schema checks.
```
- Output: 46 TCs (R-01..R-46) in testcases/TestCases_API1.xlsx (Partition 22, State 7, Security 14, Schema 3), TC source in testcases/build/api1_data.py.
- My review: PENDING student review (step 1.2). Note: the sub-step prompts were issued by the agent inside one user request; student should reword if needed.

## #6 - API1: audit of 46 AI TCs (proposed labels)
- Tool: Claude Code (Sonnet 5.5, VS Code extension)
- Date/time: 2026-12-06 16:00-16:15
- Prompt:
```
[agent step prompt] Review each generated register TC against the spec/SRS and propose VALID / INVALID / INCOMPLETE with reasoning and correction.
```
- Output: Proposed: 37 VALID, 8 INCOMPLETE, 1 INVALID (R-28 confirmPassword is a UI-only field). Corrections applied to R-12, R-22, R-28 (title/expected). Table in xlsx sheet TestCases + AuditSummary.
- My review: PENDING student confirmation (column 'Student confirmed?' left blank on purpose).

## #7 - API1: extend with 6 own TCs + why the AI missed them
- Tool: Claude Code (Sonnet 5.5, VS Code extension)
- Date/time: 2026-12-06 16:15-16:25
- Prompt:
```
[agent step prompt] Propose >=5 register TCs not covered by the generated set, especially security/state, and explain why the first pass missed each.
```
- Output: R-47..R-52 (trailing-space email vs seeded user, 65-char local part, null byte, /users/me password leak, __proto__ key, 1 MB payload). Reasons recorded in xlsx sheet OwnTCs.
- My review: Marked Source=Own but PROPOSED by agent: student must confirm or replace (TODO 1.3).

