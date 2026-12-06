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

