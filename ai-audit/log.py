"""Append an interaction to AI_AUDIT_REPORT.md and the appendix. usage: python log.py N "task" "time" "prompt" "output" "review" """
import sys
n, task, tm, prompt, out, rev = sys.argv[1:7]
tool = "Claude Code (Sonnet 5.5, VS Code extension)"
r = open("AI_AUDIT_REPORT.md", encoding="utf-8").read().rstrip("\n") + "\n"
r += "| %s | %s | %s | %s | %s | %s | %s |\n" % (n, tool, tm, task, prompt.replace("|", "/").replace("\n", " "), out.replace("|", "/").replace("\n", " "), rev.replace("|", "/").replace("\n", " "))
open("AI_AUDIT_REPORT.md", "w", encoding="utf-8").write(r)
a = open("AI_AUDIT_APPENDIX_PROMPTS.md", encoding="utf-8").read().rstrip("\n")
a += "\n\n## #%s - %s\n- Tool: %s\n- Date/time: %s\n- Prompt:\n```\n%s\n```\n- Output: %s\n- My review: %s\n" % (n, task, tool, tm, prompt, out, rev)
open("AI_AUDIT_APPENDIX_PROMPTS.md", "w", encoding="utf-8").write(a + "\n")
