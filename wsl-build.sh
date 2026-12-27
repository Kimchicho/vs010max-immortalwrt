#!/usr/bin/env bash
# Build ImmortalWrt initramfs for VS010 MAX inside WSL (Ubuntu).
# Usage:  bash /mnt/c/Users/sooyaaa/WorkBuddy/2026-12-27-18-08-47/build/wsl-build.sh
set -e

REPO="/mnt/c/Users/sooyaaa/WorkBuddy/2026-12-27-18-08-47/build"
# drop Windows PATH entries inherited via WSL interop (relative entries break find -execdir)
export PATH="/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
# building as root: GNU tar/configure refuses unless this is set
export FORCE_UNSAFE_CONFIGURE=1

# ensure GNU make >= 4 (u-boot v2026.10 Makefile uses 'undefine'; make 3.81 fails)
if /usr/bin/make --version 2>/dev/null | head -1 | grep -qE "GNU Make [45]\.|GNU Make [6-9]\."; then
  export PATH="/usr/bin:$PATH"
fi
echo "make: $(command -v make) $(make --version | head -1)"

# --- network check: try direct, then smaller MTU, then Windows host proxy on 10809 ---
net_ok() { curl -sI -m 8 "$@" https://github.com >/dev/null 2>&1; }
if ! net_ok; then
  echo "== direct github failed, trying MTU 1400 =="
  sudo ip link set dev eth0 mtu 1400 2>/dev/null || true
fi
if ! net_ok; then
  HOSTIP=$(ip route 2>/dev/null | awk '/^default/{print $3}')
  if [ -n "$HOSTIP" ] && curl -sI -m 8 -x "http://$HOSTIP:10809" https://github.com >/dev/null 2>&1; then
    export http_proxy="http://$HOSTIP:10809"
    export https_proxy="http://$HOSTIP:10809"
    echo "== using proxy http://$HOSTIP:10809 =="
  else
    echo "WARN: github not reachable (direct + proxy $HOSTIP:10809 both failed)"
  fi
else
  echo "== github reachable =="
fi
SRC="$HOME/vs010max-src"

echo "== deps =="
sudo apt-get -o DPkg::Lock::Timeout=300 update -qq
sudo apt-get -o DPkg::Lock::Timeout=300 install -y -qq build-essential binutils bzip2 curl file flex gawk gettext git \
  libncurses-dev libssl-dev libelf-dev python3 python3-pip rsync unzip zlib1g-dev \
  gcc-multilib g++-multilib lib32gcc-s1 lib32stdc++6 libc6-dev-i386 \
  autoconf automake libtool pkg-config patch diffutils cpio xz-utils zstd lzma lzop lz4 \
  time subversion device-tree-compiler ccache genisoimage libgmp3-dev libmpc-dev \
  libmpfr-dev libltdl-dev libpython3-dev swig perl

echo "== source =="
TARBALL="$HOME/immortalwrt-master.tar.gz"
if [ ! -f "$SRC/Makefile" ]; then
  if [ -f "$TARBALL" ]; then
    echo "extracting local tarball $TARBALL"
    mkdir -p "$SRC" && tar xzf "$TARBALL" -C "$SRC" --strip-components=1
  else
    git clone --depth 1 https://github.com/immortalwrt/immortalwrt.git "$SRC"
  fi
fi
cd "$SRC"

# no git metadata in extracted tarball -> REVISION would be "...~unknown", which apk rejects
[ -f "$SRC/version" ] || echo "r0-b84931d" > "$SRC/version"

echo "== apply =="
python3 "$REPO/scripts/apply.py" "$SRC"

echo "== feeds =="
if [ -f feeds/packages.index ] && [ -d feeds/luci ] && [ -f .config ]; then
  echo "feeds already present, skipping update"
else
  ./scripts/feeds update -a
  ./scripts/feeds install -a
fi

echo "== config =="
cat "$REPO/config.seed" > .config
make defconfig
grep -q "CONFIG_TARGET_qualcommax_ipq50xx_DEVICE_cucc_vs010max=y" .config || { echo "device not selected"; exit 1; }

echo "== build (-j$(nproc)) =="
make -j"$(nproc)" V=w

echo "== result =="
ls -lh bin/targets/qualcommax/ipq50xx/
echo "Done. Images are in $SRC/bin/targets/qualcommax/ipq50xx/"
echo "Windows path: \\\\wsl$\\$(grep -m1 '^NAME=' /etc/os-release | cut -d= -f2 | tr -d '\"')\\home\\$(whoami)\\vs010max-src\\bin\\targets\\qualcommax\\ipq50xx"
