#!/bin/sh
set -eu

release=https://github.com/arm/Optimized-Runtimes/releases/download/yolo26-raspberry-pi-5-v0.2.0
runtime=libarm-yolo26n1_0.2.0-1_arm64.deb
binding=python3-arm-yolo26n_0.2.0-1_arm64.deb
model=arm-yolo26n-model_0.2.0-1_all.deb

sudo apt-get update

tmpdir=$(mktemp -d /tmp/arm-yolo26n.XXXXXXXXXX)
trap 'rm -rf -- "$tmpdir"' EXIT
trap 'exit 1' HUP INT TERM
cd "$tmpdir"

umask 022
curl -fsSLO "$release/SHA256SUMS-debian"
for package in "$runtime" "$binding" "$model"; do
    curl -fsSLO "$release/$package"
    checksum=$(sha256sum "./$package")
    if ! grep -Fxq "$checksum" SHA256SUMS-debian; then
        echo "Checksum verification failed for $package" >&2
        exit 1
    fi
done

# Let APT's _apt user read the packages in the temporary directory.
chmod 711 .
sudo apt-get install --no-remove "./$runtime" "./$binding" "./$model" \
    python3-picamera2 python3-opencv python3-pyqt5 python3-opengl
