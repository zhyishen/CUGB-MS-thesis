# -*- coding: utf-8 -*-
"""List commits and non-venv scripts in the repo history; optionally recover files."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from importlib import util
spec = util.spec_from_file_location("git_pack", os.path.join(os.path.dirname(__file__), "04_git_pack.py"))
gp = util.module_from_spec(spec); spec.loader.exec_module(gp)

r = gp.Repo()
heads = set()
for line in open(os.path.join(gp.GIT, "logs", "HEAD"), "rb").read().decode("utf-8", "replace").splitlines():
    parts = line.split()
    if parts:
        heads.add(parts[0]); heads.add(parts[1])
refs = os.path.join(gp.GIT, "packed-refs")
if os.path.exists(refs):
    for line in open(refs, "rb").read().decode("utf-8", "replace").splitlines():
        if line and not line.startswith("#") and not line.startswith("^"):
            heads.add(line.split()[0])

seen = []
todo = list(heads)
while todo:
    sha = todo.pop()
    if sha in seen:
        continue
    try:
        c = r.commit(sha)
    except Exception as e:
        print("skip", sha[:10], e); continue
    seen.append(sha)
    todo.extend(c["parents"])

# print oldest first by commit timestamp
def ctime(sha):
    c = r.commit(sha)
    return c.get("author", "")
for sha in sorted(seen, key=lambda s: ctime(s)):
    c = r.commit(sha)
    files = r.walk(c["tree"])
    scripts = [p for p in files if p.endswith(".py") and "/venv/" not in p and not p.startswith("build/")]
    print("\n", sha[:10], c.get("author", "")[:60])
    print("  msg:", c["message"].splitlines()[0][:120])
    print("  parents:", [p[:10] for p in c["parents"]], "files", len(files), "scripts", len(scripts))
    for p in scripts:
        if "plotting" not in p:
            print("     ", p, files[p][1][:8])
    # look for likely trend-analysis code
    for p in scripts:
        if any(k in p.lower() for k in ["trend", "chapter3", "starima", "cluster", "trend_analysis"]) and "plotting" not in p:
            print("  CANDIDATE:", p, "blob", files[p][1], "size", len(r._find(files[p][1])[1]))
