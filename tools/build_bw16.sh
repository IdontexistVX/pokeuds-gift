#!/bin/sh
# Builds dist/pokeuds_gift_board_bw16.bin (a whole flash image, for address 0) from board_firmware_bw16/.
# Needs arduino-cli with Realtek's "realtek:AmebaD" boards, 3.1.9:
#   arduino-cli config add board_manager.additional_urls https://github.com/ambiot/ambd_arduino/raw/master/Arduino_package/package_realtek_amebad_index.json
#   arduino-cli core update-index && arduino-cli core install realtek:AmebaD@3.1.9
# ARDUINO_CLI can name the program and its options.
set -eu
root=$(cd "$(dirname "$0")/.." && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
sketch=$work/pokeuds_gift_bw16
mkdir "$sketch"
cp "$root"/board_firmware_bw16/*.ino "$root"/board_firmware/main/gift_sender.[ch] "$root"/flipper_app/link_proto.[ch] "$sketch"
cli=${ARDUINO_CLI:-arduino-cli}
$cli compile --fqbn realtek:AmebaD:Ai-Thinker_BW16 --warnings default --build-path "$work/build" "$sketch"
tools=$($cli config get directories.data)/packages/realtek/tools/ameba_d_tools/1.1.3
mkdir -p "$root/dist"
python3 - "$tools" "$work/build/km0_km4_image2.bin" "$root/dist/pokeuds_gift_board_bw16.bin" <<'PY'
import sys
from pathlib import Path
tools, app, out = map(Path, sys.argv[1:])
parts = [(0, next(tools.rglob("km0_boot_all.bin"))), (0x4000, next(tools.rglob("km4_boot_all.bin"))), (0x6000, app)]
image = b""
for at, path in parts:
    data = path.read_bytes()
    assert len(image) <= at, f"{path.name} does not fit"
    image = image.ljust(at, b"\xff") + data
    print(f"0x{at:06x} {len(data):7} {path.name}")
assert len(image) <= 0x200000
out.write_bytes(image)
print(f"wrote {out} ({len(image)} bytes)")
PY
