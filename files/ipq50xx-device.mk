
define Device/cucc_vs010max
	$(call Device/FitImageLzma)
	$(call Device/UbiFit)
	DEVICE_VENDOR := China Unicom
	DEVICE_MODEL := VS010MAX
	DEVICE_DTS := ipq5018-cucc-vs010max
	DEVICE_DTS_CONFIG := config@mp03.3
	SOC := ipq5018
	BLOCKSIZE := 128k
	PAGESIZE := 2048
	IMAGE_SIZE := 59392k
	NAND_SIZE := 128m
	DEVICE_PACKAGES := ath11k-firmware-ipq5018-qcn6122 \
		ipq-wifi-cucc_vs010max
endef
TARGET_DEVICES += cucc_vs010max
