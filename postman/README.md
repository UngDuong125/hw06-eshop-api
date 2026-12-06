# Postman / Newman
- `eshop-api.postman_collection.json`, `local.postman_environment.json` (baseUrl, studentId=23120034, tokens)
- Collection-level pre-request script must set `X-Student-Id` and `console.log` it (screenshot → evidence/x-student-id/).
- Data files in `data/` for Collection Runner.
- Run: `newman run postman/eshop-api.postman_collection.json -e postman/local.postman_environment.json -d postman/data/<file>.csv -r cli,htmlextra --reporter-htmlextra-export newman-reports/report.html`
