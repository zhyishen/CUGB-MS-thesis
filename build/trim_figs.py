"""裁掉 figschapter2 图件的纯白边，输出到 figs/chapter2/_trim（原图不动）。"""
import os
from PIL import Image
import numpy as np

ROOT = "figs/chapter2"
OUT = os.path.join(ROOT, "_trim")
PAD = 14          # 保留少量留白，避免裁到描边
THRESH = 245      # 判定"非白"的阈值

rows = []
for dirpath, _, files in os.walk(ROOT):
    if "_trim" in dirpath:
        continue
    for fn in sorted(files):
        if not fn.lower().endswith(".png"):
            continue
        src = os.path.join(dirpath, fn)
        rel = os.path.relpath(src, ROOT)
        im = Image.open(src).convert("RGB")
        a = np.asarray(im)
        mask = (a < THRESH).any(axis=2)
        ys, xs = np.where(mask)
        if len(xs) == 0:
            continue
        h, w = mask.shape
        l = max(0, xs.min() - PAD)
        r = min(w, xs.max() + 1 + PAD)
        t = max(0, ys.min() - PAD)
        b = min(h, ys.max() + 1 + PAD)
        dst = os.path.join(OUT, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        im.crop((l, t, r, b)).save(dst, optimize=True)
        cw, ch = r - l, b - t
        rows.append((rel, w, h, cw, ch, round(cw / ch, 2), round(cw / w * 100, 1)))

print(f"{'file':44s} {'orig':>12s} {'crop':>12s} {'AR':>5s} {'宽保留%':>7s}")
for rel, w, h, cw, ch, ar, keep in rows:
    print(f"{rel:44s} {w}x{h:<7d} {cw}x{ch:<7d} {ar:>5} {keep:>7}")
print("\n共处理", len(rows), "张")
