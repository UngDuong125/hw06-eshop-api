# API 1 bug details / GitHub issue drafts (student must file these and attach the screenshot listed per bug)

## BUG-A1-01 - Register accepts missing/empty name, email, password (no required-field validation)
**Severity:** High  
**Spec ref:** FR-01: name, email, password are mandatory  
**Detected by:** AI TC R-05..R-09, R-14, R-15, R-43  

**Steps to reproduce**
1. Start SUT (`node server.js`, http://localhost:3000).
2. POST /api/register body {} / {"name":"","email":"","password":""}

**Actual:** 200 {message:'User registered successfully'} - empty accounts created  
**Expected:** 400 validation error  
**Evidence:** `newman-reports/api1.html`; screenshot `bugs/screenshots/BUG-A1-01.png` (real console capture of the repro `bugs/repro/BUG-A1-01.ps1`; attach it to the GitHub issue).

## BUG-A1-02 - No email format validation (accepts 'userdomain.com', 'a@', spaces, SQL tautology, array)
**Severity:** High  
**Spec ref:** FR-01: email must match user@domain.com  
**Detected by:** AI TC R-10..R-13, R-30, R-42; Own R-48  

**Steps to reproduce**
1. Start SUT (`node server.js`, http://localhost:3000).
2. POST /api/register {"name":"A","email":"userdomain.com","password":"Password1!"}

**Actual:** 200 OK, account created  
**Expected:** 400 invalid email  
**Evidence:** `newman-reports/api1.html`; screenshot `bugs/screenshots/BUG-A1-02.png` (real console capture of the repro `bugs/repro/BUG-A1-02.ps1`; attach it to the GitHub issue).

## BUG-A1-03 - Password policy not enforced (7 chars, no upper/lower/digit/special accepted)
**Severity:** High  
**Spec ref:** FR-01: >=8 chars, 1 upper, 1 lower, 1 digit, 1 special (@$!%*?&)  
**Detected by:** AI TC R-16, R-18..R-22, R-41  

**Steps to reproduce**
1. Start SUT (`node server.js`, http://localhost:3000).
2. POST /api/register {"name":"A","email":"w@x.com","password":"a"}

**Actual:** 200 OK  
**Expected:** 400 weak password  
**Evidence:** `newman-reports/api1.html`; screenshot `bugs/screenshots/BUG-A1-03.png` (real console capture of the repro `bugs/repro/BUG-A1-03.ps1`; attach it to the GitHub issue).

## BUG-A1-04 - Duplicate emails allowed (exact, case-variant, trailing-space, seeded admin email)
**Severity:** Critical  
**Spec ref:** FR-01: email must be unique  
**Detected by:** AI TC R-23, R-24, R-25; Own R-47  

**Steps to reproduce**
1. Start SUT (`node server.js`, http://localhost:3000).
2. Register admin@eshop.com twice via POST /api/register

**Actual:** 200 OK each time (new ids)  
**Expected:** 400/409 email exists  
**Evidence:** `newman-reports/api1.html`; screenshot `bugs/screenshots/BUG-A1-04.png` (real console capture of the repro `bugs/repro/BUG-A1-04.ps1`; attach it to the GitHub issue).

## BUG-A1-05 - Plaintext passwords stored and returned (login and GET /api/users/me expose `password`)
**Severity:** Critical  
**Spec ref:** SEC-01: password must not be stored as plaintext  
**Detected by:** AI TC R-35; Own R-50  

**Steps to reproduce**
1. Start SUT (`node server.js`, http://localhost:3000).
2. 1) POST /api/register 2) POST /api/login 3) GET /api/users/me

**Actual:** user.password == 'Password1!' in both responses  
**Expected:** hash stored; never returned  
**Evidence:** `newman-reports/api1.html`; screenshot `bugs/screenshots/BUG-A1-05.png` (real console capture of the repro `bugs/repro/BUG-A1-05.ps1`; attach it to the GitHub issue).

## BUG-A1-06 - Stored XSS: name with <script> stored unmodified
**Severity:** Medium  
**Spec ref:** SEC-04  
**Detected by:** AI TC R-32  

**Steps to reproduce**
1. Start SUT (`node server.js`, http://localhost:3000).
2. POST /api/register name='<script>alert(1)</script>', then login

**Actual:** login response user.name contains raw <script>  
**Expected:** reject or sanitise  
**Evidence:** `newman-reports/api1.html`; screenshot `bugs/screenshots/BUG-A1-06.png` (real console capture of the repro `bugs/repro/BUG-A1-06.ps1`; attach it to the GitHub issue).

## BUG-A1-07 - Missing/wrong-type body causes 500 with stack trace in HTML (info disclosure)
**Severity:** Medium  
**Spec ref:** SEC-05/robustness; error responses should be JSON, no stack  
**Detected by:** AI TC R-38..R-40, R-46, R-52  

**Steps to reproduce**
1. Start SUT (`node server.js`, http://localhost:3000).
2. POST /api/register with no body (curl -X POST) or Content-Type text/plain

**Actual:** HTTP 500 HTML page with 'TypeError: Cannot destructure ... at D:\...\server.js:21'  
**Expected:** 400 JSON error  
**Evidence:** `newman-reports/api1.html`; screenshot `bugs/screenshots/BUG-A1-07.png` (real console capture of the repro `bugs/repro/BUG-A1-07.ps1`; attach it to the GitHub issue).

## BUG-A1-08 - No rate limiting on registration (30 rapid requests all accepted)
**Severity:** Low  
**Spec ref:** Hardening (brute force / flooding)  
**Detected by:** AI TC R-37  

**Steps to reproduce**
1. Start SUT (`node server.js`, http://localhost:3000).
2. Send 30 POST /api/register in a loop

**Actual:** 30 x 200  
**Expected:** 429 after threshold  
**Evidence:** `newman-reports/api1.html`; screenshot `bugs/screenshots/BUG-A1-08.png` (real console capture of the repro `bugs/repro/BUG-A1-08.ps1`; attach it to the GitHub issue).

