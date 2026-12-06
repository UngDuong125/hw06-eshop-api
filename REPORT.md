# HW06 – API Testing Report (EShop) – 23120034

## 1. API selection (not duplicated within group)
| Pool | Feature | Endpoint(s) | Why |
|---|---|---|---|
| A | FR-01 Account registration | `POST /api/register` | Group assignment, option 2 |
| B | FR-07 Add to cart | `POST /api/cart` | Group assignment, option 2 |
| C | FR-15 Add product (admin) | `POST /api/products` | Group assignment, option 2 |

## 2–4. Per-API pipeline (repeat for each API)
### API N: <endpoint>
1. **Generate** – step-by-step prompts (partitions → state transitions → security SEC-01..07 → schema); link to prompt log.
2. **Audit** – table: TC id | VALID/INVALID/INCOMPLETE | reasoning | correction.
3. **Extend** – ≥5 own TCs + why the AI missed each (prompt quality / model limit / API trait).
4. **Execute** – Newman result, hostname, pass/fail counts; `X-Student-Id` console screenshot.
5. **Bugs** – list + GitHub issue links + screenshots.

## 5. Postman features used
Workspace · Collection · Variables · Environment · Pre-request script (X-Student-Id) · Tests · Data-driven Collection Runner · Monitor · Mock server (tick what was actually used)

## 6. CI/CD
See [ci-cd/CICD_REPORT.md](ci-cd/CICD_REPORT.md).

## 7. Agent Skill – test generator
See [generator/DESIGN.md](generator/DESIGN.md).

## 8. Appendices
AI Audit · AI Critique · Git commit log
