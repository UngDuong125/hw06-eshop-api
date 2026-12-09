"""Build the HW06 submission zip: <StudentID>_HW06_AI_API_<SelfAssessedGrade>.zip (max 20 files, max 20 MB each).
Usage (repo root):  python tools/make_submission.py 090          (grade = 3 digits, 000-100)
                    python tools/make_submission.py 090 --check  (only report what is missing)
Re-export the PDFs first: python tools/export_pdfs.py
"""
import os, re, sys, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SID = "23120034"
FILES = [  # (path in repo, what it covers in "Required contents of the .zip")
    ("README.md", "README: self-assessment table, test summary, repo link"),
    ("REPORT.md", "main report (Markdown)"),
    ("pdf/REPORT.pdf", "main report (PDF) incl. AI audit appendix"),
    ("ai-audit/AI_AUDIT_REPORT.md", "AI audit report (Markdown)"),
    ("pdf/AI_AUDIT_REPORT.pdf", "AI audit report + prompts appendix (PDF)"),
    ("ai-audit/AI_CRITIQUE.md", "AI critique (Markdown)"),
    ("pdf/AI_CRITIQUE.pdf", "AI critique (PDF)"),
    ("postman/eshop-api.postman_collection.json", "Postman collection"),
    ("newman-reports/full.html", "Newman HTML report (all 3 APIs)"),
    ("pdf/CICD_REPORT.pdf", "CI/CD report: config, 2 runs, links, screenshots"),
    ("testcases/TestCases_API1.xlsx", "Excel test cases API 1"),
    ("testcases/TestCases_API2.xlsx", "Excel test cases API 2"),
    ("testcases/TestCases_API3.xlsx", "Excel test cases API 3"),
    ("testcases/TestSummary.xlsx", "test summary"),
    ("generator/DESIGN.md", "generator design + pseudocode"),
    ("generator/DIAGRAM.drawio.png", "self-drawn generator diagram"),
    ("skill/eshop-api-testgen/scripts/generate.py", "generator implementation (.py)"),
    ("pdf/BUGS.pdf", "bug report + screenshots + GitHub Issues page"),
    ("pdf/EVIDENCE.pdf", "X-Student-Id console + Newman/hostname screenshots"),
    ("git_commit_log.txt", "git commit log"),
]


def problems():
    out = []
    for p, what in FILES:
        fp = os.path.join(ROOT, p)
        if not os.path.exists(fp): out.append("MISSING %s (%s)" % (p, what))
        elif os.path.getsize(fp) > 20 * 1024 * 1024: out.append("TOO LARGE %s (> 20 MB)" % p)
    readme = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    if "Demo video: TODO" in readme: out.append("README: demo video link is still TODO")
    if re.search(r"\| \d \| [^|]+ \| \d+ \| \|", readme) or "| **Total** | 100 | |" in readme: out.append("README: self-assessment 'Self' column is empty")
    crit = open(os.path.join(ROOT, "ai-audit/AI_CRITIQUE.md"), encoding="utf-8").read()
    words = len(re.sub(r"^#.*$", "", crit, flags=re.M).split())
    if "TODO" in crit or not 200 <= words <= 300: out.append("AI_CRITIQUE.md: %d words (needs 200-300, own voice)" % words)
    for doc in ("REPORT.md", "README.md"):
        if "pending student" in open(os.path.join(ROOT, doc), encoding="utf-8").read():
            out.append("%s: audit labels still marked 'pending student confirmation'" % doc)
    return out


def main():
    if len(sys.argv) < 2 or not re.fullmatch(r"0\d\d|100", sys.argv[1]): sys.exit(__doc__)
    grade, check_only = sys.argv[1], "--check" in sys.argv
    assert len(FILES) <= 20
    issues = problems()
    for i in issues: print("  ! " + i)
    if check_only: print("%d open issue(s)" % len(issues)); return
    if any(i.startswith(("MISSING", "TOO LARGE")) for i in issues): sys.exit("fix the missing/oversized files first")
    os.makedirs(os.path.join(ROOT, "dist"), exist_ok=True)
    zp = os.path.join(ROOT, "dist", "%s_HW06_AI_API_%s.zip" % (SID, grade))
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for p, _ in FILES: z.write(os.path.join(ROOT, p), p)
    print("wrote %s: %d files, %.1f MB" % (os.path.relpath(zp, ROOT), len(FILES), os.path.getsize(zp) / 1048576))


if __name__ == "__main__":
    main()
