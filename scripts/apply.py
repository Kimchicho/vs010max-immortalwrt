#!/usr/bin/env python3
"""Apply VS010 MAX support to an ImmortalWrt source tree."""
import os, sys, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = sys.argv[1] if len(sys.argv) > 1 else "src"

def copy(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)
    print("wrote", dst)

# 1. DTS
copy(os.path.join(ROOT, "files", "ipq5018-cucc-vs010max.dts"),
     os.path.join(SRC, "target/linux/qualcommax/dts/ipq5018-cucc-vs010max.dts"))

# 2. image recipe
mk = os.path.join(SRC, "target/linux/qualcommax/image/ipq50xx.mk")
block = open(os.path.join(ROOT, "files", "ipq50xx-device.mk"), encoding="utf-8").read()
txt = open(mk, encoding="utf-8").read()
if "Device/cucc_vs010max" not in txt:
    if not txt.endswith("\n"):
        txt += "\n"
    txt += block
    open(mk, "w", encoding="utf-8").write(txt)
    print("appended device block to", mk)
else:
    print("device block already present")
print("OK")
