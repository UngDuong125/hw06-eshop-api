"""Export the Markdown deliverables to pdf/ (HW06, 23120034).
Markdown -> HTML (python-markdown) -> PDF (headless Chrome via Playwright). Screenshots referenced by a document are
embedded in its PDF so the zip stays within 20 files.
Usage (repo root): python tools/export_pdfs.py [names...]   names: report audit critique cicd bugs evidence (default: all)
"""
import glob, os, re, sys, tempfile
import markdown
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "pdf")
CSS = """body{font-family:'Segoe UI',Arial,sans-serif;font-size:10pt;line-height:1.35;margin:0}
h1{font-size:17pt;border-bottom:2px solid #305496;padding-bottom:3px}h2{font-size:13.5pt;color:#305496;margin-top:18px}
h3{font-size:11.5pt}table{border-collapse:collapse;width:100%;margin:6px 0;font-size:8.3pt;page-break-inside:auto}
tr{page-break-inside:avoid}th,td{border:1px solid #bbb;padding:3px 5px;vertical-align:top;word-break:normal;overflow-wrap:break-word}
th{background:#305496;color:#fff}td:first-child{white-space:nowrap}code{font-family:Consolas,monospace;font-size:8.6pt;background:#f2f2f2;padding:0 2px}
pre{background:#f5f5f5;border:1px solid #ddd;padding:6px;font-size:8pt;white-space:pre-wrap}
img{max-width:100%;border:1px solid #ccc;margin:4px 0}.shot{page-break-inside:avoid;margin-bottom:10px}
.shot p{font-weight:600;margin:6px 0 2px}blockquote{border-left:3px solid #aaa;margin-left:0;padding-left:8px;color:#444}"""


def read(p): return open(os.path.join(ROOT, p), encoding="utf-8").read()


def escape_html(md_text):
    """Raw '<' outside code is text here (test payloads such as <script>), not markup."""
    out, fence = [], False
    for line in md_text.split("\n"):
        if line.lstrip().startswith("```"): fence = not fence; out.append(line); continue
        if fence: out.append(line); continue
        parts = re.split(r"(`[^`]*`)", line)
        out.append("".join(x if x.startswith("`") else x.replace("<", "&lt;") for x in parts))
    return "\n".join(out)


def to_html(md_text, base_dir, title):
    html = markdown.markdown(md_text, extensions=["tables", "fenced_code", "sane_lists"])
    def absolutize(m):  # make relative links/images absolute file URLs so Chrome can load them
        attr, url = m.group(1), m.group(2)
        if re.match(r"^(https?:|file:|#|mailto:)", url): return m.group(0)
        return '%s="%s"' % (attr, "file:///" + os.path.abspath(os.path.join(base_dir, url)).replace("\\", "/"))
    html = re.sub(r'(src|href)="([^"]+)"', absolutize, html)
    return "<!DOCTYPE html><html><head><meta charset='utf-8'><title>%s</title><style>%s</style></head><body>%s</body></html>" % (title, CSS, html)


def shots(title, paths):
    parts = ["\n\n## %s\n" % title]
    for p in paths:
        parts.append('<div class="shot"><p>%s</p><img src="file:///%s"></div>' % (os.path.relpath(p, ROOT).replace("\\", "/"), os.path.abspath(p).replace("\\", "/")))
    return "\n".join(parts)


def docs():
    d = {}
    d["report"] = ("REPORT.pdf", escape_html(read("REPORT.md")) + "\n\n---\n\n# Appendix – AI Audit Report\n\n" + escape_html(read("ai-audit/AI_AUDIT_REPORT.md").split("\n", 1)[1]), ROOT)
    d["audit"] = ("AI_AUDIT_REPORT.pdf", escape_html(read("ai-audit/AI_AUDIT_REPORT.md") + "\n\n---\n\n" + read("ai-audit/AI_AUDIT_APPENDIX_PROMPTS.md")), os.path.join(ROOT, "ai-audit"))
    d["critique"] = ("AI_CRITIQUE.pdf", escape_html(read("ai-audit/AI_CRITIQUE.md")), os.path.join(ROOT, "ai-audit"))
    d["cicd"] = ("CICD_REPORT.pdf", escape_html(read("ci-cd/CICD_REPORT.md")) + shots("Screenshots", sorted(glob.glob(os.path.join(ROOT, "ci-cd/screenshots/*.png")))), os.path.join(ROOT, "ci-cd"))
    bug_imgs = sorted(glob.glob(os.path.join(ROOT, "bugs/screenshots/BUG-*.png")))
    d["bugs"] = ("BUGS.pdf", escape_html(read("bugs/BUGS.md")) + shots("GitHub Issues page", [os.path.join(ROOT, "bugs/screenshots/github/issues_list.png")])
                 + shots("Bug reproduction screenshots (attached to issues #1-#25)", bug_imgs), os.path.join(ROOT, "bugs"))
    ev = [os.path.join(ROOT, "evidence/x-student-id/" + f) for f in sorted(os.listdir(os.path.join(ROOT, "evidence/x-student-id"))) if f.endswith(".png")]
    ev += sorted(glob.glob(os.path.join(ROOT, "evidence/newman/*.png")))
    d["evidence"] = ("EVIDENCE.pdf", escape_html(read("evidence/README.md")) + shots("Screenshots", ev), os.path.join(ROOT, "evidence"))
    return d


def main():
    want = sys.argv[1:] or ["report", "audit", "critique", "cicd", "bugs", "evidence"]
    os.makedirs(OUT, exist_ok=True)
    all_docs = docs(); tmp = tempfile.mkdtemp()
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", headless=True); pg = b.new_page()
        for name in want:
            fname, md_text, base = all_docs[name]
            if name == "critique" and ("TODO" in md_text or len(md_text.split()) < 150):
                print("skip %s: AI_CRITIQUE.md is still a stub (write it first)" % fname); continue
            hp = os.path.join(tmp, fname + ".html")
            open(hp, "w", encoding="utf-8").write(to_html(md_text, base, fname))
            pg.goto("file:///" + hp.replace("\\", "/")); pg.wait_for_load_state("load")
            pg.pdf(path=os.path.join(OUT, fname), format="A4", print_background=True,
                   margin={"top": "14mm", "bottom": "14mm", "left": "12mm", "right": "12mm"},
                   display_header_footer=True, header_template="<span></span>",
                   footer_template="<div style='font-size:7pt;width:100%;text-align:center;color:#777'>HW06 – 23120034 – " + fname + " – <span class='pageNumber'></span>/<span class='totalPages'></span></div>")
            print("wrote pdf/%s (%d KB)" % (fname, os.path.getsize(os.path.join(OUT, fname)) // 1024))
        b.close()


if __name__ == "__main__":
    main()
