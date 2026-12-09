# Generated test cases - POST /api/register

Auth: `none` · fields: name, email, password · total **45** TCs

| Technique | # |
|---|---|
| BVA | 4 |
| EP | 29 |
| Security | 10 |
| State | 2 |

| ID | Title | Technique | Ref | Expected status |
|---|---|---|---|---|
| GR-01 | Valid request with typical data | EP | FR-01 | 200 |
| GR-02 | name: missing | EP | FR-01 | 400/422 |
| GR-03 | name: null | EP | FR-01 | 400/422 |
| GR-04 | name: empty string | EP | FR-01 | 400/422 |
| GR-05 | name: whitespace only | EP | FR-01 | 400/422 |
| GR-06 | name: BVA length = max (255) | BVA | FR-01 | 200 |
| GR-07 | name: BVA length = max+1 (256) | BVA | FR-01 | 400/422 |
| GR-08 | name: wrong type (number) | EP | FR-01 | 400/422 |
| GR-09 | name: wrong type (array) | EP | FR-01 | 400/422 |
| GR-10 | name: SQL injection payload | Security | SEC-05 | 200/400/422 |
| GR-11 | name: stored XSS payload | Security | SEC-04 | 200/400/422 |
| GR-12 | email: missing | EP | FR-01 | 400/422 |
| GR-13 | email: null | EP | FR-01 | 400/422 |
| GR-14 | email: empty string | EP | FR-01 | 400/422 |
| GR-15 | email: invalid format (no @) | EP | FR-01 | 400/422 |
| GR-16 | email: invalid format (no domain) | EP | FR-01 | 400/422 |
| GR-17 | email: invalid format (no local part) | EP | FR-01 | 400/422 |
| GR-18 | email: invalid format (space) | EP | FR-01 | 400/422 |
| GR-19 | email: invalid format (double @) | EP | FR-01 | 400/422 |
| GR-20 | email: invalid format (local part > 64 chars) | EP | FR-01 | 400/422 |
| GR-21 | email: valid with plus tag | EP | FR-01 | 200 |
| GR-22 | email: wrong type (array) | EP | FR-01 | 400/422 |
| GR-23 | email: SQL injection payload | Security | SEC-05 | 200/400/422 |
| GR-24 | email: stored XSS payload | Security | SEC-04 | 200/400/422 |
| GR-25 | password: missing | EP | FR-01 | 400/422 |
| GR-26 | password: null | EP | FR-01 | 400/422 |
| GR-27 | password: empty string | EP | FR-01 | 400/422 |
| GR-28 | password: BVA length = min (8), all classes | BVA | FR-01 | 200 |
| GR-29 | password: BVA length = min-1 (7), all classes | BVA | FR-01 | 400/422 |
| GR-30 | password: missing upper character | EP | FR-01 | 400/422 |
| GR-31 | password: missing lower character | EP | FR-01 | 400/422 |
| GR-32 | password: missing digit character | EP | FR-01 | 400/422 |
| GR-33 | password: missing special character | EP | FR-01 | 400/422 |
| GR-34 | password: wrong type (number) | EP | FR-01 | 400/422 |
| GR-35 | Empty JSON object {} | EP | FR-01 | 400/422 |
| GR-36 | Malformed JSON | Security | FR-01 | 400 |
| GR-37 | Body sent as text/plain | Security | FR-01 | 400/415 |
| GR-38 | JSON array instead of object | EP | FR-01 | 400/422 |
| GR-39 | Unknown extra field | EP | FR-01 | 200/400/422 |
| GR-40 | Mass assignment of server-owned fields ['role'] | Security | SEC-06 | 200/400/422 |
| GR-41 | Oversized payload (1 MB string) | Security | FR-01 | 400/413 |
| GR-42 | Duplicate email: same request sent twice | State | FR-01 | 400/409/422 |
| GR-43 | Duplicate email: case variant of an existing value | State | FR-01 | 400/409/422 |
| GR-44 | Mass assignment: role=admin is ignored (login shows role user) | Security | SEC-06 | 200/400/422 |
| GR-45 | Password is not returned / not stored in plaintext (login response) | Security | SEC-01 | 200 |
