# API 2 bug details / GitHub issue drafts (student must file these and attach the screenshot listed per bug)

## BUG-B1-01 - Cart accepts any body: missing/zero/negative/float/string id and quantity, {} and arrays (no validation)
**Severity:** High  
**Spec ref:** FR-07 / SRS cart rules  
**Detected by:** AI TC C-08..C-13, C-21..C-25, C-27, C-28, C-37, C-38, C-41; Own C-50  

**Steps to reproduce**
1. Start SUT (`node server.js`, http://localhost:3000).
2. POST /api/cart with user token and body {} , or {"id":"abc","quantity":-1}

**Actual:** 200 {message:'Added to cart'}; GET /api/cart then returns the junk lines (e.g. {} and quantity -5)  
**Expected:** 400 validation error  
**Evidence:** `newman-reports/api2.html`; screenshot `bugs/screenshots/BUG-B1-01.png` (real console capture of the repro `bugs/repro/BUG-B1-01.ps1`; attach it to the GitHub issue).

## BUG-B1-02 - Client-supplied price/name trusted: tampered price (1, 0, -100, 0.01, 'abc') and mismatching name stored in cart
**Severity:** Critical  
**Spec ref:** FR-07/FR-08: backend must not trust client price; SEC  
**Detected by:** AI TC C-15..C-19; Own C-48  

**Steps to reproduce**
1. Start SUT (`node server.js`, http://localhost:3000).
2. POST /api/cart {"id":1,"name":"iPhone 15 Pro Max","price":1,"quantity":1} then GET /api/cart

**Actual:** line stored with price 1 (catalog price 30,000,000)  
**Expected:** reject or use catalog price  
**Evidence:** `newman-reports/api2.html`; screenshot `bugs/screenshots/BUG-B1-02.png` (real console capture of the repro `bugs/repro/BUG-B1-02.ps1`; attach it to the GitHub issue).

## BUG-B1-03 - Non-existent / deleted product id can be added to cart
**Severity:** Medium  
**Spec ref:** FR-07: cart contains catalog products  
**Detected by:** AI TC C-11; Own C-46  

**Steps to reproduce**
1. Start SUT (`node server.js`, http://localhost:3000).
2. POST /api/cart {"id":99999,"name":"Ghost","price":5,"quantity":1}

**Actual:** 200 OK, item in cart  
**Expected:** 404 product not found  
**Evidence:** `newman-reports/api2.html`; screenshot `bugs/screenshots/BUG-B1-03.png` (real console capture of the repro `bugs/repro/BUG-B1-03.ps1`; attach it to the GitHub issue).

## BUG-B1-04 - Adding the same product twice creates two lines instead of increasing quantity
**Severity:** High  
**Spec ref:** FR-07: same product increases quantity, no new line  
**Detected by:** AI TC C-29; Own C-47  

**Steps to reproduce**
1. Start SUT (`node server.js`, http://localhost:3000).
2. POST /api/cart id=3 qty=1 twice, then GET /api/cart

**Actual:** 2 lines for id 3 (qty 1 each)  
**Expected:** 1 line with qty 2  
**Evidence:** `newman-reports/api2.html`; screenshot `bugs/screenshots/BUG-B1-04.png` (real console capture of the repro `bugs/repro/BUG-B1-04.ps1`; attach it to the GitHub issue).

## BUG-B1-05 - Stored XSS payload in name and arbitrary extra fields (discount) are persisted in cart
**Severity:** Medium  
**Spec ref:** SEC-04, mass assignment  
**Detected by:** AI TC C-36, C-40  

**Steps to reproduce**
1. Start SUT (`node server.js`, http://localhost:3000).
2. POST /api/cart {"id":1,"name":"<img src=x onerror=alert(1)>","price":1,"quantity":1,"discount":100}

**Actual:** GET /api/cart returns raw <img onerror> and discount field  
**Expected:** sanitise / ignore unknown fields  
**Evidence:** `newman-reports/api2.html`; screenshot `bugs/screenshots/BUG-B1-05.png` (real console capture of the repro `bugs/repro/BUG-B1-05.ps1`; attach it to the GitHub issue).

## BUG-B1-06 - JWT of a deleted user is still accepted (stateless token, no user check)
**Severity:** Medium  
**Spec ref:** SEC-02  
**Detected by:** Own C-51  

**Steps to reproduce**
1. Start SUT (`node server.js`, http://localhost:3000).
2. Register user, login, admin DELETE /api/admin/users/:id, POST /api/cart with old token

**Actual:** 200 OK  
**Expected:** 401/403  
**Evidence:** `newman-reports/api2.html`; screenshot `bugs/screenshots/BUG-B1-06.png` (real console capture of the repro `bugs/repro/BUG-B1-06.ps1`; attach it to the GitHub issue).

## BUG-B1-07 - No cart size/rate limit (150 burst adds accepted) and malformed JSON returns HTML error page
**Severity:** Low  
**Spec ref:** Hardening / error-schema  
**Detected by:** Own C-49; AI TC C-39  

**Steps to reproduce**
1. Start SUT (`node server.js`, http://localhost:3000).
2. Send 150 POST /api/cart in a loop; POST body '{"id":1,' 

**Actual:** all 200; HTML 400 error page  
**Expected:** limit (429) / JSON error  
**Evidence:** `newman-reports/api2.html`; screenshot `bugs/screenshots/BUG-B1-07.png` (real console capture of the repro `bugs/repro/BUG-B1-07.ps1`; attach it to the GitHub issue).

