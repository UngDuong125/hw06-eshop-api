# Bug reports
| ID | API | Title | Severity | Found by (AI missed?) | GitHub issue | Screenshot |
|---|---|---|---|---|---|---|
| BUG-A1-01 | API1 | Register accepts missing/empty name, email, password (no required-field validation) | High | AI TC R-05..R-09, R-14, R-15, R-43 | TODO (student files) | bugs/screenshots/BUG-A1-01.png (TODO student) |
| BUG-A1-02 | API1 | No email format validation (accepts 'userdomain.com', 'a@', spaces, SQL tautology, array) | High | AI TC R-10..R-13, R-30, R-42; Own R-48 | TODO (student files) | bugs/screenshots/BUG-A1-02.png (TODO student) |
| BUG-A1-03 | API1 | Password policy not enforced (7 chars, no upper/lower/digit/special accepted) | High | AI TC R-16, R-18..R-22, R-41 | TODO (student files) | bugs/screenshots/BUG-A1-03.png (TODO student) |
| BUG-A1-04 | API1 | Duplicate emails allowed (exact, case-variant, trailing-space, seeded admin email) | Critical | AI TC R-23, R-24, R-25; Own R-47 | TODO (student files) | bugs/screenshots/BUG-A1-04.png (TODO student) |
| BUG-A1-05 | API1 | Plaintext passwords stored and returned (login and GET /api/users/me expose `password`) | Critical | AI TC R-35; Own R-50 | TODO (student files) | bugs/screenshots/BUG-A1-05.png (TODO student) |
| BUG-A1-06 | API1 | Stored XSS: name with <script> stored unmodified | Medium | AI TC R-32 | TODO (student files) | bugs/screenshots/BUG-A1-06.png (TODO student) |
| BUG-A1-07 | API1 | Missing/wrong-type body causes 500 with stack trace in HTML (info disclosure) | Medium | AI TC R-38..R-40, R-46, R-52 | TODO (student files) | bugs/screenshots/BUG-A1-07.png (TODO student) |
| BUG-A1-08 | API1 | No rate limiting on registration (30 rapid requests all accepted) | Low | AI TC R-37 | TODO (student files) | bugs/screenshots/BUG-A1-08.png (TODO student) |
| BUG-B1-01 | API2 | Cart accepts any body: missing/zero/negative/float/string id and quantity, {} and arrays (no validation) | High | AI TC C-08..C-13, C-21..C-25, C-27, C-28, C-37, C-38, C-41; Own C-50 | TODO (student files) | bugs/screenshots/BUG-B1-01.png (TODO student) |
| BUG-B1-02 | API2 | Client-supplied price/name trusted: tampered price (1, 0, -100, 0.01, 'abc') and mismatching name stored in cart | Critical | AI TC C-15..C-19; Own C-48 | TODO (student files) | bugs/screenshots/BUG-B1-02.png (TODO student) |
| BUG-B1-03 | API2 | Non-existent / deleted product id can be added to cart | Medium | AI TC C-11; Own C-46 | TODO (student files) | bugs/screenshots/BUG-B1-03.png (TODO student) |
| BUG-B1-04 | API2 | Adding the same product twice creates two lines instead of increasing quantity | High | AI TC C-29; Own C-47 | TODO (student files) | bugs/screenshots/BUG-B1-04.png (TODO student) |
| BUG-B1-05 | API2 | Stored XSS payload in name and arbitrary extra fields (discount) are persisted in cart | Medium | AI TC C-36, C-40 | TODO (student files) | bugs/screenshots/BUG-B1-05.png (TODO student) |
| BUG-B1-06 | API2 | JWT of a deleted user is still accepted (stateless token, no user check) | Medium | Own C-51 | TODO (student files) | bugs/screenshots/BUG-B1-06.png (TODO student) |
| BUG-B1-07 | API2 | No cart size/rate limit (150 burst adds accepted) and malformed JSON returns HTML error page | Low | Own C-49; AI TC C-39 | TODO (student files) | bugs/screenshots/BUG-B1-07.png (TODO student) |
