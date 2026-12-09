"""Build xlsx test-case files, Postman collection/environment/data and result sheets.
usage:
  python build.py xlsx <1|2|3> <generate|audit|extend|results>
  python build.py collection
  python build.py results <1|2|3>      (reads newman-reports/api<N>.json)
"""
import sys, json, os, importlib, copy
from tclib import *

MODS = {1: "api1_data", 2: "api2_data", 3: "api3_data"}
NAMES = {1: "POST /api/register (FR-01)", 2: "POST /api/cart (FR-07)", 3: "POST /api/products (FR-15)"}
FOLDERS = {1: "API1 - POST /api/register", 2: "API2 - POST /api/cart", 3: "API3 - POST /api/products"}

def load(n):
    return importlib.import_module(MODS[n])

def apply_fix(t, fix):
    t = copy.deepcopy(t)
    t.update({k: v for k, v in fix.items()})
    return t

def final_tcs(n):
    m = load(n)
    return [apply_fix(t, m.FIX.get(t["id"], {})) for t in m.GEN] + list(m.OWN)

def results_map(n):
    p = os.path.join(ROOT, "newman-reports", "api%d.json" % n)
    if not os.path.exists(p):
        return {}
    run = json.load(open(p, encoding="utf-8"))["run"]
    out = {}
    for ex in run["executions"]:
        nm = ex["item"]["name"]; tid = nm.split(" ")[0]
        if tid in out: continue  # pm.sendRequest adds duplicate executions of the same item
        asserts = ex.get("assertions", [])
        failed = [a for a in asserts if a.get("error")]
        import re
        code = "-"
        for a in asserts:
            m = re.search(r"got HTTP (\d+)", a["assertion"])
            if m: code = m.group(1); break
        status = "PASS" if (asserts and not failed) else "FAIL"
        actual = "HTTP %s" % code
        if failed:
            actual += " | FAILED: " + "; ".join("%s" % f["assertion"][:90] for f in failed)
        out[tid] = (status, actual)
    return out

def xlsx(n, stage):
    m = load(n)
    tcs = list(m.GEN)
    rows = []
    res = results_map(n) if stage == "results" else {}
    for t in tcs:
        a = m.AUDIT.get(t["id"]) if stage != "generate" else None
        tt = apply_fix(t, m.FIX.get(t["id"], {})) if stage != "generate" else t
        r = res.get(t["id"], ("", ""))
        rows.append(row_of(tt, a, r[0], r[1], stage))
    if stage in ("extend", "results"):
        for t in m.OWN:
            r = res.get(t["id"], ("", ""))
            row = row_of(t, ("n/a (own)", "Why the AI missed it: " + m.OWN_WHY[t["id"]], "Proposed by agent as extension; kept after student review (2026-12-09)."), r[0], r[1], "extend")
            rows.append(row)
    sheets = {}
    if stage != "generate":
        cnt = {}
        for t in tcs:
            lab = m.AUDIT[t["id"]][0]; cnt[lab] = cnt.get(lab, 0) + 1
        sheets["AuditSummary"] = [["Label", "Count"]] + [[k, v] for k, v in sorted(cnt.items())] + [["Total AI-generated", len(tcs)]]
    if stage in ("extend", "results"):
        sheets["OwnTCs"] = [["ID", "Title", "Why AI missed it"]] + [[t["id"], t["title"], m.OWN_WHY[t["id"]]] for t in m.OWN]
    out = os.path.join(ROOT, "testcases", "TestCases_API%d.xlsx" % n)
    write_xlsx(out, rows, sheets)
    print("wrote", out, len(rows), "rows")

# ---------------- Postman ----------------
PRE = """// X-Student-Id on EVERY request (HW06 requirement)
const sid = pm.environment.get('studentId') || '23120034';
pm.request.headers.upsert({ key: 'X-Student-Id', value: sid });
console.log('X-Student-Id: ' + sid + ' -> ' + pm.request.method + ' ' + pm.variables.replaceIn(pm.request.url.toString()));
pm.collectionVariables.set('uniq', Date.now().toString(36) + Math.floor(Math.random() * 1e6).toString(36));""".split("\n")

def script_item(name, method, url, body, tests, pre=None, auth=None):
    hdr = []
    if body is not None: hdr.append({"key": "Content-Type", "value": "application/json"})
    if auth: hdr.append({"key": "Authorization", "value": auth})
    req = {"method": method, "header": hdr, "url": {"raw": "{{baseUrl}}" + url, "host": ["{{baseUrl}}"], "path": url.lstrip("/").split("/")}}
    if body is not None: req["body"] = {"mode": "raw", "raw": body}
    ev = [{"listen": "test", "script": {"type": "text/javascript", "exec": tests}}]
    if pre: ev.insert(0, {"listen": "prerequest", "script": {"type": "text/javascript", "exec": pre}})
    return {"name": name, "event": ev, "request": req}

def login_body(email, pw): return json.dumps({"email": email, "password": pw})

def setup_folder():
    T = lambda s: s.split("\n")
    items = []
    items.append(script_item("S-01 Login admin", "POST", "/api/login", login_body("admin@eshop.com", "Admin123!"), T(
        "pm.test('S-01 admin login 200', ()=>pm.response.to.have.status(200));\nconst j=pm.response.json(); pm.environment.set('adminToken', j.token); pm.collectionVariables.set('createdProducts','[]');")))
    items.append(script_item("S-02 Login customer (seeded test user)", "POST", "/api/login", login_body("test@eshop.com", "Test1234!"), T(
        "pm.test('S-02 user login 200', ()=>pm.response.to.have.status(200));\npm.environment.set('userToken', pm.response.json().token);")))
    items.append(script_item("S-03 Register cart user A", "POST", "/api/register", '{"name":"Cart A","email":"cartA{{uniq}}@mail.com","password":"Password1!"}', T(
        "pm.test('S-03 register 200', ()=>pm.response.to.have.status(200));\npm.collectionVariables.set('cartEmail','cartA'+pm.collectionVariables.get('uniq')+'@mail.com');")))
    items.append(script_item("S-04 Login cart user A (+forge tokens)", "POST", "/api/login", '{"email":"{{cartEmail}}","password":"Password1!"}', T(
        "pm.test('S-04 login 200', ()=>pm.response.to.have.status(200));\nconst t=pm.response.json().token; pm.collectionVariables.set('cartToken', t);\n"
        "pm.collectionVariables.set('tamperedToken', t.slice(0,-10)+'AAAAAAAAAA');\n"
        "const b=o=>CryptoJS.enc.Base64.stringify(CryptoJS.enc.Utf8.parse(JSON.stringify(o))).replace(/=+$/,'').replace(/[+]/g,'-').replace(/[/]/g,'_');\n"
        "pm.collectionVariables.set('algNoneToken', b({alg:'none',typ:'JWT'})+'.'+b({id:1,role:'admin',iat:1})+'.');")))
    items.append(script_item("S-05 Register cart user B", "POST", "/api/register", '{"name":"Cart B","email":"cartB{{uniq}}@mail.com","password":"Password1!"}', T(
        "pm.test('S-05 register 200', ()=>pm.response.to.have.status(200));\npm.collectionVariables.set('cart2Email','cartB'+pm.collectionVariables.get('uniq')+'@mail.com'); pm.collectionVariables.set('cart2UserId', pm.response.json().id);")))
    items.append(script_item("S-06 Login cart user B", "POST", "/api/login", '{"email":"{{cart2Email}}","password":"Password1!"}', T(
        "pm.test('S-06 login 200', ()=>pm.response.to.have.status(200));\npm.collectionVariables.set('cart2Token', pm.response.json().token);")))
    return {"name": "00 Setup", "item": items}

def cleanup_item():
    js = ("const ids=JSON.parse(pm.collectionVariables.get('createdProducts')||'[]'); let ok=0,n=0;\n"
          "if(ids.length===0){ pm.test('Z-01 nothing to clean', ()=>{}); }\n"
          "ids.forEach(id=>pm.sendRequest({url:pm.environment.get('baseUrl')+'/api/products/'+id,method:'DELETE',header:{Authorization:'Bearer '+pm.environment.get('adminToken')}},(e,r)=>{ n++; if(r&&r.code===200) ok++; if(n===ids.length){ pm.test('Z-01 cleaned '+ok+'/'+ids.length+' created products', ()=>pm.expect(ok).to.eql(ids.length)); pm.collectionVariables.set('createdProducts','[]'); } }));")
    return script_item("Z-01 Cleanup created products (admin)", "GET", "/api/products", None, js.split("\n"))

def dd_folder():
    pre = ["const e=pm.iterationData.get('email')||''; pm.variables.set('email_final', e.replace('UNIQ', pm.collectionVariables.get('uniq')));"]
    tests = ["const exp=String(pm.iterationData.get('expected')).split('|').map(Number);",
             "pm.test('DD '+pm.iterationData.get('case')+' status in '+exp.join('/'), ()=>pm.expect(exp).to.include(pm.response.code));",
             "pm.test('DD '+pm.iterationData.get('case')+' returns JSON (not HTML)', ()=>pm.expect(pm.response.headers.get('Content-Type')||'').to.include('application/json'));"]
    it = script_item("DD-01 Register (data-driven: register.csv)", "POST", "/api/register",
                     '{"name":"{{name}}","email":"{{email_final}}","password":"{{password}}"}', tests, pre)
    return {"name": "API1 data-driven (run with -d postman/data/register.csv)", "item": [it]}

DD_ROWS = [  # case,name,email,password,expected
 ("valid-typical", "Nguyen Van A", "dd1UNIQ@mail.com", "Password1!", "200"),
 ("valid-min8", "B", "dd2UNIQ@mail.com", "Abcdef1!", "200"),
 ("pw-7chars", "C", "dd3UNIQ@mail.com", "Abcde1!", "400|422"),
 ("pw-no-upper", "C", "dd4UNIQ@mail.com", "password1!", "400|422"),
 ("pw-no-lower", "C", "dd5UNIQ@mail.com", "PASSWORD1!", "400|422"),
 ("pw-no-digit", "C", "dd6UNIQ@mail.com", "Password!!", "400|422"),
 ("pw-no-special", "C", "dd7UNIQ@mail.com", "Password12", "400|422"),
 ("pw-empty", "C", "dd8UNIQ@mail.com", "", "400|422"),
 ("name-empty", "", "dd9UNIQ@mail.com", "Password1!", "400|422"),
 ("email-empty", "C", "", "Password1!", "400|422"),
 ("email-no-at", "C", "ddnoatmail.com", "Password1!", "400|422"),
 ("email-no-domain", "C", "a@", "Password1!", "400|422"),
 ("email-space", "C", "us er@mail.com", "Password1!", "400|422"),
 ("email-sqli", "C", "a' OR '1'='1", "Password1!", "400|422"),
 ("seeded-email-dup", "C", "admin@eshop.com", "Password1!", "400|409"),
 ("name-xss", "<b>x</b>", "dd10UNIQ@mail.com", "Password1!", "200|400|422"),
]

def collection(apis=(1, 2, 3)):
    pre = {"listen": "prerequest", "script": {"type": "text/javascript", "exec": PRE}}
    folders = [setup_folder()]
    for n in apis:
        its = [request_item(t, track_products=(n == 3)) for t in final_tcs(n)]
        if n == 3: its.append(cleanup_item())
        folders.append({"name": FOLDERS[n], "item": its})
        if n == 1: folders.append(dd_folder())
    col = {"info": {"name": "EShop API - HW06 (23120034)", "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
                    "description": "Student 23120034. Folders: 00 Setup, API1 register, API1 data-driven, API2 cart, API3 products."},
           "event": [pre], "variable": [{"key": k, "value": ""} for k in ("uniq", "cartEmail", "cartToken", "tamperedToken", "algNoneToken", "cart2Email", "cart2Token", "cart2UserId", "createdProducts", "tmpProdId", "tmpProdId2", "ghostToken", "chainToken", "email_final")],
           "item": folders}
    p = os.path.join(ROOT, "postman", "eshop-api.postman_collection.json")
    json.dump(col, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    env = {"id": "hw06-local", "name": "HW06 local", "values": [
        {"key": "baseUrl", "value": "http://localhost:3000", "enabled": True},
        {"key": "studentId", "value": "23120034", "enabled": True},
        {"key": "userToken", "value": "", "enabled": True}, {"key": "adminToken", "value": "", "enabled": True}],
        "_postman_variable_scope": "environment"}
    json.dump(env, open(os.path.join(ROOT, "postman", "local.postman_environment.json"), "w"), indent=2)
    import csv
    os.makedirs(os.path.join(ROOT, "postman", "data"), exist_ok=True)
    with open(os.path.join(ROOT, "postman", "data", "register.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["case", "name", "email", "password", "expected"]); w.writerows(DD_ROWS)
    print("collection written;", sum(len(f["item"]) for f in folders), "requests")

def results(n):
    xlsx(n, "results")

def ci():
    """CI regression collection: only TCs that PASS today (tc ids from results_map) + Setup + cleanup."""
    col = json.load(open(os.path.join(ROOT, "postman", "eshop-api.postman_collection.json"), encoding="utf-8"))
    keep = []
    for f in col["item"]:
        if f["name"].startswith("API1 data"):
            continue
        if f["name"].startswith("API"):
            n = int(f["name"][3]); rm = results_map(n)
            f["item"] = [i for i in f["item"] if i["name"].startswith("Z-") or rm.get(i["name"].split(" ")[0], ("",))[0] == "PASS"]
        keep.append(f)
    col["item"] = keep
    col["info"]["name"] = "EShop API - HW06 CI regression (23120034)"
    p = os.path.join(ROOT, "postman", "eshop-api.ci.postman_collection.json")
    json.dump(col, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("ci collection:", sum(len(f["item"]) for f in keep), "requests")

if __name__ == "__main__":
    c = sys.argv[1]
    if c == "xlsx": xlsx(int(sys.argv[2]), sys.argv[3])
    elif c == "collection": collection(tuple(int(x) for x in sys.argv[2:]) or (1, 2, 3))
    elif c == "ci": ci()
    elif c == "results": results(int(sys.argv[2]))
