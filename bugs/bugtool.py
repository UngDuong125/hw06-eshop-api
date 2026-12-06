"""Append bug rows to BUGS.md and write issue drafts. Used by the agent; data passed as python list of tuples:
(id, api, title, severity, found_by, spec_ref, steps, actual, expected)"""
import sys
def add(api_no, bugs, report):
    rows = "".join("| %s | %s | %s | %s | %s | TODO (student files) | bugs/screenshots/%s.png (TODO student) |\n" % (b[0], b[1], b[2], b[3], b[4], b[0]) for b in bugs)
    s = open('bugs/BUGS.md', encoding='utf-8').read().rstrip("\n") + "\n" + rows
    open('bugs/BUGS.md', 'w', encoding='utf-8').write(s)
    d = "# API %d bug details / GitHub issue drafts (student must file these and attach a screenshot)\n\n" % api_no
    for b in bugs:
        d += "## %s - %s\n**Severity:** %s  \n**Spec ref:** %s  \n**Detected by:** %s  \n\n**Steps to reproduce**\n1. Start SUT (`node server.js`, http://localhost:3000).\n2. %s\n\n**Actual:** %s  \n**Expected:** %s  \n**Evidence:** `newman-reports/%s`; screenshot TODO (student).\n\n" % (b[0], b[2], b[3], b[5], b[4], b[6], b[7], b[8], report)
    open('bugs/issue_drafts/API%d.md' % api_no, 'w', encoding='utf-8').write(d)
