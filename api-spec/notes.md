# Per-API contract notes (extracted from `api_specification.md` + SUT `README.md` SRS) – student 23120034

Base URL `http://localhost:3000`. Seed accounts (SRS §1): admin `admin@eshop.com / Admin123!`, user `test@eshop.com / Test1234!`.
Seed products: id 1 iPhone 15 Pro Max (30,000,000), 2 Samsung Galaxy S24 Ultra (28,000,000), 3 MacBook Pro M3 (45,000,000), 4, 5. Categories: 1 Điện thoại, 2 Laptop, 3 Phụ kiện.
Note: the API spec lists only the 200 success body; error codes/bodies are **not specified**, so expected error codes in the TCs are accepted *ranges* (e.g. 400/422) – an explicit assumption, recorded in the audit (INCOMPLETE).

## API 1 – `POST /api/register` (FR-01, Pool A)
| Item | Contract |
|---|---|
| Body | `{name, email, password}` (JSON) |
| Success | `200 {"message":"User registered successfully","id":<int>}` |
| Rules (SRS FR-01) | name, email, password mandatory; email format `user@domain.com` and **unique**; password ≥ 8 chars with ≥1 upper, ≥1 lower, ≥1 digit, ≥1 special from `@ $ ! % * ? &`; confirm-password must match (UI field, not in API body) |
| SEC refs | SEC-01 (no plaintext password), SEC-05 (parameterized SQL), SEC-04 (escape output), SEC-06 (no role assignment from client) |

## API 2 – `POST /api/cart` (FR-07, Pool B)
| Item | Contract |
|---|---|
| Auth | `Authorization: Bearer <JWT>` (SEC-02) |
| Body | `{id, name, price, quantity}` |
| Success | `200` (observed body `{"message":"Added to cart"}`; not in spec) |
| Rules (SRS FR-07/FR-08) | adding the same product **increases quantity**, no new line; backend must not trust client prices/totals (FR-08) |
| SEC refs | SEC-02 token required/valid, IDOR between users, SEC-05 SQLi, SEC-04 XSS |
| Related | `GET /api/cart` used to verify side effects |

## API 3 – `POST /api/products` (FR-15, Pool C, admin)
| Item | Contract |
|---|---|
| Auth | admin JWT; `role='admin'` in token (SEC-03, FR-12) |
| Body | `{name, price, description, imageUrl, category_id}` |
| Success | `200` (observed body `{"message":"Product created","id":<int>}`) |
| Rules (SRS FR-15) | name mandatory ≤255; price mandatory and > 0; category mandatory, chosen from existing categories; editing one product must not change others |
| SEC refs | SEC-02, SEC-03, SEC-04, SEC-05 |
| Related | `GET /api/products/:id`, `GET /api/products` (verify); `DELETE /api/products/:id` (clean-up) |

## Gaps / ambiguities found while reading (to raise in the report)
1. No error status codes or error-body schema in the API spec.
2. Spec says nothing about max length of name/description at registration, or about price decimals.
3. `confirmPassword` appears in FR-01 only as a UI requirement.
4. SEC-01..07 are defined in the SRS (README of the SUT), not in `api_specification.md`.
