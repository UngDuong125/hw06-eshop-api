
### API 1: POST /api/register (FR-01, Pool A)

**1. Generate** – 46 TCs in 4 steps (partitions → state → security → schema); file `testcases/TestCases_API1.xlsx`, source `testcases/build/api1_data.py`; prompt log: `ai-audit/AI_AUDIT_APPENDIX_PROMPTS.md`.

**2. Audit (proposed by the agent, reviewed and confirmed by the student on 2026-12-09)** – VALID 37 / INVALID 1 / INCOMPLETE 8

| TC | Label | Reasoning | Correction |
|---|---|---|---|
| R-01 | VALID | Matches API spec 1.1 happy path; 200 + exact body shape. |  |
| R-02 | INCOMPLETE | FR-01 gives no minimum name length, so expected 200 is an assumption. | Keep as exploratory; mark expected as 'not specified' and treat 200 as the SUT's de-facto rule. |
| R-03 | VALID | Vietnamese names are the target market; UTF-8 must survive round-trip. |  |
| R-04 | INCOMPLETE | No max name length in FR-01 (255 is only defined for product name, FR-15). Boundary borrowed from another FR. | Re-label as assumption; add 256-char TC only if spec confirms a limit. |
| R-05 | VALID | FR-01: name is mandatory. |  |
| R-06 | VALID | FR-01: name is mandatory. |  |
| R-07 | VALID | Whitespace-only is semantically empty; a valid equivalence class for 'required'. |  |
| R-08 | VALID | Email mandatory. |  |
| R-09 | VALID | Email mandatory. |  |
| R-10 | VALID | Invalid-format class 'missing @'. |  |
| R-11 | VALID | Invalid-format class 'empty domain'. |  |
| R-12 | INCOMPLETE | 'a@b' is technically valid per RFC 5321 (intranet host); FR-01 only says `user@domain.com` format. | Keep 400 but note the ambiguity; student decides if TLD is mandatory. |
| R-13 | VALID | Spaces are never valid in an addr-spec. |  |
| R-14 | VALID | Password mandatory. |  |
| R-15 | VALID | Password mandatory. |  |
| R-16 | VALID | Boundary below min length (8) with all other rules satisfied - isolates the length rule. |  |
| R-17 | VALID | Boundary at min length with all classes. |  |
| R-18 | VALID | FR-01: at least 1 uppercase. |  |
| R-19 | VALID | FR-01: at least 1 lowercase. |  |
| R-20 | VALID | FR-01: at least 1 digit. |  |
| R-21 | VALID | FR-01: at least 1 special character. |  |
| R-22 | INCOMPLETE | Spec lists allowed specials (@ $ ! % * ? &) but does not say whether other specials are forbidden or just don't count. 'Password1#' lacks an allowed special, so it fails the 'at least one' rule either way - OK - but the reasoning in the title is wrong. | Retitle: 'special char present but none from the allowed set'. Expected stays 400. |
| R-23 | VALID | FR-01: email must be unique. Uses two calls (state). |  |
| R-24 | INCOMPLETE | Spec says 'unique' but not case-insensitive. Reasonable rule (RFC: domain case-insensitive) but an assumption. | Keep; flag as requirement clarification in report. |
| R-25 | VALID | Uniqueness must also cover seeded accounts; takeover risk. |  |
| R-26 | VALID | FR-02 login depends on registration; end-to-end state check. |  |
| R-27 | VALID | Round-trip persistence check using GET /api/users/me. |  |
| R-28 | INVALID | confirmPassword is a UI-form field (FR-01 UI); POST /api/register spec 1.1 has no such field, so an API-level 400 is not required. | Change to a UI TC (out of scope) or drop; replaced by extra-field acceptance behaviour in R-34. |
| R-29 | VALID | Auto-increment ids must be unique. |  |
| R-30 | VALID | SEC-05; tautology string is invalid email anyway. |  |
| R-31 | VALID | SEC-05; verifies DB integrity afterwards, not just status. |  |
| R-32 | VALID | SEC-04 is about UI escaping, but API must not store executable markup unsanitised; accepts 200 only if sanitised. |  |
| R-33 | VALID | SEC-06 analogue for register; verified via login role. |  |
| R-34 | VALID | Mass assignment of primary key. |  |
| R-35 | VALID | SEC-01. |  |
| R-36 | VALID | Information disclosure on response. |  |
| R-37 | INCOMPLETE | Spec defines no rate limit; 429 is a hardening expectation, not a stated requirement. Also leaves 30 junk users. | Keep as security-hardening probe (severity Low); clean-up of users is not possible via API. |
| R-38 | VALID | Robustness: malformed input must not yield 500. |  |
| R-39 | VALID | Robustness; related to stack-trace leakage. |  |
| R-40 | INCOMPLETE | Spec says body is JSON but does not define behaviour for other content types; 415 vs 400 both defensible. | Accept 400/415/422. |
| R-41 | VALID | Type partition for password. |  |
| R-42 | VALID | Type partition for email. |  |
| R-43 | VALID | Null partition. |  |
| R-44 | VALID | Schema exactly per spec 1.1. |  |
| R-45 | VALID | Schema/protocol check. |  |
| R-46 | INCOMPLETE | Spec defines no error-body schema. | Define expectation as 'JSON with error or message string' (done in test script). |

**3. Extend** – 6 own TCs (proposed by the agent, reviewed and kept by the student on 2026-12-09):

| TC | Title | Why the AI missed it |
|---|---|---|
| R-47 | Email with trailing whitespace bypasses uniqueness of seeded user | API trait: needs knowledge that seeded accounts exist and emails are used as keys; my prompts did not mention whitespace normalisation (prompt quality). |
| R-48 | Email local-part > 64 chars (RFC 5321 limit) | Model limitation: AI only checked 'looks like an email'; RFC length sub-limits are rarely generated. |
| R-49 | Null byte (\u0000) in name | Model limitation / API trait: control characters are an unusual partition; AI stayed with printable inputs. |
| R-50 | GET /api/users/me after registration does not expose password | Prompt quality: I asked for register-only checks; the leakage appears in a second endpoint reached after registering. |
| R-51 | __proto__ / prototype-pollution key in body | Model limitation: JS-specific prototype pollution is stack-specific (Express/Node) and was not in the prompt context. |
| R-52 | Oversized payload: 1 MB name is rejected | Prompt quality: no non-functional/size partitions were requested. |

**4. Execute** – Newman `newman-reports/api1.html` (host `localhost:3000`): 52 executed, **17 passed, 35 failed**. Data-driven run `api1_datadriven.html`: 16 iterations, 13 assertion failures.

| TC | Result | Observed |
|---|---|---|
| R-01 | PASS | HTTP 200 |
| R-02 | PASS | HTTP 200 |
| R-03 | PASS | HTTP 200 |
| R-04 | PASS | HTTP 200 |
| R-05 | FAIL | HTTP 200 / FAILED: R-05 status in 400/422 -> got HTTP 200 |
| R-06 | FAIL | HTTP 200 / FAILED: R-06 status in 400/422 -> got HTTP 200 |
| R-07 | FAIL | HTTP 200 / FAILED: R-07 status in 400/422 -> got HTTP 200 |
| R-08 | FAIL | HTTP 200 / FAILED: R-08 status in 400/422 -> got HTTP 200 |
| R-09 | FAIL | HTTP 200 / FAILED: R-09 status in 400/422 -> got HTTP 200 |
| R-10 | FAIL | HTTP 200 / FAILED: R-10 status in 400/422 -> got HTTP 200 |
| R-11 | FAIL | HTTP 200 / FAILED: R-11 status in 400/422 -> got HTTP 200 |
| R-12 | FAIL | HTTP 200 / FAILED: R-12 status in 400/422 -> got HTTP 200 |
| R-13 | FAIL | HTTP 200 / FAILED: R-13 status in 400/422 -> got HTTP 200 |
| R-14 | FAIL | HTTP 200 / FAILED: R-14 status in 400/422 -> got HTTP 200 |
| R-15 | FAIL | HTTP 200 / FAILED: R-15 status in 400/422 -> got HTTP 200 |
| R-16 | FAIL | HTTP 200 / FAILED: R-16 status in 400/422 -> got HTTP 200 |
| R-17 | PASS | HTTP 200 |
| R-18 | FAIL | HTTP 200 / FAILED: R-18 status in 400/422 -> got HTTP 200 |
| R-19 | FAIL | HTTP 200 / FAILED: R-19 status in 400/422 -> got HTTP 200 |
| R-20 | FAIL | HTTP 200 / FAILED: R-20 status in 400/422 -> got HTTP 200 |
| R-21 | FAIL | HTTP 200 / FAILED: R-21 status in 400/422 -> got HTTP 200 |
| R-22 | FAIL | HTTP 200 / FAILED: R-22 status in 400/422 -> got HTTP 200 |
| R-23 | FAIL | HTTP 200 / FAILED: R-23 second registration with same email rejected (400/409) |
| R-24 | FAIL | HTTP 200 / FAILED: R-24 case-variant duplicate rejected (400/409) |
| R-25 | FAIL | HTTP 200 / FAILED: R-25 status in 400/409 -> got HTTP 200 |
| R-26 | PASS | HTTP 200 |
| R-27 | PASS | HTTP 200 |
| R-28 | PASS | HTTP 200 |
| R-29 | PASS | HTTP 200 |
| R-30 | FAIL | HTTP 200 / FAILED: R-30 status in 400/422 -> got HTTP 200 |
| R-31 | PASS | HTTP 200 |
| R-32 | FAIL | HTTP 200 / FAILED: R-32 stored name must not contain raw <script> |
| R-33 | PASS | HTTP 200 |
| R-34 | PASS | HTTP 200 |
| R-35 | FAIL | HTTP 200 / FAILED: R-35 login payload does not expose plaintext password |
| R-36 | PASS | HTTP 200 |
| R-37 | FAIL | HTTP 200 / FAILED: R-37 at least one 429 in 30 rapid requests |
| R-38 | FAIL | HTTP 400 / FAILED: schema: JSON error body {error/message:string}, no stack/SQL leak |
| R-39 | FAIL | HTTP 500 / FAILED: R-39 status in 400/422 -> got HTTP 500; schema: JSON error body {error/message:string}, no stack/SQL  |
| R-40 | FAIL | HTTP 500 / FAILED: R-40 status in 400/415/422 -> got HTTP 500; schema: JSON error body {error/message:string}, no stack/ |
| R-41 | FAIL | HTTP 200 / FAILED: R-41 status in 400/422 -> got HTTP 200 |
| R-42 | FAIL | HTTP 200 / FAILED: R-42 status in 400/422 -> got HTTP 200 |
| R-43 | FAIL | HTTP 200 / FAILED: R-43 status in 400/422 -> got HTTP 200 |
| R-44 | PASS | HTTP 200 |
| R-45 | PASS | HTTP 200 |
| R-46 | FAIL | HTTP 200 / FAILED: R-46 status in 400/422 -> got HTTP 200 |
| R-47 | FAIL | HTTP 200 / FAILED: R-47 status in 400/409/422 -> got HTTP 200 |
| R-48 | FAIL | HTTP 200 / FAILED: R-48 status in 400/422 -> got HTTP 200 |
| R-49 | PASS | HTTP 200 |
| R-50 | FAIL | HTTP 200 / FAILED: R-50 /users/me has no password field |
| R-51 | PASS | HTTP 200 |
| R-52 | FAIL | HTTP 413 / FAILED: schema: JSON error body {error/message:string}, no stack/SQL leak |

**5. Bugs** – 8 bugs, see [bugs/BUGS.md](bugs/BUGS.md) (GitHub issue links: TODO student).

### API 2: POST /api/cart (FR-07, Pool B)

**1. Generate** – 45 TCs in 4 steps (partitions → state → security → schema); file `testcases/TestCases_API2.xlsx`, source `testcases/build/api2_data.py`; prompt log: `ai-audit/AI_AUDIT_APPENDIX_PROMPTS.md`.

**2. Audit (proposed by the agent, reviewed and confirmed by the student on 2026-12-09)** – VALID 36 / INVALID 0 / INCOMPLETE 9

| TC | Label | Reasoning | Correction |
|---|---|---|---|
| C-01 | VALID | SEC-02: missing token must be refused with 401. |  |
| C-02 | VALID | Empty bearer value equals no token. |  |
| C-03 | VALID | Garbage JWT. |  |
| C-04 | VALID | Signature must be verified. |  |
| C-05 | VALID | Classic JWT alg=none attack; the token string is built in Setup. |  |
| C-06 | INCOMPLETE | Spec says header `Authorization: Bearer <token>`; behaviour without scheme is not defined (SUT splits on space). | Accept 401/403; note ambiguity. |
| C-07 | VALID | Happy path per spec 4.2. |  |
| C-08 | VALID | Product id mandatory. |  |
| C-09 | VALID | Invalid id partition. |  |
| C-10 | VALID | Invalid id partition. |  |
| C-11 | VALID | Non-existent product must be refused; FR-07 shows catalog products only. |  |
| C-12 | VALID | Type partition. |  |
| C-13 | VALID | Type partition. |  |
| C-14 | INCOMPLETE | Spec body lists name but never says it is mandatory; server could derive it from the catalog. | Accept 400 or 200-with-catalog-name; verify cart content. |
| C-15 | VALID | Consistency id/name; verified in cart content, not just status. |  |
| C-16 | VALID | Core business-logic security: client price must not be trusted (FR-08 states backend recomputes totals). |  |
| C-17 | VALID | Price partition (<0). |  |
| C-18 | VALID | Price partition (=0). |  |
| C-19 | VALID | Price type partition. |  |
| C-20 | INCOMPLETE | Spec lists price in body but a server-priced cart is a valid design; assertion is intentionally lenient. | Keep lenient: 200 with catalog price or 400. |
| C-21 | VALID | Quantity mandatory. |  |
| C-22 | VALID | Quantity lower bound >= 1 (assumption from cart semantics). |  |
| C-23 | VALID | Negative quantity. |  |
| C-24 | VALID | Quantity must be integer. |  |
| C-25 | INCOMPLETE | Some APIs coerce numeric strings; spec silent on JSON typing. | Keep 400 but flag as assumption. |
| C-26 | VALID | Lower boundary. |  |
| C-27 | INCOMPLETE | No max quantity or stock figure in the spec, so 'huge' threshold is arbitrary. | Document 999,999,999 as assumed limit; student confirms. |
| C-28 | VALID | Null partition. |  |
| C-29 | VALID | Explicit FR-07 rule: same product increases quantity, no new line. |  |
| C-30 | VALID | Complements C-29. |  |
| C-31 | INCOMPLETE | Product 4 name/price are hard-coded from the seed data; breaks if seed changes. Status list is too lenient. | Keep, but read name/price from GET /api/products/4 in a later refactor. |
| C-32 | VALID | IDOR on cart read, verified by second user. |  |
| C-33 | VALID | Horizontal privilege escalation via body field. |  |
| C-34 | VALID | State persistence across sessions. |  |
| C-35 | VALID | SEC-05. |  |
| C-36 | VALID | SEC-04 analogue. |  |
| C-37 | VALID | Shape partition. |  |
| C-38 | VALID | Empty body object. |  |
| C-39 | VALID | Robustness. |  |
| C-40 | VALID | Mass assignment on cart line. |  |
| C-41 | INCOMPLETE | Spec silent on content types. | Accept 400/415/422. |
| C-42 | INCOMPLETE | Spec 4.2 gives no response body; {message} is observed behaviour, not requirement. | Keep as regression guard; record as 'observed' schema. |
| C-43 | VALID | Schema of error responses. |  |
| C-44 | INCOMPLETE | Cart GET shape is not documented in the spec, only inferred from the POST body. | Treat as observed schema; student to confirm. |
| C-45 | VALID | Protocol check. |  |

**3. Extend** – 6 own TCs (proposed by the agent, reviewed and kept by the student on 2026-12-09):

| TC | Title | Why the AI missed it |
|---|---|---|
| C-46 | Add a product that was deleted by admin (stale id) | API trait: needs a cross-endpoint state (create then delete a product); AI generated each endpoint in isolation (prompt quality). |
| C-47 | id sent as string '1' then number 1 is accumulated into one line | Model limitation: JSON type-coercion bypass of the 'accumulate' rule is subtle; AI tested accumulate with identical payloads only. |
| C-48 | Decimal price tamper (0.01) for product 1 | Prompt quality: I asked for 'price tampering'; AI picked only 1 and negative values, not decimals. |
| C-49 | Cart flooding: 150 adds in a burst are limited (429/400) | Model limitation: AI treats the cart as small data; resource-exhaustion is non-functional and not in FR-07. |
| C-50 | Quantity overflow: two adds of 2147483647 do not overflow/negate | Model limitation: integer-overflow boundary values are rarely emitted unless explicitly requested. |
| C-51 | Token of a user deleted by admin is rejected | API trait: JWT is stateless; revocation after user deletion is a state-transition issue across admin and cart APIs that the AI did not connect. |

**4. Execute** – Newman `newman-reports/api2.html` (host `localhost:3000`): 51 executed, **19 passed, 32 failed**.

| TC | Result | Observed |
|---|---|---|
| C-01 | PASS | HTTP 401 |
| C-02 | PASS | HTTP 401 |
| C-03 | PASS | HTTP 403 |
| C-04 | PASS | HTTP 403 |
| C-05 | PASS | HTTP 403 |
| C-06 | PASS | HTTP 401 |
| C-07 | PASS | HTTP 200 |
| C-08 | FAIL | HTTP 200 / FAILED: C-08 status in 400/422 -> got HTTP 200 |
| C-09 | FAIL | HTTP 200 / FAILED: C-09 status in 400/404/422 -> got HTTP 200 |
| C-10 | FAIL | HTTP 200 / FAILED: C-10 status in 400/404/422 -> got HTTP 200 |
| C-11 | FAIL | HTTP 200 / FAILED: C-11 status in 400/404 -> got HTTP 200 |
| C-12 | FAIL | HTTP 200 / FAILED: C-12 status in 400/422 -> got HTTP 200 |
| C-13 | FAIL | HTTP 200 / FAILED: C-13 status in 400/404/422 -> got HTTP 200 |
| C-14 | PASS | HTTP 200 |
| C-15 | FAIL | HTTP 200 / FAILED: C-15 no cart line pairs id 1 with the wrong name |
| C-16 | FAIL | HTTP 200 / FAILED: C-16 cart never stores client price 1 for product 1 |
| C-17 | FAIL | HTTP 200 / FAILED: C-17 cart never stores negative price |
| C-18 | FAIL | HTTP 200 / FAILED: C-18 cart never stores price 0 |
| C-19 | FAIL | HTTP 200 / FAILED: C-19 cart never stores non-numeric price |
| C-20 | PASS | HTTP 200 |
| C-21 | FAIL | HTTP 200 / FAILED: C-21 status in 400/422 -> got HTTP 200 |
| C-22 | FAIL | HTTP 200 / FAILED: C-22 status in 400/422 -> got HTTP 200 |
| C-23 | FAIL | HTTP 200 / FAILED: C-23 status in 400/422 -> got HTTP 200 |
| C-24 | FAIL | HTTP 200 / FAILED: C-24 status in 400/422 -> got HTTP 200 |
| C-25 | FAIL | HTTP 200 / FAILED: C-25 status in 400/422 -> got HTTP 200 |
| C-26 | PASS | HTTP 200 |
| C-27 | FAIL | HTTP 200 / FAILED: C-27 status in 400/422 -> got HTTP 200 |
| C-28 | FAIL | HTTP 200 / FAILED: C-28 status in 400/422 -> got HTTP 200 |
| C-29 | FAIL | HTTP 200 / FAILED: C-29 product 3 appears in ONE line with quantity 2 |
| C-30 | PASS | HTTP 200 |
| C-31 | PASS | HTTP 200 |
| C-32 | PASS | HTTP 200 |
| C-33 | PASS | HTTP 200 |
| C-34 | PASS | HTTP 200 |
| C-35 | PASS | HTTP 200 |
| C-36 | FAIL | HTTP 200 / FAILED: C-36 cart must not return raw <img onerror> |
| C-37 | FAIL | HTTP 200 / FAILED: C-37 status in 400/422 -> got HTTP 200 |
| C-38 | FAIL | HTTP 200 / FAILED: C-38 status in 400/422 -> got HTTP 200 |
| C-39 | FAIL | HTTP 400 / FAILED: schema: JSON error body {error/message:string}, no stack/SQL leak |
| C-40 | FAIL | HTTP 200 / FAILED: C-40 no cart line stores a client-supplied discount |
| C-41 | FAIL | HTTP 200 / FAILED: C-41 status in 400/415/422 -> got HTTP 200 |
| C-42 | PASS | HTTP 200 |
| C-43 | PASS | HTTP 401 |
| C-44 | FAIL | HTTP 200 / FAILED: C-44 every cart line has the required typed fields |
| C-45 | PASS | HTTP 200 |
| C-46 | FAIL | HTTP 200 / FAILED: C-46 status in 400/404 -> got HTTP 200 |
| C-47 | FAIL | HTTP 200 / FAILED: C-47 no duplicated lines for product 2 (type-coercion bypass) |
| C-48 | FAIL | HTTP 200 / FAILED: C-48 cart never stores 0.01 |
| C-49 | FAIL | HTTP 200 / FAILED: C-49 burst of 150 adds triggers a limit (some 4xx) |
| C-50 | FAIL | HTTP 200 / FAILED: C-50 status in 400/422 -> got HTTP 200 |
| C-51 | FAIL | HTTP 200 / FAILED: C-51 status in 401/403 -> got HTTP 200 |

**5. Bugs** – 7 bugs, see [bugs/BUGS.md](bugs/BUGS.md) (GitHub issue links: TODO student).

### API 3: POST /api/products (FR-15, Pool C)

**1. Generate** – 50 TCs in 4 steps (partitions → state → security → schema); file `testcases/TestCases_API3.xlsx`, source `testcases/build/api3_data.py`; prompt log: `ai-audit/AI_AUDIT_APPENDIX_PROMPTS.md`.

**2. Audit (proposed by the agent, reviewed and confirmed by the student on 2026-12-09)** – VALID 38 / INVALID 1 / INCOMPLETE 11

| TC | Label | Reasoning | Correction |
|---|---|---|---|
| P-01 | VALID | SEC-02/FR-12: all POST /api/products must need a JWT. |  |
| P-02 | VALID | FR-12/SEC-03: role=admin required; customer must get 403. |  |
| P-03 | VALID | Authorization precedes validation (prevents info leak). |  |
| P-04 | VALID | Happy path per spec 3.3. |  |
| P-05 | VALID | Invalid token. |  |
| P-06 | VALID | alg=none attack with admin role. |  |
| P-07 | VALID | Signature verification. |  |
| P-08 | VALID | FR-15: name required. |  |
| P-09 | VALID | FR-15: name required. |  |
| P-10 | VALID | Whitespace equals empty. |  |
| P-11 | VALID | FR-15: max 255 - boundary. |  |
| P-12 | VALID | FR-15: max 255 - boundary+1. |  |
| P-13 | VALID | Unicode. |  |
| P-14 | VALID | Type partition. |  |
| P-15 | VALID | FR-15 price required. |  |
| P-16 | VALID | FR-15 price > 0 boundary. |  |
| P-17 | VALID | Negative price. |  |
| P-18 | INCOMPLETE | Smallest valid value depends on whether decimals are allowed; spec says only 'positive number'. | Keep 1 for integer; see P-19 for decimals. |
| P-19 | INCOMPLETE | DB column is INTEGER-typed and spec says only 'positive'; expected result is ambiguous. | Lenient 200/400; student to decide with lecturer. |
| P-20 | VALID | Type partition. |  |
| P-21 | INCOMPLETE | Numeric-string coercion not specified. | Lenient 200/400. |
| P-22 | VALID | Null partition. |  |
| P-23 | INCOMPLETE | Spec defines no maximum price; 1e308 is arbitrary but overflow-safety is legitimate. | Keep as robustness; mark assumption. |
| P-24 | INCOMPLETE | FR-15 lists mandatory fields (name, price, category) only; optional-ness of description is inferred. | Keep; derived from 'mandatory' list. |
| P-25 | INCOMPLETE | No max length for description in spec. | Treat 200 as assumption. |
| P-26 | VALID | Valid URL. |  |
| P-27 | INCOMPLETE | Spec gives no imageUrl validation rule; format check is a hardening expectation. | Keep 400 but mark assumption; related to P-28 (security). |
| P-28 | VALID | javascript: URLs render as XSS in img/link contexts (SEC-04). |  |
| P-29 | VALID | imageUrl optional (CSV import example uses empty). |  |
| P-30 | VALID | FR-15 category required. |  |
| P-31 | VALID | FR-15: choose from existing list. |  |
| P-32 | VALID | Type partition. |  |
| P-33 | VALID | Invalid id. |  |
| P-34 | VALID | Null partition. |  |
| P-35 | VALID | FR-15 CRUD round trip via GET. |  |
| P-36 | VALID | Listing side-effect. |  |
| P-37 | VALID | FR-15 'only that product changes' spirit; verifies isolation. |  |
| P-38 | INCOMPLETE | Duplicate products are not forbidden by FR-15; 400/409 is a business assumption. | Keep as 'clarify requirement' item; severity Low if confirmed. |
| P-39 | VALID | SEC-05. |  |
| P-40 | VALID | SEC-04 stored XSS via API. |  |
| P-41 | VALID | SEC-04. |  |
| P-42 | VALID | Primary-key mass assignment. |  |
| P-43 | INCOMPLETE | Assertion only checks the response, not stored state (no such field on product). | Weak TC: keep as low-value, replace with GET check later. |
| P-44 | VALID | Robustness. |  |
| P-45 | VALID | Required-fields check. |  |
| P-46 | INCOMPLETE | Spec silent on content types. | Accept 400/415/422. |
| P-47 | VALID | Spec 3.3 shows no response example; observed shape. Kept as regression guard. |  |
| P-48 | INCOMPLETE | Spec defines no error schema. | Define as 'JSON with error or message'. |
| P-49 | VALID | Protocol check. |  |
| P-50 | INVALID | This asserts the shape of GET /api/products/:id, a different endpoint than the one under test. | Keep only as side-effect verification; do not count as an API-3 schema TC. |

**3. Extend** – 6 own TCs (proposed by the agent, reviewed and kept by the student on 2026-12-09):

| TC | Title | Why the AI missed it |
|---|---|---|
| P-51 | Privilege-escalation chain: self-registered role=admin account creates a product | API trait: needs chaining of two endpoints (register + products); AI generated role tests with the fixed admin/user tokens only. |
| P-52 | PUT /api/products/:id without token must not modify a product | Prompt quality: I scoped to POST only; the missing auth on sibling PUT/DELETE is found only by adjacent-method thinking (FR-12 lists them). |
| P-53 | DELETE /api/products/:id without token must not delete a product | Same as P-52 - destructive side effect of the same missing access control. |
| P-54 | Leading/trailing whitespace in name is trimmed | Model limitation: AI focuses on invalid input; normalisation of valid-but-sloppy input is a subtle expectation. |
| P-55 | price: 9007199254740993 (above JS safe integer) | Model limitation: numeric precision at 2^53 is a JS-specific boundary the model did not propose. |
| P-56 | Side effect: GET /api/products/:id returns price as a number for every product (ids 2 and 4) | Prompt quality/API trait: bug depends on id parity (even ids return price as string) - only visible when checking several created/seeded products, not with a single round-trip. |

**4. Execute** – Newman `newman-reports/api3.html` (host `localhost:3000`): 56 executed, **19 passed, 37 failed**.

| TC | Result | Observed |
|---|---|---|
| P-01 | FAIL | HTTP 200 / FAILED: P-01 status in 401 -> got HTTP 200 |
| P-02 | FAIL | HTTP 200 / FAILED: P-02 status in 403 -> got HTTP 200 |
| P-03 | FAIL | HTTP 200 / FAILED: P-03 status in 401/403 -> got HTTP 200 |
| P-04 | PASS | HTTP 200 |
| P-05 | FAIL | HTTP 200 / FAILED: P-05 status in 401/403 -> got HTTP 200 |
| P-06 | FAIL | HTTP 200 / FAILED: P-06 status in 401/403 -> got HTTP 200 |
| P-07 | FAIL | HTTP 200 / FAILED: P-07 status in 401/403 -> got HTTP 200 |
| P-08 | FAIL | HTTP 200 / FAILED: P-08 status in 400/422 -> got HTTP 200 |
| P-09 | FAIL | HTTP 200 / FAILED: P-09 status in 400/422 -> got HTTP 200 |
| P-10 | FAIL | HTTP 200 / FAILED: P-10 status in 400/422 -> got HTTP 200 |
| P-11 | PASS | HTTP 200 |
| P-12 | FAIL | HTTP 200 / FAILED: P-12 status in 400/422 -> got HTTP 200 |
| P-13 | PASS | HTTP 200 |
| P-14 | FAIL | HTTP 200 / FAILED: P-14 status in 400/422 -> got HTTP 200 |
| P-15 | FAIL | HTTP 200 / FAILED: P-15 status in 400/422 -> got HTTP 200 |
| P-16 | FAIL | HTTP 200 / FAILED: P-16 status in 400/422 -> got HTTP 200 |
| P-17 | FAIL | HTTP 200 / FAILED: P-17 status in 400/422 -> got HTTP 200 |
| P-18 | PASS | HTTP 200 |
| P-19 | PASS | HTTP 200 |
| P-20 | FAIL | HTTP 200 / FAILED: P-20 status in 400/422 -> got HTTP 200 |
| P-21 | PASS | HTTP 200 |
| P-22 | FAIL | HTTP 200 / FAILED: P-22 status in 400/422 -> got HTTP 200 |
| P-23 | FAIL | HTTP 200 / FAILED: P-23 status in 400/422 -> got HTTP 200 |
| P-24 | PASS | HTTP 200 |
| P-25 | PASS | HTTP 200 |
| P-26 | PASS | HTTP 200 |
| P-27 | FAIL | HTTP 200 / FAILED: P-27 status in 400/422 -> got HTTP 200 |
| P-28 | FAIL | HTTP 200 / FAILED: P-28 status in 400/422 -> got HTTP 200 |
| P-29 | PASS | HTTP 200 |
| P-30 | FAIL | HTTP 200 / FAILED: P-30 status in 400/422 -> got HTTP 200 |
| P-31 | FAIL | HTTP 200 / FAILED: P-31 status in 400/404/422 -> got HTTP 200 |
| P-32 | FAIL | HTTP 200 / FAILED: P-32 status in 400/422 -> got HTTP 200 |
| P-33 | FAIL | HTTP 200 / FAILED: P-33 status in 400/404/422 -> got HTTP 200 |
| P-34 | FAIL | HTTP 200 / FAILED: P-34 status in 400/422 -> got HTTP 200 |
| P-35 | PASS | HTTP 200 |
| P-36 | PASS | HTTP 200 |
| P-37 | PASS | HTTP 200 |
| P-38 | FAIL | HTTP 200 / FAILED: P-38 duplicate rejected (400/409) |
| P-39 | PASS | HTTP 200 |
| P-40 | FAIL | HTTP 200 / FAILED: P-40 stored name has no raw <script> |
| P-41 | FAIL | HTTP 200 / FAILED: P-41 stored description has no raw <img onerror> |
| P-42 | PASS | HTTP 200 |
| P-43 | PASS | HTTP 200 |
| P-44 | FAIL | HTTP 400 / FAILED: schema: JSON error body {error/message:string}, no stack/SQL leak |
| P-45 | FAIL | HTTP 200 / FAILED: P-45 status in 400/422 -> got HTTP 200 |
| P-46 | FAIL | HTTP 500 / FAILED: P-46 status in 400/415/422 -> got HTTP 500; schema: JSON error body {error/message:string}, no stack/ |
| P-47 | PASS | HTTP 200 |
| P-48 | FAIL | HTTP 200 / FAILED: P-48 status in 400/422 -> got HTTP 200 |
| P-49 | PASS | HTTP 200 |
| P-50 | PASS | HTTP 200 |
| P-51 | FAIL | HTTP 200 / FAILED: P-51 status in 403 -> got HTTP 200 |
| P-52 | FAIL | HTTP 200 / FAILED: P-52 status in 401/403 -> got HTTP 200; P-52 victim product name unchanged |
| P-53 | FAIL | HTTP 200 / FAILED: P-53 status in 401/403 -> got HTTP 200; P-53 victim product still exists |
| P-54 | FAIL | HTTP 200 / FAILED: P-54 stored name is trimmed |
| P-55 | FAIL | HTTP 200 / FAILED: P-55 status in 400/422 -> got HTTP 200 |
| P-56 | FAIL | HTTP 200 / FAILED: P-56 price of product 2 is a JSON number |

**5. Bugs** – 10 bugs, see [bugs/BUGS.md](bugs/BUGS.md) (GitHub issue links: TODO student).
