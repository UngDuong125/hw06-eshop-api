# Bug reports
| ID | API | Title | Severity | Found by (AI missed?) | GitHub issue | Screenshot |
|---|---|---|---|---|---|---|
| BUG-A1-01 | API1 | Register accepts missing/empty name, email, password (no required-field validation) | High | AI TC R-05..R-09, R-14, R-15, R-43 | TODO (student files) | [BUG-A1-01.png](screenshots/BUG-A1-01.png) |
| BUG-A1-02 | API1 | No email format validation (accepts 'userdomain.com', 'a@', spaces, SQL tautology, array) | High | AI TC R-10..R-13, R-30, R-42; Own R-48 | TODO (student files) | [BUG-A1-02.png](screenshots/BUG-A1-02.png) |
| BUG-A1-03 | API1 | Password policy not enforced (7 chars, no upper/lower/digit/special accepted) | High | AI TC R-16, R-18..R-22, R-41 | TODO (student files) | [BUG-A1-03.png](screenshots/BUG-A1-03.png) |
| BUG-A1-04 | API1 | Duplicate emails allowed (exact, case-variant, trailing-space, seeded admin email) | Critical | AI TC R-23, R-24, R-25; Own R-47 | TODO (student files) | [BUG-A1-04.png](screenshots/BUG-A1-04.png) |
| BUG-A1-05 | API1 | Plaintext passwords stored and returned (login and GET /api/users/me expose `password`) | Critical | AI TC R-35; Own R-50 | TODO (student files) | [BUG-A1-05.png](screenshots/BUG-A1-05.png) |
| BUG-A1-06 | API1 | Stored XSS: name with <script> stored unmodified | Medium | AI TC R-32 | TODO (student files) | [BUG-A1-06.png](screenshots/BUG-A1-06.png) |
| BUG-A1-07 | API1 | Missing/wrong-type body causes 500 with stack trace in HTML (info disclosure) | Medium | AI TC R-38..R-40, R-46, R-52 | TODO (student files) | [BUG-A1-07.png](screenshots/BUG-A1-07.png) |
| BUG-A1-08 | API1 | No rate limiting on registration (30 rapid requests all accepted) | Low | AI TC R-37 | TODO (student files) | [BUG-A1-08.png](screenshots/BUG-A1-08.png) |
| BUG-B1-01 | API2 | Cart accepts any body: missing/zero/negative/float/string id and quantity, {} and arrays (no validation) | High | AI TC C-08..C-13, C-21..C-25, C-27, C-28, C-37, C-38, C-41; Own C-50 | TODO (student files) | [BUG-B1-01.png](screenshots/BUG-B1-01.png) |
| BUG-B1-02 | API2 | Client-supplied price/name trusted: tampered price (1, 0, -100, 0.01, 'abc') and mismatching name stored in cart | Critical | AI TC C-15..C-19; Own C-48 | TODO (student files) | [BUG-B1-02.png](screenshots/BUG-B1-02.png) |
| BUG-B1-03 | API2 | Non-existent / deleted product id can be added to cart | Medium | AI TC C-11; Own C-46 | TODO (student files) | [BUG-B1-03.png](screenshots/BUG-B1-03.png) |
| BUG-B1-04 | API2 | Adding the same product twice creates two lines instead of increasing quantity | High | AI TC C-29; Own C-47 | TODO (student files) | [BUG-B1-04.png](screenshots/BUG-B1-04.png) |
| BUG-B1-05 | API2 | Stored XSS payload in name and arbitrary extra fields (discount) are persisted in cart | Medium | AI TC C-36, C-40 | TODO (student files) | [BUG-B1-05.png](screenshots/BUG-B1-05.png) |
| BUG-B1-06 | API2 | JWT of a deleted user is still accepted (stateless token, no user check) | Medium | Own C-51 | TODO (student files) | [BUG-B1-06.png](screenshots/BUG-B1-06.png) |
| BUG-B1-07 | API2 | No cart size/rate limit (150 burst adds accepted) and malformed JSON returns HTML error page | Low | Own C-49; AI TC C-39 | TODO (student files) | [BUG-B1-07.png](screenshots/BUG-B1-07.png) |
| BUG-C1-01 | API3 | POST /api/products requires no authentication (anonymous and invalid/forged tokens create products) | Critical | AI TC P-01, P-05, P-06, P-07 | TODO (student files) | [BUG-C1-01.png](screenshots/BUG-C1-01.png) |
| BUG-C1-02 | API3 | No role check: a customer token can create products (also a user registered with role=admin) | Critical | AI TC P-02, P-03; Own P-51 | TODO (student files) | [BUG-C1-02.png](screenshots/BUG-C1-02.png) |
| BUG-C1-03 | API3 | No input validation on name/price/category_id (empty, 256+ chars, non-string, price 0/negative/non-numeric/null/huge, missing or non-existent category) | High | AI TC P-08..P-10, P-12, P-14..P-17, P-20, P-22, P-23, P-30..P-34, P-45, P-48; Own P-55 | TODO (student files) | [BUG-C1-03.png](screenshots/BUG-C1-03.png) |
| BUG-C1-04 | API3 | imageUrl not validated (accepts 'not a url' and javascript: URLs) | Medium | AI TC P-27, P-28 | TODO (student files) | [BUG-C1-04.png](screenshots/BUG-C1-04.png) |
| BUG-C1-05 | API3 | Stored XSS: <script> in name and <img onerror> in description stored raw and returned by GET | Medium | AI TC P-40, P-41 | TODO (student files) | [BUG-C1-05.png](screenshots/BUG-C1-05.png) |
| BUG-C1-06 | API3 | PUT and DELETE /api/products/:id also work without any token (any visitor can modify/delete products) | Critical | Own P-52, P-53 | TODO (student files) | [BUG-C1-06.png](screenshots/BUG-C1-06.png) |
| BUG-C1-07 | API3 | Duplicate products allowed and names not trimmed | Low | AI TC P-38; Own P-54 | TODO (student files) | [BUG-C1-07.png](screenshots/BUG-C1-07.png) |
| BUG-C1-08 | API3 | GET /api/products/:id returns price as string for even ids and 200 '{}' for non-existent id | Medium | Own P-56 (found while verifying side effects) | TODO (student files) | [BUG-C1-08.png](screenshots/BUG-C1-08.png) |
| BUG-C1-09 | API3 | Malformed JSON / text/plain body give HTML error pages (500 with stack for text/plain) | Low | AI TC P-44, P-46 | TODO (student files) | [BUG-C1-09.png](screenshots/BUG-C1-09.png) |
| BUG-C1-10 | API3 | SQL injection in GET /api/products?search= (string concatenation; DB error echoed as HTML) | High | Exploratory (side-check, no TC) - AI TCs focused on POST body | TODO (student files) | [BUG-C1-10.png](screenshots/BUG-C1-10.png) |
