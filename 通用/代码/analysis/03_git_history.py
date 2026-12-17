# -*- coding: utf-8 -*-
"""Minimal read-only git object browser (no git executable needed)."""
import os, sys, zlib

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
GIT = os.path.join(ROOT, ".git")

def obj(sha):
    p = os.path.join(GIT, "objects", sha[:2], sha[2:])
    if not os.path.exists(p):
        raise FileNotFoundError(p)
    raw = zlib.decompress(open(p, "rb").read())
    head, body = raw.split(b"\0", 1)
    typ, size = head.split(b" ")
    return typ.decode(), body

def commit(sha):
    typ, body = obj(sha)
    s = body.decode("utf-8", "replace")
    head, _, msg = s.partition("\n\n")
    d = {}
    for line in head.splitlines():
        if line.startswith("tree "):
            d["tree"] = line.split()[1]
        elif line.startswith("parent "):
            d.setdefault("parents", []).append(line.split()[1])
    d["message"] = msg.strip()
    return d

def tree(sha, prefix=""):
    typ, body = obj(sha)
    i = 0
    out = {}
    while i < len(body):
        j = body.index(b" ", i)
        mode = body[i:j].decode()
        k = body.index(b"\0", j)
        name = body[j + 1:k].decode("utf-8", "replace")
        oid = body[k + 1:k + 21].hex()
        out[prefix + name] = (mode, oid)
        i = k + 21
    return out

def walk(tree_sha, prefix=""):
    files = {}
    for path, (mode, oid) in tree(tree_sha, prefix).items():
        if mode == "40000" or mode == "040000":
            files.update(walk(oid, path + "/"))
        else:
            files[path] = (mode, oid)
    return files

if __name__ == "__main__":
    logpath = os.path.join(GIT, "logs", "HEAD")
    lines = open(logpath, "rb").read().decode("utf-8", "replace").splitlines()
    seen = []
    for line in lines:
        parts = line.split("\t")
        meta = parts[0].split()
        new = meta[1]
        msg = parts[1] if len(parts) > 1 else ""
        if new not in [x[0] for x in seen]:
            seen.append((new, msg))
    seen.reverse()
    print("commits:", len(seen))
    for sha, msg in seen:
        c = commit(sha)
        print(sha[:10], len(c.get("parents", [])), msg[:100])
    # list files of the earliest commit containing pipeline code
    for sha, msg in seen:
        c = commit(sha)
        files = walk(c["tree"])
        hits = [p for p in files if p.endswith(".py") and ("pipeline" in p or "trend_analysis" in p or "word" in p.lower())]
        print("\n", sha[:10], msg[:60], "files", len(files), "py hits", len(hits))
        for h in hits[:40]:
            print("   ", h, files[h][0])
