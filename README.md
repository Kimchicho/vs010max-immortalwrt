# vs010max-immortalwrt

ImmortalWrt (qualcommax/ipq50xx) port for China Unicom VS010 MAX (IPQ5018 + QCN6122, 128MB W25N01GW SPI-NAND).

- `files/ipq5018-cucc-vs010max.dts` - device tree (based on ipq5018-mr3000d-ci.dts)
- `files/ipq50xx-device.mk` - appended to target/linux/qualcommax/image/ipq50xx.mk
- `scripts/apply.py` - applies the files to an ImmortalWrt tree
- `.github/workflows/build.yml` - builds initramfs image and publishes a release
