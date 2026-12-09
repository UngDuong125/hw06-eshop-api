# Evidence – HW06 (23120034)

All images are real captures of real runs on the student's machine (hostname `Binh`, SUT `http://localhost:3000`), taken 2026-12-08. None are drawn or edited. Most are console windows: the scripts in `tools/` open a real PowerShell console, run the command, and copy the window's pixels with the Win32 `PrintWindow` API. The CI pages were screenshotted from github.com with headless Chrome. The capture was automated by Claude Code at the student's request (AI audit #27).

| Requirement | File | What it shows |
|---|---|---|
| X-Student-Id header (pre-request script console output) | [x-student-id/x_student_id_console.png](x-student-id/x_student_id_console.png) | Newman runs `00 Setup`: the collection pre-request script's `console.log` prints `X-Student-Id: 23120034 -> POST http://localhost:3000/...` for every request, then `hostname` |
| Newman run + hostname, API 1 | [newman/api1_run_hostname.png](newman/api1_run_hostname.png) | 101 requests, 118 assertions, 37 failed (same as `api1_run.txt`); `hostname` = Binh |
| Newman run + hostname, API 1 data-driven | [newman/api1_datadriven_run_hostname.png](newman/api1_datadriven_run_hostname.png) | 16 iterations of `register.csv`, 32 assertions, 13 failed |
| Newman run + hostname, API 2 | [newman/api2_run_hostname.png](newman/api2_run_hostname.png) | 232 requests, 109 assertions, 32 failed |
| Newman run + hostname, API 3 | [newman/api3_run_hostname.png](newman/api3_run_hostname.png) | 134 requests, 126 assertions, 40 failed |
| Newman run + hostname, full | [newman/full_run_hostname.png](newman/full_run_hostname.png) | Setup + API1 + API2 + API3 folders: 454 requests, 341 assertions, 109 failed (same as `full_run.txt` / `newman-reports/full.html`) |
| CI run 1 (pass) | [../ci-cd/screenshots/run_pass.png](../ci-cd/screenshots/run_pass.png) | GitHub Actions run 47636871056: Success |
| CI run 2 (fail) | [../ci-cd/screenshots/run_fail.png](../ci-cd/screenshots/run_fail.png), [run_fail_log.png](../ci-cd/screenshots/run_fail_log.png) | run 47636936388: Failure; log shows the single R-01 assertion failing |
| GitHub Issues page | [../bugs/screenshots/github/issues_list.png](../bugs/screenshots/github/issues_list.png), `BUG-xx_issue.png` | issues #1-#25 filed 2026-12-09, each with its repro screenshot embedded |
| Bug reproductions (25) | [../bugs/screenshots/](../bugs/screenshots/) | one console capture per bug: request(s) sent with `X-Student-Id`, the SUT's actual status and body, and the expected result; scripts in `../bugs/repro/` |

The `*_run.txt` files are the original Newman CLI logs from 2026-12-06.

## Still to be done by the student
- **Postman app console** (optional extra): the assignment says "console screenshot from your pre-request script". The Newman capture above shows that console output. A screenshot of the Postman desktop console (View → Show Postman Console) after sending one request would be stronger evidence. Save it as `x-student-id/postman_console.png`.
- Postman workspace / monitor / mock server screenshots (REPORT §5).

## Re-capturing
SUT running (`node server.js` re-seeds the DB), then from the repo root, for example:
`powershell -File evidence/tools/capture.ps1 -Inner <abs path>/bugs/repro/BUG-A1-01.ps1 -Out <abs path>/bugs/screenshots/BUG-A1-01.png -Rows 50 -Cols 150`
CI pages: `python evidence/tools/ci_shot.py ci-cd/screenshots` (needs Playwright and Chrome).
