# API 3 bug details / GitHub issue drafts (student must file these and attach the screenshot listed per bug)

## BUG-C1-01 - POST /api/products requires no authentication (anonymous and invalid/forged tokens create products)
**Severity:** Critical  
**Spec ref:** SEC-02, FR-12  
**Detected by:** AI TC P-01, P-05, P-06, P-07  

**Steps to reproduce**
1. Start SUT (`node server.js`, http://localhost:3000).
2. POST /api/products without Authorization header, body {"name":"X","price":1,"category_id":1}

**Actual:** 200 {message:'Product created', id}  
**Expected:** 401 Unauthorized  
**Evidence:** `newman-reports/api3.html`; screenshot `bugs/screenshots/BUG-C1-01.png` (real console capture of the repro `bugs/repro/BUG-C1-01.ps1`; attach it to the GitHub issue).

## BUG-C1-02 - No role check: a customer token can create products (also a user registered with role=admin)
**Severity:** Critical  
**Spec ref:** SEC-03, FR-12: role='admin' required  
**Detected by:** AI TC P-02, P-03; Own P-51  

**Steps to reproduce**
1. Start SUT (`node server.js`, http://localhost:3000).
2. Login as test@eshop.com, POST /api/products with that token

**Actual:** 200 Product created  
**Expected:** 403 Forbidden  
**Evidence:** `newman-reports/api3.html`; screenshot `bugs/screenshots/BUG-C1-02.png` (real console capture of the repro `bugs/repro/BUG-C1-02.ps1`; attach it to the GitHub issue).

## BUG-C1-03 - No input validation on name/price/category_id (empty, 256+ chars, non-string, price 0/negative/non-numeric/null/huge, missing or non-existent category)
**Severity:** High  
**Spec ref:** FR-15: name required <=255, price > 0, category from list  
**Detected by:** AI TC P-08..P-10, P-12, P-14..P-17, P-20, P-22, P-23, P-30..P-34, P-45, P-48; Own P-55  

**Steps to reproduce**
1. Start SUT (`node server.js`, http://localhost:3000).
2. POST /api/products as admin with {} or {"name":"","price":-1,"category_id":9999}

**Actual:** 200 Product created (rows with null/negative values)  
**Expected:** 400 validation error  
**Evidence:** `newman-reports/api3.html`; screenshot `bugs/screenshots/BUG-C1-03.png` (real console capture of the repro `bugs/repro/BUG-C1-03.ps1`; attach it to the GitHub issue).

## BUG-C1-04 - imageUrl not validated (accepts 'not a url' and javascript: URLs)
**Severity:** Medium  
**Spec ref:** SEC-04 / data integrity  
**Detected by:** AI TC P-27, P-28  

**Steps to reproduce**
1. Start SUT (`node server.js`, http://localhost:3000).
2. POST /api/products admin imageUrl='javascript:alert(1)'

**Actual:** 200 stored  
**Expected:** 400 invalid URL  
**Evidence:** `newman-reports/api3.html`; screenshot `bugs/screenshots/BUG-C1-04.png` (real console capture of the repro `bugs/repro/BUG-C1-04.ps1`; attach it to the GitHub issue).

## BUG-C1-05 - Stored XSS: <script> in name and <img onerror> in description stored raw and returned by GET
**Severity:** Medium  
**Spec ref:** SEC-04  
**Detected by:** AI TC P-40, P-41  

**Steps to reproduce**
1. Start SUT (`node server.js`, http://localhost:3000).
2. POST name='<script>alert(1)</script>' then GET /api/products/:id

**Actual:** raw script returned  
**Expected:** reject or sanitise  
**Evidence:** `newman-reports/api3.html`; screenshot `bugs/screenshots/BUG-C1-05.png` (real console capture of the repro `bugs/repro/BUG-C1-05.ps1`; attach it to the GitHub issue).

## BUG-C1-06 - PUT and DELETE /api/products/:id also work without any token (any visitor can modify/delete products)
**Severity:** Critical  
**Spec ref:** FR-12: POST/PUT/DELETE /api/products require admin  
**Detected by:** Own P-52, P-53  

**Steps to reproduce**
1. Start SUT (`node server.js`, http://localhost:3000).
2. curl -X DELETE http://localhost:3000/api/products/<id> (no header)

**Actual:** 200 'Product deleted', product gone  
**Expected:** 401/403  
**Evidence:** `newman-reports/api3.html`; screenshot `bugs/screenshots/BUG-C1-06.png` (real console capture of the repro `bugs/repro/BUG-C1-06.ps1`; attach it to the GitHub issue).

## BUG-C1-07 - Duplicate products allowed and names not trimmed
**Severity:** Low  
**Spec ref:** FR-15 (assumption: duplicates/whitespace)  
**Detected by:** AI TC P-38; Own P-54  

**Steps to reproduce**
1. Start SUT (`node server.js`, http://localhost:3000).
2. POST same body twice; POST name '   Trim  '

**Actual:** two products; name stored with spaces  
**Expected:** 409 or normalised  
**Evidence:** `newman-reports/api3.html`; screenshot `bugs/screenshots/BUG-C1-07.png` (real console capture of the repro `bugs/repro/BUG-C1-07.ps1`; attach it to the GitHub issue).

## BUG-C1-08 - GET /api/products/:id returns price as string for even ids and 200 '{}' for non-existent id
**Severity:** Medium  
**Spec ref:** FR-06/FR-15 schema consistency  
**Detected by:** Own P-56 (found while verifying side effects)  

**Steps to reproduce**
1. Start SUT (`node server.js`, http://localhost:3000).
2. GET /api/products/2 and GET /api/products/99999

**Actual:** price:"28000000" (string); 200 {}  
**Expected:** price number; 404 for missing  
**Evidence:** `newman-reports/api3.html`; screenshot `bugs/screenshots/BUG-C1-08.png` (real console capture of the repro `bugs/repro/BUG-C1-08.ps1`; attach it to the GitHub issue).

## BUG-C1-09 - Malformed JSON / text/plain body give HTML error pages (500 with stack for text/plain)
**Severity:** Low  
**Spec ref:** Error-schema/robustness  
**Detected by:** AI TC P-44, P-46  

**Steps to reproduce**
1. Start SUT (`node server.js`, http://localhost:3000).
2. POST /api/products Content-Type text/plain with admin token

**Actual:** HTTP 500 HTML  
**Expected:** 400/415 JSON  
**Evidence:** `newman-reports/api3.html`; screenshot `bugs/screenshots/BUG-C1-09.png` (real console capture of the repro `bugs/repro/BUG-C1-09.ps1`; attach it to the GitHub issue).

## BUG-C1-10 - SQL injection in GET /api/products?search= (string concatenation; DB error echoed as HTML)
**Severity:** High  
**Spec ref:** SEC-05  
**Detected by:** Exploratory (side-check, no TC) - AI TCs focused on POST body  

**Steps to reproduce**
1. Start SUT (`node server.js`, http://localhost:3000).
2. GET /api/products?search=%27

**Actual:** 500 '<h1>Database Error</h1> SQLITE_ERROR: unrecognized token'  
**Expected:** parameterized query, no DB error  
**Evidence:** `newman-reports/api3.html`; screenshot `bugs/screenshots/BUG-C1-10.png` (real console capture of the repro `bugs/repro/BUG-C1-10.ps1`; attach it to the GitHub issue).

