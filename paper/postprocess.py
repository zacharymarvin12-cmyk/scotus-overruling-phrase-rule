#!/usr/bin/env python3
"""Move the internal-draft banner to just after \\maketitle; path-wrap repo paths and hashes."""
from pathlib import Path
import re

p = Path("PAPER.tex")
t = p.read_text()
# Banner is the first bold INTERNAL DRAFT paragraph block before Introduction.
start_token = "\\textbf{INTERNAL PREPRINT DRAFT."
if start_token not in t:
    raise SystemExit("banner marker not found")
start = t.index(start_token)
# Cut from banner through the copyright line up to Introduction
end = t.index("\\section{Introduction}")
banner = t[start:end].strip() + "\n\n"
t = t[:start] + t[end:]
needle = "\\maketitle\n"
if needle not in t:
    raise SystemExit("maketitle not found")
t = t.replace(needle, needle + banner, 1)

def to_path(m):
    s = m.group(1)
    raw = s.replace("\\_", "_").replace("\\#", "#").replace("\\{", "{").replace("\\}", "}")
    return "\\path{" + raw + "}"

t = re.sub(r"\\texttt\{(/workspace/[^}]*)\}", to_path, t)
t = re.sub(r"\\texttt\{(/cursor/[^}]*)\}", to_path, t)
t = re.sub(r"\\texttt\{([0-9a-f]{16,64})\}", to_path, t)
p.write_text(t)
print("post-processed PAPER.tex; path count", t.count("\\path{"))
