# vs010max-immortalwrt

ImmortalWrt (qualcommax/ipq50xx) port for China Unicom VS010 MAX
(IPQ5018 + QCN6122, 128MB W25N01GW SPI-NAND, 256MB RAM).

## Layout

- `files/ipq5018-cucc-vs010max.dts` - device tree (based on `ipq5018-mr3000d-ci.dts`)
- `files/ipq50xx-device.mk` - appended to `target/linux/qualcommax/image/ipq50xx.mk`
- `files/board-cucc_vs010max.{ipq5018,qcn6122}` - ath11k board-2 files built from the stock BDFs (`bdwlan.b24` / `qcn6122/bdwlan.b60`, byte 0x45C cleared)
- `files/ath11k-reduce-dma-buffer.patch` - shrinks ath11k DP rings (fixes OOM on 256MB RAM)
- `files/led/` - vendor-style status LED logic (`ledcus` / `ledupdate`): WAN down = red steady, WAN up = green steady
- `files/98-vs010max-ports` - uci-defaults migration for the V1.0 port naming (keeps sysupgrade from old installs working)
- `scripts/apply.py` - applies everything to an ImmortalWrt source tree
- `.github/workflows/build.yml` - builds on tag push (`v*`) and publishes a GitHub Release named after the tag

## Hardware notes

- Console: `ttyMSM0` (GPIO20/21), 115200
- LEDs: single bi-color panel LED driven by GPIO23 (power/green) and GPIO28 (wlan/red), active low
- Buttons: reset GPIO27, WPS GPIO38
- Ports (silkscreen order, left to right): LAN3 = `lan3` (SoC internal PHY, formerly eth0), LAN2 = `lan2` (qca8k phy3), LAN1 = `lan1` (qca8k phy2), WAN = `wan` (qca8k phy1)
- `rootfs` / `rootfs_1` A/B layout; stock firmware stays in `rootfs_1`
- Sysupgrade: `cucc,vs010max` case sets `CI_UBIPART=rootfs`, drops OEM volumes, `nand_do_upgrade`
