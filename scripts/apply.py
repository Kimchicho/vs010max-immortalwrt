#!/usr/bin/env python3
"""Apply VS010 MAX (cucc_vs010max) support to an ImmortalWrt source tree.

Steps:
  1. install device tree + image recipe (ipq50xx.mk)
  2. add ipq-wifi-cucc_vs010max board package (factory BDFs -> board-2.bin)
  3. add ath11k caldata extraction for cucc,vs010max (ART offsets from stock fw)
  4. add default LAN/WAN layout for cucc,vs010max
"""
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = sys.argv[1] if len(sys.argv) > 1 else "src"


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def write(p, s):
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)


def copy(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)
    print("wrote", dst)


# ---------------------------------------------------------------- 1. DTS + mk
copy(os.path.join(ROOT, "files", "ipq5018-cucc-vs010max.dts"),
     os.path.join(SRC, "target/linux/qualcommax/dts/ipq5018-cucc-vs010max.dts"))
copy(os.path.join(ROOT, "files", "board-cucc_vs010max.ipq5018"),
     os.path.join(SRC, "package/firmware/ipq-wifi/board-cucc_vs010max.ipq5018"))
copy(os.path.join(ROOT, "files", "board-cucc_vs010max.qcn6122"),
     os.path.join(SRC, "package/firmware/ipq-wifi/board-cucc_vs010max.qcn6122"))

mk = os.path.join(SRC, "target/linux/qualcommax/image/ipq50xx.mk")
txt = read(mk)
block = read(os.path.join(ROOT, "files", "ipq50xx-device.mk"))
if "Device/cucc_vs010max" not in txt:
    if not txt.endswith("\n"):
        txt += "\n"
    txt += block
    write(mk, txt)
    print("appended device block to", mk)
else:
    print("device block already present")

# ------------------------------------------------------- 2. ipq-wifi Makefile
wifimk = os.path.join(SRC, "package/firmware/ipq-wifi/Makefile")
txt = read(wifimk)
if "cucc_vs010max" not in txt:
    # add to ALLWIFIBOARDS: insert right before ALLWIFIPACKAGES line
    m = re.search(r"\nALLWIFIPACKAGES:=", txt)
    assert m, "ALLWIFIPACKAGES marker not found"
    head = txt[:m.start()].rstrip("\n")
    if not head.endswith("\\"):
        head += " \\"
    head += "\n\tcucc_vs010max \\\n"
    txt = head + txt[m.start():]

    marker = "$(foreach PACKAGE,$(ALLWIFIPACKAGES),$(eval $(call BuildPackage,$(PACKAGE))))"
    extra = (
        "define Build/Prepare\n"
        "\t$(call Build/Prepare/Default)\n"
        "\t$(CP) $(TOPDIR)/package/firmware/ipq-wifi/board-cucc_vs010max.* $(PKG_BUILD_DIR)/\n"
        "endef\n\n"
        "$(eval $(call generate-ipq-wifi-package,cucc_vs010max,China Unicom VS010 MAX))\n\n"
    )
    assert marker in txt, "BuildPackage line not found"
    txt = txt.replace(marker, extra + marker)
    write(wifimk, txt)
    print("patched", wifimk)
else:
    print("ipq-wifi Makefile already patched")

# ---------------------------------------------------- 3. ath11k caldata script
cal = os.path.join(SRC, "target/linux/qualcommax/ipq50xx/base-files/etc/hotplug.d/firmware/11-ath11k-caldata")
txt = read(cal)
if "cucc,vs010max" not in txt:
    entries = {
        '"ath11k/IPQ5018/hw1.0/cal-ahb-c000000.wifi.bin")': '0x1000',
        '"ath11k/QCN6122/hw1.0/cal-ahb-b00a040.wifi.bin")': '0x26800',
    }
    for hdr, off in entries.items():
        pos = txt.find(hdr)
        assert pos >= 0, "firmware header not found: " + hdr
        anchor = '\tcase "$board" in\n'
        p2 = txt.find(anchor, pos)
        assert p2 >= 0, "board case not found after " + hdr
        ins = p2 + len(anchor)
        block = (
            "\tcucc,vs010max)\n"
            "\t\tcaldata_extract \"0:art\" %s 0x20000\n"
            "\t\t;;\n" % off
        )
        txt = txt[:ins] + block + txt[ins:]
    write(cal, txt)
    print("patched", cal)
else:
    print("caldata script already patched")

# ------------------------------------------------------------ 4. 02_network
net = os.path.join(SRC, "target/linux/qualcommax/ipq50xx/base-files/etc/board.d/02_network")
txt = read(net)
new_block = (
    "\tcucc,vs010max)\n"
    "\t\t# eth0 is the SoC internal GE PHY wired to the leftmost jack\n"
    "\t\t# (silkscreen LAN3); rename it so all netdev names match the case.\n"
    "\t\tucidef_set_network_device_path \"lan3\" \"platform/soc@0/39c00000.ethernet\"\n"
    "\t\tucidef_set_interfaces_lan_wan \"lan1 lan2 lan3\" \"wan\"\n"
    "\t\t;;\n"
)
old_block = (
    "\tcucc,vs010max)\n"
    "\t\tucidef_set_interfaces_lan_wan \"lan1 lan2 lan3 eth0\" \"wan\"\n"
    "\t\t;;\n"
)
if old_block in txt:
    txt = txt.replace(old_block, new_block)
    write(net, txt)
    print("updated", net)
elif "cucc,vs010max" not in txt:
    anchor = "\tcase $board in\n"
    pos = txt.find(anchor)
    assert pos >= 0
    ins = pos + len(anchor)
    txt = txt[:ins] + new_block + txt[ins:]
    write(net, txt)
    print("patched", net)
else:
    print("02_network already patched (new layout)")

# ------------------------------------------------------------ 5. sysupgrade
plat = os.path.join(SRC, "target/linux/qualcommax/ipq50xx/base-files/lib/upgrade/platform.sh")
txt = read(plat)
if "cucc,vs010max" not in txt:
    anchor = "\tglinet,gl-b3000)\n"
    pos = txt.find(anchor)
    assert pos >= 0, "platform.sh anchor not found"
    block = (
        "\tcucc,vs010max)\n"
        "\t\tCI_UBIPART=\"rootfs\"\n"
        "\t\tremove_oem_ubi_volume ubi_rootfs\n"
        "\t\tremove_oem_ubi_volume bt_fw\n"
        "\t\tremove_oem_ubi_volume wifi_fw\n"
        "\t\tnand_do_upgrade \"$1\"\n"
        "\t\t;;\n"
    )
    txt = txt[:pos] + block + txt[pos:]
    write(plat, txt)
    print("patched", plat)
else:
    print("platform.sh already patched")

# ------------------------------------------- 5b. V1.0 port-name migration
# Existing installs have 'eth0' + phantom 'lan3' in /etc/config/network.
# Fix that up on first boot after sysupgrade (fresh installs are a no-op).
mig_src = os.path.join(ROOT, "files", "98-vs010max-ports")
mig_dst = os.path.join(SRC, "target/linux/qualcommax/ipq50xx/base-files/etc/uci-defaults/98-vs010max-ports")
os.makedirs(os.path.dirname(mig_dst), exist_ok=True)
shutil.copyfile(mig_src, mig_dst)
os.chmod(mig_dst, 0o755)
print("wrote", mig_dst)

# ------------------------------------------------- 6. vendor-style status LED
# Stock firmware drives the single bi-color panel LED through two gpio-leds
# (led-blink-pwr / led-blink-mesh) from userspace shell scripts:
#   ledcus    - sets timer trigger on/off/blink (power = green, wifi/mesh = red)
#   ledupdate - WAN up -> green steady, WAN down -> red steady
# We reuse the same scripts adapted to our LED names (green:power/green:wlan),
# keep no static `config led` in /etc/config/system (so /etc/init.d/led is a
# no-op, like stock), and trigger ledupdate from netifd hotplug + S99ledupdate.
bfiles = os.path.join(SRC, "target/linux/qualcommax/ipq50xx/base-files")
led_targets = [
    ("ledcus", "usr/bin/ledcus", 0o755),
    ("ledupdate", "usr/bin/ledupdate", 0o755),
    ("90-ledupdate", "etc/hotplug.d/iface/90-ledupdate", 0o755),
    ("ledupdate.init", "etc/init.d/ledupdate", 0o755),
    ("99-ledupdate", "etc/uci-defaults/99-ledupdate", 0o755),
]
for name, rel, mode in led_targets:
    dst = os.path.join(bfiles, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(os.path.join(ROOT, "files", "led", name), dst)
    os.chmod(dst, mode)
    print("wrote", dst)

# ------------------------------------------- 7. ath11k low-memory ring sizes
# 256MB RAM (IPQ5018 + QCN6122) OOMs with default DP rings; shrink them
# (same values as hzyitc's 911-ath11k-reduce-dma-buffer-to-save-memory.patch
#  and the upstream "smaller DP rings on low-memory systems" series).
patch_src = os.path.join(ROOT, "files", "ath11k-reduce-dma-buffer.patch")
patch_dst = os.path.join(SRC, "package/kernel/mac80211/patches/ath11k/955-ath11k-reduce-dma-buffer-save-memory.patch")
if not os.path.exists(patch_dst):
    copy(patch_src, patch_dst)
else:
    print("ath11k ring patch already present")

print("OK")
