# -*- coding: utf-8 -*-
import os, sys
from importlib import util
spec = util.spec_from_file_location("git_pack", os.path.join(os.path.dirname(__file__), "04_git_pack.py"))
gp = util.module_from_spec(spec); spec.loader.exec_module(gp)
r = gp.Repo()
sha = sys.argv[1] if len(sys.argv) > 1 else "6214211f39"
c = r.commit(sha)
files = r.walk(c["tree"])
for p in sorted(files):
    if "/venv/" in p or p.startswith("build/") or p.startswith(".git/"):
        continue
    if any(p.startswith(x) for x in ["code/", "scripts/", "tmp/", "analysis_output/legacy_python_png/", "data/"]) and (p.endswith(".py") or p.endswith(".txt") or p.endswith(".md") or p.endswith(".csv")):
        if p.startswith("data/") and not p.endswith(".csv"):
            continue
        if p.startswith("figs/") and not p.endswith(".py"):
            continue
        size = len(r._find(files[p][1])[1])
        print(f"{(size):>10} {p}")
