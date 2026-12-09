"""Step 1 - parse a Markdown API specification into an endpoint model (JSON).

Usage: python parse_spec.py <api_specification.md> [-o endpoints.json]

Recognised patterns (EShop spec style, Vietnamese or English):
  ## <section>                      -> section; a line mentioning `Authorization` sets auth=user for the section
  ### <subsection>                  -> subsection; "(Dành cho Admin)" / "Admin" in a title sets auth=admin
  `METHOD /path`                    -> endpoint (several per subsection allowed, e.g. "Thêm / Sửa / Xóa")
  ```json ... ```                   -> example request body for the POST/PUT/PATCH endpoints of the subsection
  (200 OK): `{...}`                 -> example success response
Output: list of {id, method, path, section, title, auth, body_example, fields, success_status, success_example}
"""
import argparse, json, re, sys

EP_RE = re.compile(r"`(GET|POST|PUT|PATCH|DELETE)\s+(/[^`\s]*)`")
OK_RE = re.compile(r"\((\d{3})[^)]*\)\s*:?\**\s*:?\s*`(\{.*\})`")
INLINE_BODY_RE = re.compile(r"Body[^`]*`(\{.*?\})`")
WRITE = {"POST", "PUT", "PATCH"}


def infer_type(v):
    if isinstance(v, bool): return "boolean"
    if isinstance(v, int): return "integer"
    if isinstance(v, float): return "number"
    if isinstance(v, list): return "array"
    if isinstance(v, dict): return "object"
    return "string"


def parse(text):
    eps, sec_auth, sec, sub, sub_auth = [], "none", "", "", None
    sub_eps, in_json, buf = [], False, []

    def attach_body(obj):
        for e in sub_eps:
            if e["method"] in WRITE and e["body_example"] is None:
                e["body_example"] = obj
                e["fields"] = {k: {"type": infer_type(v), "example": v} for k, v in obj.items()} if isinstance(obj, dict) else {}

    for raw in text.splitlines():
        line = raw.strip()
        if in_json:
            if line.startswith("```"):
                in_json = False
                try: attach_body(json.loads("\n".join(buf)))
                except json.JSONDecodeError: pass
            else: buf.append(raw)
            continue
        if line.startswith("```json"):
            in_json, buf = True, []; continue
        if line.startswith("## "):
            sec, sec_auth, sub, sub_auth, sub_eps = line[3:].strip(), "none", "", None, []
            continue
        if line.startswith("### "):
            sub, sub_eps = line[4:].strip(), []
            sub_auth = "admin" if re.search(r"admin", sub, re.I) else None
            continue
        if "Authorization" in line and not EP_RE.search(line):
            level = "admin" if re.search(r"admin", line, re.I) else "user"
            if sub:  # note inside a subsection applies to that subsection only
                sub_auth = "admin" if sub_auth == "admin" else level
            else:    # note right under a ## heading applies to the whole section
                sec_auth = level
            for e in sub_eps:
                e["auth"] = sub_auth or sec_auth
            continue
        ib_line = INLINE_BODY_RE.search(line)
        if ib_line and not EP_RE.search(line) and sub_eps:  # "- Body (JSON): `{...}`" on its own line
            try: attach_body(json.loads(ib_line.group(1)))
            except json.JSONDecodeError: pass
        for m in EP_RE.finditer(line):
            title = re.sub(r"^[-*\s]*\**([^*:]+)\**:.*", r"\1", line).strip()
            auth = sub_auth or sec_auth
            if re.search(r"admin", title, re.I): auth = "admin"
            e = {"id": f"{m.group(1)} {m.group(2)}", "method": m.group(1), "path": m.group(2), "section": sec,
                 "title": sub if title.lower().startswith("endpoint") else f"{sub} / {title}", "auth": auth,
                 "body_example": None, "fields": {}, "success_status": 200, "success_example": None}
            ib = INLINE_BODY_RE.search(line)
            if ib and e["method"] in WRITE:
                try:
                    obj = json.loads(ib.group(1)); e["body_example"] = obj
                    e["fields"] = {k: {"type": infer_type(v), "example": v} for k, v in obj.items()}
                except json.JSONDecodeError: pass
            eps.append(e); sub_eps.append(e)
        ok = OK_RE.search(line)
        if ok and sub_eps:
            try:
                sub_eps[-1]["success_status"] = int(ok.group(1)); sub_eps[-1]["success_example"] = json.loads(ok.group(2))
            except json.JSONDecodeError: pass
    return eps


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("spec"); ap.add_argument("-o", "--out")
    a = ap.parse_args()
    eps = parse(open(a.spec, encoding="utf-8").read())
    out = json.dumps(eps, ensure_ascii=False, indent=2)
    if a.out: open(a.out, "w", encoding="utf-8").write(out)
    for e in eps:
        print(f"{e['id']:<38} auth={e['auth']:<5} fields={','.join(e['fields']) or '-'}")
    print(f"\n{len(eps)} endpoints" + (f" -> {a.out}" if a.out else ""), file=sys.stderr)


if __name__ == "__main__":
    main()
