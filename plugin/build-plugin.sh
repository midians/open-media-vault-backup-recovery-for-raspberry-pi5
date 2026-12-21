#!/bin/bash
# Build the openmediavault plugin package from this repository into dist/.
# Needs only dpkg-deb, so it runs on any Debian, Ubuntu or Raspberry Pi OS computer. No root needed.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
name=openmediavault-raspi5-whole-disk-backup-and-recovery-tool
version=$(sed -n 's/^Version: //p' "$name/DEBIAN/control")
stage=$(mktemp -d); trap 'rm -rf -- "${stage:?}"' EXIT

cp -r "$name/." "$stage/"
install -d "$stage/usr/sbin" "$stage/usr/share/doc/$name"
install -m 755 ../tools/raspi5-omv-image ../tools/raspi5-omv-health "$stage/usr/sbin/"
install -m 644 ../LICENSE "$stage/usr/share/doc/$name/copyright"
find "$stage" -type d -exec chmod 755 {} +
find "$stage" -type f -exec chmod 644 {} +
chmod 755 "$stage"/usr/sbin/* "$stage/DEBIAN/postinst" "$stage/DEBIAN/postrm"

mkdir -p ../dist
dpkg-deb --root-owner-group -Zxz --build "$stage" "../dist/${name}_${version}_all.deb"
cd ../dist && sha256sum "${name}_${version}_all.deb" > SHA256SUMS && cat SHA256SUMS
