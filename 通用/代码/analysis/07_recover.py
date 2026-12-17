# -*- coding: utf-8 -*-
"""Recover a file from a git commit: python 07_recover.py <commit> <repo-path> <out-path>"""
import os, sys
from importlib import util
spec = util.spec_from_file_location("git_pack", os.path.join(os.path.dirname(__file__), "04_git_pack.py"))
gp = util.module_from_spec(spec); spec.loader.exec_module(gp)
r = gp.Repo()
sha, path, out = sys.argv[1], sys.argv[2], sys.argv[3]
c = r.commit(sha)
files = r.walk(c["tree"])
mode, oid = files[path]
typ, body = r._find(oid)
os.makedirs(os.path.dirname(out), exist_ok=True)
open(out, "wb").write(body)
print("wrote", out, len(body))
