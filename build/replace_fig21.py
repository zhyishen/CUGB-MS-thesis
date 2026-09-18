# -*- coding: utf-8 -*-
"""外科手术式替换 ms.docx 中图 2.1 的图片字节，其余内容（含 Zotero 域）一概不动。
依据媒体像素尺寸（1746x1022）定位架构图对应的 media 文件。"""
import io, zipfile, shutil, struct

DOCX = r'E:\mycode\CUGB-MS-thesis\ms.docx'
BAK  = r'E:\mycode\CUGB-MS-thesis\build\ms_backup_before_fig21.docx'
NEW  = r'E:\mycode\CUGB-MS-thesis\build\fig_arch_new.png'

def png_size(data):
    assert data[:8] == b'\x89PNG\r\n\x1a\n'
    w, h = struct.unpack('>II', data[16:24])
    return w, h

shutil.copy2(DOCX, BAK)
print('backup ->', BAK)

new_bytes = io.open(NEW, 'rb').read()
nw, nh = png_size(new_bytes)
print('new png:', nw, 'x', nh)

zin = zipfile.ZipFile(DOCX, 'r')
names = zin.namelist()
target = None
for n in names:
    if n.startswith('word/media/') and n.lower().endswith('.png'):
        d = zin.read(n)
        try:
            w, h = png_size(d)
        except Exception:
            continue
        print('  media:', n, w, 'x', h)
        if (w, h) == (1746, 1022):
            assert target is None, 'multiple 1746x1022 images!'
            target = n
assert target is not None, 'arch image not found in docx'
assert (nw, nh) == (1746, 1022), 'aspect mismatch, extent would need edit'
print('replacing:', target)

# 重写 zip：逐项拷贝，仅替换目标项（保持其余字节与结构不变）
items = [(info, zin.read(info.filename)) for info in zin.infolist()]
zin.close()
zout = zipfile.ZipFile(DOCX, 'w', zipfile.ZIP_DEFLATED)
for info, data in items:
    if info.filename == target:
        data = new_bytes
    zout.writestr(info, data)
zout.close()
print('done')
