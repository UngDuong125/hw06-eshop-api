"""Step 3 - generate test cases for ONE endpoint from (spec endpoint model + rules) and emit
Postman collection, Excel sheet, JSON and a Markdown summary.

Usage:
  python generate.py --spec <api_specification.md> --rules <rules.json> --endpoint "POST /api/register" --out <dir>

Generators (each TC records its technique):
  EP/BVA     per field, chosen by field type (string, email, password, integer, number, url) and its constraints
  Body       whole-body partitions: {} / malformed JSON / text/plain / array / unknown field / oversized
  Security   auth matrix (no token, forged, empty, no scheme, wrong role), SQLi + XSS per string field, mass assignment
  State      uniqueness (same request twice, case variant), read-back after create (GET shows what was sent)
  Schema     strict success schema (exact keys), JSON error body without stack/SQL leak (checked in every TC)
  Custom     business-logic cases added by the AI review step (rules.custom_cases)
"""
import argparse, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parse_spec import parse  # noqa: E402

INVALID, DUP, UNAUTH, FORB, BADTOK = [400, 422], [400, 409, 422], [401], [403], [401, 403]
NOTFOUND, MALFORMED, MEDIA, LARGE = [400, 404, 422], [400], [400, 415], [400, 413]
SQLI, XSS = "' OR '1'='1' --", "<script>alert(1)</script>"


class Gen:
    def __init__(self, ep, rule, prefix):
        self.ep, self.rule, self.prefix, self.tcs = ep, rule, prefix, []
        self.ok = rule.get("success", {}).get("status", [ep.get("success_status", 200)])
        self.base = rule.get("valid_body") or self._base_from_example()
        self.fields = self._merge_fields()

    # ---------- model ----------
    def _base_from_example(self):
        b = dict(self.ep.get("body_example") or {})
        for k, v in b.items():  # keep unique-looking values unique per request
            if isinstance(v, str) and "@" in v: b[k] = "tg{{uniq}}@example.com"
        return b

    def _merge_fields(self):
        f = {k: {"type": v["type"] if v["type"] != "string" or "@" not in str(v.get("example", "")) else "email",
                 "required": True, "ref": self.rule.get("ref", "spec"), "inferred": True}
             for k, v in (self.ep.get("fields") or {}).items()}
        for k, v in (self.rule.get("fields") or {}).items():
            f[k] = dict(v)
        return f

    def add(self, title, technique, body=None, expect=None, auth="valid", ref=None, raw=None, ctype="application/json",
            expected="", pre_js=None, check_js=None, readback=False, src="Generator", big=False):
        self.tcs.append(dict(id="%s-%02d" % (self.prefix, len(self.tcs) + 1), title=title, technique=technique,
                             ref=ref or self.rule.get("ref", ""), auth=auth, body=body, raw=raw, ctype=ctype,
                             expect=expect or self.ok, expected=expected, pre_js=pre_js, check_js=check_js,
                             readback=readback, src=src, big=big, base_for_big=dict(self.base) if big else None))

    def with_(self, field, value):
        b = dict(self.base); b[field] = value; return b

    def without(self, field):
        b = dict(self.base); b.pop(field, None); return b

    # ---------- generators ----------
    def happy(self):
        self.add("Valid request with typical data", "EP", self.base, self.ok, expected="success, schema %s" % self.rule.get("success", {}).get("keys", "?"),
                 readback=True)

    def presence(self, k, f):
        req = f.get("required", False)
        exp, word = (INVALID, "rejected") if req else (self.ok, "accepted")
        self.add(f"{k}: missing", "EP", self.without(k), exp, ref=f.get("ref"), expected=f"{word} ({'required' if req else 'optional'})")
        self.add(f"{k}: null", "EP", self.with_(k, None), exp if req else self.ok + INVALID, ref=f.get("ref"), expected=word)

    def wrong_type(self, k, f, value, label):
        self.add(f"{k}: wrong type ({label})", "EP", self.with_(k, value), INVALID, ref=f.get("ref"), expected="type error 400")

    def g_string(self, k, f):
        self.presence(k, f)
        if f.get("required"):
            self.add(f"{k}: empty string", "EP", self.with_(k, ""), INVALID, ref=f.get("ref"), expected="rejected")
            self.add(f"{k}: whitespace only", "EP", self.with_(k, "   "), INVALID, ref=f.get("ref"), expected="rejected")
        if "maxLength" in f:
            L = f["maxLength"]
            self.add(f"{k}: BVA length = max ({L})", "BVA", self.with_(k, "A" * L), self.ok, ref=f.get("ref"), expected="accepted", readback=True)
            self.add(f"{k}: BVA length = max+1 ({L + 1})", "BVA", self.with_(k, "A" * (L + 1)), INVALID, ref=f.get("ref"), expected="rejected")
        if "minLength" in f and f.get("type") == "string":
            m = f["minLength"]
            self.add(f"{k}: BVA length = min-1 ({m - 1})", "BVA", self.with_(k, "A" * (m - 1)), INVALID, ref=f.get("ref"))
        self.wrong_type(k, f, 12345, "number")
        self.wrong_type(k, f, ["a"], "array")
        self.injection(k, f)

    def g_email(self, k, f):
        self.presence(k, f)
        self.add(f"{k}: empty string", "EP", self.with_(k, ""), INVALID, ref=f.get("ref"))
        for bad, label in [("tg{{uniq}}example.com", "no @"), ("tg{{uniq}}@", "no domain"), ("@example{{uniq}}.com", "no local part"),
                           ("tg {{uniq}}@example.com", "space"), ("tg{{uniq}}@@example.com", "double @"),
                           ("a" * 65 + "{{uniq}}@example.com", "local part > 64 chars")]:
            self.add(f"{k}: invalid format ({label})", "EP", self.with_(k, bad), INVALID, ref=f.get("ref"), expected="rejected (format)")
        self.add(f"{k}: valid with plus tag", "EP", self.with_(k, "tg+{{uniq}}@example.com"), self.ok, ref=f.get("ref"), expected="accepted")
        self.wrong_type(k, f, ["tg{{uniq}}@example.com"], "array")
        self.injection(k, f, sqli="tg{{uniq}}@example.com' OR '1'='1")

    def g_password(self, k, f):
        self.presence(k, f)
        self.add(f"{k}: empty string", "EP", self.with_(k, ""), INVALID, ref=f.get("ref"))
        m, sp = f.get("minLength", 8), (f.get("special") or "!")[0]
        good = ("Aa1" + sp + "a" * m)[:m]
        self.add(f"{k}: BVA length = min ({m}), all classes", "BVA", self.with_(k, good), self.ok, ref=f.get("ref"), expected="accepted")
        self.add(f"{k}: BVA length = min-1 ({m - 1}), all classes", "BVA", self.with_(k, good[:m - 1]), INVALID, ref=f.get("ref"), expected="rejected (too short)")
        variants = {"upper": good.lower(), "lower": good.upper(), "digit": re.sub(r"\d", "b", good), "special": good.replace(sp, "c")}
        for cls in f.get("classes", []):
            if cls in variants:
                self.add(f"{k}: missing {cls} character", "EP", self.with_(k, variants[cls]), INVALID, ref=f.get("ref"), expected=f"rejected (no {cls})")
        self.wrong_type(k, f, 12345678, "number")

    def g_integer(self, k, f):
        self.presence(k, f)
        lo = f.get("min")
        if lo is not None:
            self.add(f"{k}: BVA = min ({lo})", "BVA", self.with_(k, lo), self.ok, ref=f.get("ref"), expected="accepted", readback=True)
            self.add(f"{k}: BVA = min-1 ({lo - 1})", "BVA", self.with_(k, lo - 1), INVALID, ref=f.get("ref"), expected="rejected")
            self.add(f"{k}: negative (-1)", "EP", self.with_(k, -1), INVALID, ref=f.get("ref"))
        self.add(f"{k}: decimal (1.5)", "EP", self.with_(k, 1.5), INVALID, ref=f.get("ref"), expected="rejected (integer expected)")
        self.add(f"{k}: huge (2^53)", "BVA", self.with_(k, 2 ** 53), INVALID + [404], ref=f.get("ref"), expected="rejected, no overflow")
        self.wrong_type(k, f, "abc", "string")
        if "fk_missing" in f:
            self.add(f"{k}: references a non-existent record ({f['fk_missing']})", "EP", self.with_(k, f["fk_missing"]), NOTFOUND,
                     ref=f.get("ref"), expected="404/400")

    def g_number(self, k, f):
        self.presence(k, f)
        if "exclusiveMin" in f:
            m = f["exclusiveMin"]
            self.add(f"{k}: BVA = {m} (boundary, excluded)", "BVA", self.with_(k, m), INVALID, ref=f.get("ref"), expected="rejected (> %s)" % m)
            self.add(f"{k}: BVA just above ({m + 0.01})", "BVA", self.with_(k, m + 0.01), self.ok, ref=f.get("ref"), expected="accepted", readback=True)
            self.add(f"{k}: negative (-1)", "EP", self.with_(k, -1), INVALID, ref=f.get("ref"))
        self.add(f"{k}: huge (1e15)", "BVA", self.with_(k, 10 ** 15), self.ok + INVALID, ref=f.get("ref"), expected="accepted or rejected, never 5xx")
        self.wrong_type(k, f, "abc", "string")

    def g_url(self, k, f):
        if f.get("required"): self.presence(k, f)
        self.add(f"{k}: not a URL", "EP", self.with_(k, "not a url"), INVALID, ref=f.get("ref"), expected="rejected")
        self.add(f"{k}: javascript: scheme", "Security", self.with_(k, "javascript:alert(1)"), INVALID, ref="SEC-04", expected="rejected")

    def injection(self, k, f, sqli=None):
        self.add(f"{k}: SQL injection payload", "Security", self.with_(k, sqli or SQLI), self.ok + INVALID, ref="SEC-05",
                 expected="stored as text or rejected; never 5xx/SQL error")
        self.add(f"{k}: stored XSS payload", "Security", self.with_(k, XSS if f.get("type") != "email" else "x{{uniq}}<script>@example.com"),
                 self.ok + INVALID, ref="SEC-04", expected="rejected or escaped on read-back", readback=True)

    def body_level(self):
        self.add("Empty JSON object {}", "EP", {}, INVALID, expected="400 listing required fields")
        self.add("Malformed JSON", "Security", raw='{"a":', expect=MALFORMED, expected="400 JSON error, no stack trace")
        self.add("Body sent as text/plain", "Security", raw="a=b", ctype="text/plain", expect=MEDIA, expected="400/415 JSON error")
        self.add("JSON array instead of object", "EP", [self.base], INVALID, expected="rejected")
        b = dict(self.base); b["unexpectedField"] = "x"
        self.add("Unknown extra field", "EP", b, self.ok + INVALID, expected="ignored or rejected")
        if self.rule.get("forbidden_fields"):
            b = dict(self.base); b.update(self.rule["forbidden_fields"])
            self.add("Mass assignment of server-owned fields %s" % list(self.rule["forbidden_fields"]), "Security", b, self.ok + INVALID,
                     ref="SEC-06", expected="server-owned fields ignored", readback=True)
        self.add("Oversized payload (1 MB string)", "Security", raw="{{bigBody}}", expect=LARGE, expected="413/400", big=True)

    def auth_matrix(self):
        a = self.ep.get("auth", "none")
        if a == "none": return
        self.add("No Authorization header", "Security", self.base, UNAUTH, auth="none", ref="SEC-02", expected="401")
        self.add("Forged token (abc.def.ghi)", "Security", self.base, BADTOK, auth="bad", ref="SEC-02", expected="401/403")
        self.add("Empty bearer token", "Security", self.base, UNAUTH, auth="empty", ref="SEC-02", expected="401")
        self.add("Token without 'Bearer' scheme", "Security", self.base, BADTOK, auth="noscheme", ref="SEC-02", expected="401/403")
        if a == "admin":
            self.add("Customer (non-admin) token", "Security", self.base, FORB, auth="user", ref="SEC-03", expected="403")

    def state(self):
        uniq = [k for k, f in self.fields.items() if f.get("unique")]
        for k in uniq:
            pre = ("pm.sendRequest({url: pm.variables.replaceIn('{{baseUrl}}%s'), method:'%s', header:{'Content-Type':'application/json'%s}, "
                   "body:{mode:'raw', raw: pm.variables.replaceIn(%s)}}, ()=>{});") % (
                self.ep["path"], self.ep["method"], self._auth_js(), json.dumps(json.dumps(self.base)))
            self.add(f"Duplicate {k}: same request sent twice", "State", self.base, DUP, ref=self.fields[k].get("ref"), pre_js=pre, expected="409/400 on 2nd")
            if self.fields[k].get("type") == "email":
                upper = dict(self.base); upper[k] = str(self.base[k]).upper().replace("{{UNIQ}}", "{{uniq}}")
                self.add(f"Duplicate {k}: case variant of an existing value", "State", upper, DUP, ref=self.fields[k].get("ref"), pre_js=pre,
                         expected="emails are case-insensitive")

    def custom(self):
        for c in self.rule.get("custom_cases", []):
            self.add(c["title"], c.get("technique", "Custom"), c.get("body"), c.get("expect", self.ok), auth=c.get("auth", "valid"),
                     ref=c.get("ref"), raw=c.get("raw"), expected=c.get("expected", ""), pre_js=c.get("pre_js"),
                     check_js=c.get("check_js"), src="AI review (custom)")

    def _auth_js(self):
        a = self.ep.get("auth", "none")
        return "" if a == "none" else ", Authorization: pm.variables.replaceIn('Bearer {{%sToken}}')" % a

    def run(self):
        self.happy()
        for k, f in self.fields.items():
            getattr(self, "g_" + f.get("type", "string"), self.g_string)(k, f)
        self.body_level(); self.auth_matrix(); self.state(); self.custom()
        seen, out = set(), []
        for t in self.tcs:  # de-duplicate identical requests
            key = (json.dumps(t["body"], sort_keys=True), t["raw"], t["auth"], t["ctype"], t["pre_js"], t["check_js"])
            if key not in seen: seen.add(key); out.append(t)
        for i, t in enumerate(out, 1): t["id"] = "%s-%02d" % (self.prefix, i)
        return out


# ---------- emitters ----------
def auth_header(ep_auth, a):
    tok = {"user": "{{userToken}}", "admin": "{{adminToken}}"}
    if a == "valid": return None if ep_auth == "none" else "Bearer " + tok[ep_auth]
    return {"none": None, "bad": "Bearer abc.def.ghi", "empty": "Bearer ", "noscheme": tok.get(ep_auth, "{{userToken}}"),
            "user": "Bearer {{userToken}}", "admin": "Bearer {{adminToken}}"}[a]


def test_js(t, rule, ep):
    keys = rule.get("success", {}).get("keys")
    L = ["let j=null; try{ j=pm.response.json(); }catch(e){}",
         "pm.test(%s+pm.response.code, ()=>{ pm.expect(%s).to.include(pm.response.code); });" % (
             json.dumps("%s status in %s -> got HTTP " % (t["id"], "/".join(map(str, t["expect"])))), json.dumps(t["expect"])),
         "pm.test('%s no 5xx and no stack/SQL leak', ()=>{ pm.expect(pm.response.code).to.be.below(500); pm.expect(pm.response.text()).to.not.match(/SQLITE|TypeError|node_modules|at .*[.]js/i); });" % t["id"],
         "if(pm.response.code>=400){ pm.test('%s schema: JSON error body', ()=>{ pm.expect(pm.response.headers.get('Content-Type')||'').to.include('application/json'); pm.expect(j && (typeof j.error==='string'||typeof j.message==='string')).to.be.true; }); }" % t["id"]]
    if keys and set(t["expect"]) & set(rule.get("success", {}).get("status", [200])):
        L.append("if(pm.response.code<300){ pm.test('%s schema: success keys = %s', ()=>{ pm.expect(Object.keys(j).sort()).to.eql(%s); }); }" % (
            t["id"], ",".join(sorted(keys)), json.dumps(sorted(keys))))
    rb = rule.get("readback")
    if rb and t["readback"] and isinstance(t["body"], dict):
        sent = {k: v for k, v in t["body"].items() if isinstance(v, (str, int, float)) and k not in (rule.get("forbidden_fields") or {})}
        hdr = "" if ep["auth"] == "none" else "header:{Authorization: pm.variables.replaceIn('Bearer {{%sToken}}')}, " % ep["auth"]
        find = "const o=r.json();" if rb.get("mode") == "object" else "const o=(r.json()||[]).slice().reverse().find(x=>x && x.%s==sent.%s)||{};" % (rb["match"], rb["match"])
        L.append(("if(pm.response.code<300){ const sent=JSON.parse(pm.variables.replaceIn(%s)); "
                  "pm.sendRequest({url: pm.variables.replaceIn('{{baseUrl}}%s').replace('{id}', j&&j.id), %s}, (e,r)=>{ %s "
                  "pm.test('%s read-back matches what was sent (same values and types)', ()=>{ Object.keys(sent).forEach(k=>pm.expect(o[k], k).to.eql(sent[k])); }); "
                  "pm.test('%s read-back has no raw <script>', ()=>{ pm.expect(JSON.stringify(o)).to.not.include('<script>'); }); }); }") % (
            json.dumps(json.dumps(sent)), rb["url"], hdr, find, t["id"], t["id"]))
    if rule.get("cleanup"):
        L.append("if(j && Number.isInteger(j.id)){ const a=JSON.parse(pm.collectionVariables.get('createdIds')||'[]'); a.push(j.id); pm.collectionVariables.set('createdIds', JSON.stringify(a)); }")
    if t["check_js"]:
        L.append(t["check_js"].replace("{ID}", t["id"]))
    return L


def item_of(t, rule, ep):
    hdr = []
    if t["body"] is not None or t["raw"] is not None: hdr.append({"key": "Content-Type", "value": t["ctype"]})
    a = auth_header(ep["auth"], t["auth"])
    if a is not None: hdr.append({"key": "Authorization", "value": a})
    path = re.sub(r":(\w+)", lambda m: str((rule.get("path_params") or {}).get(m.group(1), 1)), ep["path"])
    req = {"method": ep["method"], "header": hdr, "url": {"raw": "{{baseUrl}}" + path, "host": ["{{baseUrl}}"], "path": path.strip("/").split("/")}}
    if t["body"] is not None or t["raw"] is not None:
        req["body"] = {"mode": "raw", "raw": t["raw"] if t["raw"] is not None else json.dumps(t["body"], ensure_ascii=False)}
    ev = [{"listen": "test", "script": {"type": "text/javascript", "exec": test_js(t, rule, ep)}}]
    pre = []
    if t["big"]: pre.append("pm.variables.set('bigBody', JSON.stringify(Object.assign(%s, {%s: 'A'.repeat(1024*1024)})));" % (
        json.dumps(t.get("base_for_big") or {}), json.dumps(next(iter(rule.get("fields") or {"name": 0})))))
    if t["pre_js"]: pre.append(t["pre_js"])
    if pre: ev.insert(0, {"listen": "prerequest", "script": {"type": "text/javascript", "exec": pre}})
    return {"name": "%s %s" % (t["id"], t["title"]), "event": ev, "request": req}


def setup_items(rules):
    out = []
    for role in ("admin", "user"):
        acc = rules["accounts"][role]
        out.append({"name": "Login %s" % role, "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
            "pm.test('login %s 200', ()=>pm.response.to.have.status(200));" % role,
            "pm.collectionVariables.set('%sToken', pm.response.json().token);" % role]}}],
            "request": {"method": "POST", "header": [{"key": "Content-Type", "value": "application/json"}],
                        "body": {"mode": "raw", "raw": json.dumps(acc)},
                        "url": {"raw": "{{baseUrl}}/api/login", "host": ["{{baseUrl}}"], "path": ["api", "login"]}}})
    return out


def cleanup_item(rule):
    c = rule["cleanup"]
    js = ["const ids=JSON.parse(pm.collectionVariables.get('createdIds')||'[]');",
          "ids.forEach(id=>pm.sendRequest({url: pm.variables.replaceIn('{{baseUrl}}%s').replace('{id}', id), method:'%s', header:{Authorization: pm.variables.replaceIn('Bearer {{%sToken}}')}}, ()=>{}));" % (c["url"], c["method"], c["auth"]),
          "console.log('cleanup: '+ids.length+' records'); pm.collectionVariables.set('createdIds','[]');"]
    return {"name": "ZZ cleanup created records", "event": [{"listen": "prerequest", "script": {"type": "text/javascript", "exec": js}}],
            "request": {"method": "GET", "header": [], "url": {"raw": "{{baseUrl}}/api/products", "host": ["{{baseUrl}}"], "path": ["api", "products"]}}}


def collection(ep, rule, rules, tcs):
    items = [item_of(t, rule, ep) for t in tcs]
    if rule.get("cleanup"): items.append(cleanup_item(rule))
    return {"info": {"name": "TestGen - %s (%s)" % (ep["id"], rules.get("studentId", "")),
                     "description": "Generated by skill eshop-api-testgen from the API spec + rules. Review before use.",
                     "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"},
            "event": [{"listen": "prerequest", "script": {"type": "text/javascript", "exec": [
                "const sid = pm.collectionVariables.get('studentId');",
                "pm.request.headers.upsert({ key: 'X-Student-Id', value: sid });",
                "console.log('X-Student-Id: ' + sid + ' -> ' + pm.request.method + ' ' + pm.variables.replaceIn(pm.request.url.toString()));",
                "pm.collectionVariables.set('uniq', Date.now().toString(36) + Math.floor(Math.random()*1e6).toString(36));"]}}],
            "variable": [{"key": "baseUrl", "value": rules.get("baseUrl", "http://localhost:3000")},
                         {"key": "studentId", "value": rules.get("studentId", "")}, {"key": "uniq", "value": ""},
                         {"key": "userToken", "value": ""}, {"key": "adminToken", "value": ""}, {"key": "createdIds", "value": "[]"}],
            "item": [{"name": "00 Setup", "item": setup_items(rules)}, {"name": ep["id"], "item": items}]}


def write_xlsx(path, ep, tcs):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    wb = Workbook(); ws = wb.active; ws.title = "TestCases"
    cols = ["ID", "Title", "Technique", "Ref", "Method + URL", "Auth", "Body", "Expected status", "Expected result",
            "Source", "Review (VALID/INVALID/INCOMPLETE)", "Newman result"]
    ws.append(cols)
    for c in ws[1]: c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="305496")
    for t in tcs:
        body = t["raw"] if t["raw"] is not None else ("(none)" if t["body"] is None else json.dumps(t["body"], ensure_ascii=False))
        if len(body) > 300: body = body[:300] + "... (%d chars)" % len(body)
        if t["big"]: body = "1 MB JSON (built in pre-request)"
        ws.append([t["id"], t["title"], t["technique"], t["ref"], ep["id"], t["auth"], body, "/".join(map(str, t["expect"])),
                   t["expected"], t["src"], "", ""])
    for i, w in enumerate([8, 50, 10, 9, 22, 8, 50, 12, 40, 16, 16, 12], 1):
        ws.column_dimensions[chr(64 + i)].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row: c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "C2"; wb.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True); ap.add_argument("--rules", required=True)
    ap.add_argument("--endpoint", required=True, help='e.g. "POST /api/register"'); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    eps = {e["id"]: e for e in parse(open(a.spec, encoding="utf-8").read())}
    if a.endpoint not in eps: sys.exit("endpoint not in spec. Known: " + ", ".join(eps))
    rules = json.load(open(a.rules, encoding="utf-8")); ep = eps[a.endpoint]
    rule = rules.get("endpoints", {}).get(a.endpoint)
    if rule is None:
        print("WARNING: no rules for %s - constraints are INFERRED from the example body only; run the AI rule step first." % a.endpoint)
        rule = {"prefix": "G"}
    tcs = Gen(ep, rule, rule.get("prefix", "G")).run()
    os.makedirs(a.out, exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "_", a.endpoint.lower()).strip("_")
    json.dump(tcs, open(os.path.join(a.out, slug + ".testcases.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(collection(ep, rule, rules, tcs), open(os.path.join(a.out, slug + ".postman_collection.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    write_xlsx(os.path.join(a.out, slug + ".testcases.xlsx"), ep, tcs)
    by = {}
    for t in tcs: by[t["technique"]] = by.get(t["technique"], 0) + 1
    md = ["# Generated test cases - %s" % a.endpoint, "", "Auth: `%s` · fields: %s · total **%d** TCs" % (ep["auth"], ", ".join(rule.get("fields") or ep["fields"]), len(tcs)), "",
          "| Technique | # |", "|---|---|"] + ["| %s | %d |" % kv for kv in sorted(by.items())] + ["", "| ID | Title | Technique | Ref | Expected status |", "|---|---|---|---|---|"]
    md += ["| %s | %s | %s | %s | %s |" % (t["id"], t["title"].replace("|", "/"), t["technique"], t["ref"], "/".join(map(str, t["expect"]))) for t in tcs]
    open(os.path.join(a.out, slug + ".summary.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("%s: %d test cases  %s" % (a.endpoint, len(tcs), "  ".join("%s=%d" % kv for kv in sorted(by.items()))))
    print("-> %s/%s.{postman_collection.json,testcases.xlsx,testcases.json,summary.md}" % (a.out, slug))


if __name__ == "__main__":
    main()
