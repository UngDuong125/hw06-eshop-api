"""Shared helpers: TC model, xlsx writer, Postman collection builder (HW06, student 23120034)."""
import json, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
AUTH = {
    "none": None, "user": "Bearer {{userToken}}", "admin": "Bearer {{adminToken}}",
    "cart": "Bearer {{cartToken}}", "cart2": "Bearer {{cart2Token}}",
    "bad": "Bearer abc.def.ghi", "empty": "Bearer ", "tamper": "Bearer {{tamperedToken}}",
    "algnone": "Bearer {{algNoneToken}}", "noscheme": "{{userToken}}",
}

def tc(id, title, ref, cat, method, url, body=None, auth="none", exp=(200,), sch=None,
       result="", extra="", ctype="application/json", src="AI", pre=""):
    """exp: accepted status codes; sch: schema key; extra: JS appended to the test script."""
    return dict(id=id, title=title, ref=ref, cat=cat, method=method, url=url, body=body, auth=auth,
                exp=list(exp), sch=sch, result=result, extra=extra, ctype=ctype, src=src, pre=pre)

def jb(obj):  # JSON body helper (keeps {{vars}} intact)
    return json.dumps(obj, ensure_ascii=False)

# ---------- schema / test-script snippets ----------
SCH = {
 "reg_ok": """pm.test('schema: {message:string,id:integer} only', ()=>{ pm.expect(j).to.be.an('object'); pm.expect(Object.keys(j).sort()).to.eql(['id','message']); pm.expect(j.message).to.be.a('string'); pm.expect(Number.isInteger(j.id)).to.be.true; });""",
 "err": """pm.test('schema: JSON error body {error|message:string}, no stack/SQL leak', ()=>{ pm.expect(pm.response.headers.get('Content-Type')||'').to.include('application/json'); pm.expect(j && (typeof j.error==='string'||typeof j.message==='string')).to.be.true; pm.expect(pm.response.text()).to.not.match(/SQLITE|TypeError|node_modules|at .*[.]js/i); });""",
 "cart_ok": """pm.test('schema: {message:string}', ()=>{ pm.expect(j).to.be.an('object'); pm.expect(j.message).to.be.a('string'); });""",
 "prod_ok": """pm.test('schema: {message:string,id:integer} only', ()=>{ pm.expect(j).to.be.an('object'); pm.expect(Object.keys(j).sort()).to.eql(['id','message']); pm.expect(j.message).to.be.a('string'); pm.expect(Number.isInteger(j.id)).to.be.true; });""",
}

def test_script(t, track_products=False):
    L = ["let j=null; try{ j=pm.response.json(); }catch(e){}"]
    L.append("pm.test(%s+pm.response.code, ()=>{ pm.expect(%s).to.include(pm.response.code); });" % (
        json.dumps("%s status in %s -> got HTTP " % (t["id"], "/".join(map(str, t["exp"])))), json.dumps(t["exp"])))
    if t["sch"]:
        L.append(SCH[t["sch"]])
    if track_products:
        L.append("if(j && Number.isInteger(j.id)){ const a=JSON.parse(pm.collectionVariables.get('createdProducts')||'[]'); a.push(j.id); pm.collectionVariables.set('createdProducts', JSON.stringify(a)); }")
    if t["extra"]:
        L.append(t["extra"])
    return L

def request_item(t, track_products=False):
    hdr = []
    if t["body"] is not None:
        hdr.append({"key": "Content-Type", "value": t["ctype"]})
    a = AUTH.get(t["auth"], t["auth"])
    if a is not None:
        hdr.append({"key": "Authorization", "value": a})
    url = t["url"]
    req = {"method": t["method"], "header": hdr,
           "url": {"raw": "{{baseUrl}}" + url, "host": ["{{baseUrl}}"], "path": [p for p in url.lstrip("/").split("?")[0].split("/")]}}
    if "?" in url:
        req["url"]["query"] = [dict(zip(("key", "value"), kv.split("=", 1))) for kv in url.split("?", 1)[1].split("&")]
    if t["body"] is not None:
        req["body"] = {"mode": "raw", "raw": t["body"]}
    events = [{"listen": "test", "script": {"type": "text/javascript", "exec": test_script(t, track_products)}}]
    if t["pre"]:
        events.insert(0, {"listen": "prerequest", "script": {"type": "text/javascript", "exec": t["pre"].split("\n")}})
    return {"name": "%s %s" % (t["id"], t["title"]), "event": events, "request": req}

# ---------- xlsx ----------
# Student decision 2026-12-09: all agent-proposed audit labels and own TCs reviewed and accepted.
CONFIRMED = "Yes (student, 2026-12-09)"
COLS = ["ID", "Title", "FR/SEC ref", "Category", "Method + URL", "Auth", "Body", "Expected status",
        "Expected result / schema", "Source", "Audit (PROPOSED)", "Audit reasoning", "Correction", "Student confirmed?",
        "Newman result", "Actual (observed)"]

def write_xlsx(path, rows, extra_sheets=None):
    wb = Workbook(); ws = wb.active; ws.title = "TestCases"
    ws.append(COLS)
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="305496")
    for r in rows:
        ws.append(r)
    widths = [9, 44, 14, 14, 30, 8, 46, 12, 52, 11, 14, 48, 40, 12, 12, 40]
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "C2"
    for name, data in (extra_sheets or {}).items():
        s = wb.create_sheet(name)
        for d in data:
            s.append(d)
        for c in s[1]:
            c.font = Font(bold=True)
    wb.save(path)

def row_of(t, audit=None, result=None, actual=None, stage="generate"):
    exp_status = "/".join(map(str, t["exp"]))
    r = [t["id"], t["title"], t["ref"], t["cat"], t["method"] + " " + t["url"], t["auth"],
         t["body"] if t["body"] is not None else "(none)", exp_status, t["result"], t["src"]]
    if stage in ("audit", "extend", "results") and audit:
        r += [audit[0], audit[1], audit[2], CONFIRMED]
    else:
        r += ["", "", "", ""]
    r += [result or "", actual or ""]
    return r
