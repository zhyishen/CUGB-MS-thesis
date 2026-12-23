# -*- coding: utf-8 -*-
"""Minimal git pack + loose-object reader for the thesis repo (no git exe/deps)."""
import os, struct, zlib, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
GIT = os.path.join(ROOT, ".git")

class Repo:
    def __init__(self):
        self.pack_files = []
        pdir = os.path.join(GIT, "objects", "pack")
        if os.path.isdir(pdir):
            for f in os.listdir(pdir):
                if f.endswith(".idx"):
                    self.pack_files.append(self._load_idx(os.path.join(pdir, f)))
        self.cache = {}

    def _load_idx(self, idx_path):
        raw = open(idx_path, "rb").read()
        assert raw[:4] == b"\xfftOc", "idx v2 expected"
        version = struct.unpack(">I", raw[4:8])[0]
        fan = struct.unpack(">256I", raw[8:8 + 1024])
        n = fan[255]
        pos = 8 + 1024
        names = raw[pos:pos + 20 * n]
        pos += 20 * n
        pos += 4 * n  # crc
        off_raw = raw[pos:pos + 4 * n]
        pos += 4 * n
        large_raw = raw[pos:]
        offsets = []
        for i in range(n):
            v = struct.unpack(">I", off_raw[i * 4:i * 4 + 4])[0]
            if v & 0x80000000:
                li = v & 0x7fffffff
                v = struct.unpack(">Q", large_raw[li * 8:li * 8 + 8])[0]
            offsets.append(v)
        pack_path = idx_path[:-4] + ".pack"
        pack = open(pack_path, "rb").read()
        d = {}
        for i in range(n):
            sha = names[i * 20:(i + 1) * 20].hex()
            d[sha] = offsets[i]
        return {"idx": idx_path, "pack": pack, "map": d}

    def _find(self, sha):
        if sha in self.cache:
            return self.cache[sha]
        p = os.path.join(GIT, "objects", sha[:2], sha[2:])
        if os.path.exists(p):
            raw = zlib.decompress(open(p, "rb").read())
            head, body = raw.split(b"\0", 1)
            typ = head.split(b" ")[0].decode()
            tmap = {"commit": "commit", "tree": "tree", "blob": "blob", "tag": "tag"}
            return tmap.get(typ, typ), body
        for pk in self.pack_files:
            off = pk["map"].get(sha)
            if off is not None:
                typ, data = self._read_at(pk, off)
                self.cache[sha] = (typ, data)
                return typ, data
        raise KeyError("object not found: " + sha)

    def _read_at(self, pk, off, depth=0):
        pack = pk["pack"]
        pos = off
        c = pack[pos]; pos += 1
        typ = (c >> 4) & 7
        size = c & 15
        shift = 4
        while c & 0x80:
            c = pack[pos]; pos += 1
            size |= (c & 0x7f) << shift
            shift += 7
        base = None
        if typ == 6:  # OFS_DELTA
            c = pack[pos]; pos += 1
            base_off = c & 0x7f
            while c & 0x80:
                c = pack[pos]; pos += 1
                base_off = ((base_off + 1) << 7) | (c & 0x7f)
            base = ("ofs", off - base_off)
        elif typ == 7:  # REF_DELTA
            base = ("ref", pack[pos:pos + 20].hex()); pos += 20
        z = zlib.decompressobj()
        data = z.decompress(pack[pos:])
        data += z.flush()
        if typ == 6 or typ == 7:
            if base[0] == "ofs":
                btyp, bdata = self._read_at(pk, base[1], depth + 1)
            else:
                btyp, bdata = self._find(base[1])
                btyp = btyp if isinstance(btyp, str) else btyp
            # apply git delta
            out = self._apply_delta(bdata, data)
            return btyp, out
        tname = {1: "commit", 2: "tree", 3: "blob", 4: "tag"}.get(typ, str(typ))
        return tname, data

    @staticmethod
    def _read_varint(data, i):
        val = 0; shift = 0
        while True:
            c = data[i]; i += 1
            val |= (c & 0x7f) << shift
            shift += 7
            if not (c & 0x80):
                return val, i

    def _apply_delta(self, base, delta):
        i = 0
        src_size, i = self._read_varint(delta, i)
        dst_size, i = self._read_varint(delta, i)
        assert src_size == len(base), (src_size, len(base))
        out = bytearray()
        while i < len(delta):
            cmd = delta[i]; i += 1
            if cmd & 0x80:
                cp_off = 0; cp_size = 0
                for j in range(4):
                    if cmd & (1 << j):
                        cp_off |= delta[i] << (8 * j); i += 1
                for j in range(3):
                    if cmd & (1 << (4 + j)):
                        cp_size |= delta[i] << (8 * j); i += 1
                if cp_size == 0:
                    cp_size = 0x10000
                out += base[cp_off:cp_off + cp_size]
            elif cmd:
                out += delta[i:i + cmd]; i += cmd
            else:
                raise ValueError("bad delta cmd 0")
        assert len(out) == dst_size, (len(out), dst_size)
        return bytes(out)

    def tree(self, sha):
        typ, body = self._find(sha)
        assert typ == "tree", typ
        i = 0; out = {}
        while i < len(body):
            j = body.index(b" ", i)
            mode = body[i:j].decode()
            k = body.index(b"\0", j)
            name = body[j + 1:k].decode("utf-8", "replace")
            oid = body[k + 1:k + 21].hex()
            out[name] = (mode, oid)
            i = k + 21
        return out

    def commit(self, sha):
        typ, body = self._find(sha)
        assert typ == "commit", typ
        s = body.decode("utf-8", "replace")
        head, _, msg = s.partition("\n\n")
        d = {"tree": None, "parents": [], "message": msg.strip()}
        for line in head.splitlines():
            if line.startswith("tree "):
                d["tree"] = line.split()[1]
            elif line.startswith("parent "):
                d["parents"].append(line.split()[1])
            elif line.startswith("author "):
                d["author"] = line[7:]
        return d

    def walk(self, tree_sha, prefix=""):
        out = {}
        for name, (mode, oid) in self.tree(tree_sha).items():
            path = prefix + name
            if mode == "40000":
                out.update(self.walk(oid, path + "/"))
            else:
                out[path] = (mode, oid)
        return out

if __name__ == "__main__":
    r = Repo()
    print("packs", [(len(p["map"]), len(p["pack"])) for p in r.pack_files])
    for sha in ["a871a97f9831917416461a67f6d23b7bda14b3ed",
                "a0ae9abf36e0901a54c6c1ac87b518ba8b6321be",
                "e09ff2532d84348be638b532086262487215a8b4"]:
        c = r.commit(sha)
        print("\ncommit", sha[:10], "parents", [p[:10] for p in c["parents"]], "msg", c["message"][:80])
        files = r.walk(c["tree"])
        print(" files", len(files))
        for p in sorted(files):
            if p.endswith(".py") or "pipeline" in p.lower() or "build" in p.lower():
                print("   ", p, files[p][0], files[p][1][:8])
    if "--search" not in sys.argv:
        sys.exit(0)
    # search blobs for analysis script text
    print("\nsearching objects...")
    allsha = set()
    for pk in r.pack_files:
        allsha.update(pk["map"].keys())
    hits = 0
    for sha in allsha:
        try:
            typ, body = r._find(sha)
        except Exception as e:
            continue
        if typ == "blob" and len(body) < 3_000_000:
            if b"chapter3_1" in body or b"impute_panel" in body or b"STARIMA" in body:
                print("hit", sha[:10], len(body), body[:100])
                hits += 1
                if hits > 20: break
