#!/usr/bin/env python3
"""Make a Luma3DS patch that has your own copy of a Gen 7 game accept this project's gifts.

    python tools/patch_game.py 0004000E001B5000.code

The file is the game's decompressed code, dumped from your console with GodMode9, whose name for it tells the game
(or say --game). Each game needs its own patch; all of them get the same key. This finds the public key gifts are
checked with and writes code.ips, which puts the project's public key (shared_key.txt) there, so the game takes the
gifts in the project's releases, from anybody's Flipper. No Nintendo private key is involved.

To sign gifts yourself, --new-key makes a key pair of your own (own_key.json, once) and uses that from then on. Such a
game takes only your gifts, not the shared ones.
"""
import argparse
import json
import math
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "upstream"))

from Crypto.Util.number import getPrime  # noqa: E402
from pokeuds.games.gen7 import keys  # noqa: E402

TITLES = {"sun": "0004000000164800", "moon": "0004000000175E00", "us": "00040000001B5000", "um": "00040000001B5100"}
OWN_KEY = ROOT / "own_key.json"
SHARED_KEY = ROOT / "shared_key.txt"    # the public half only
MODULUS = keys.RSA_N.to_bytes(96, "big")


def game_of(path: Path) -> str | None:
    """The game in GodMode9's file name; an update's title ID is 0004000E and the same ending."""
    name = path.name.upper()
    return next((g for g, title in TITLES.items() if title in name or "0004000E" + title[8:] in name), None)


def new_key() -> dict:
    while True:
        p, q = getPrime(384), getPrime(384)
        phi = (p - 1) * (q - 1)
        if p != q and (p * q).bit_length() == 768 and math.gcd(keys.RSA_E, phi) == 1:
            return {"n": f"{p * q:x}", "d": f"{pow(keys.RSA_E, -1, phi):x}"}


def own_key(path: Path = OWN_KEY) -> dict:
    if not path.exists():
        with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as f:
            json.dump(new_key(), f)
    return json.loads(path.read_text())


def public_key(new: bool = False, own: Path = OWN_KEY, shared: Path = SHARED_KEY) -> bytes:
    """What the patch puts in the game: your own key if you have one or ask for one, else the shared one."""
    n = own_key(own)["n"] if new or own.exists() else shared.read_text()
    return int(n, 16).to_bytes(96, "big")


def find_key(code: bytes) -> list[int]:
    found, at = [], code.find(MODULUS)
    while at >= 0:
        found.append(at)
        at = code.find(MODULUS, at + 1)
    return found


def ips(offsets: list[int], data: bytes) -> bytes:
    out = b"PATCH"
    for at in offsets:
        if at == 0x454F46 or at + len(data) > 0xFFFFFF:      # "EOF", or past what IPS can address
            raise ValueError(f"an IPS patch cannot start at 0x{at:X}")
        out += at.to_bytes(3, "big") + len(data).to_bytes(2, "big") + data
    return out + b"EOF"


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("code", type=Path)
    p.add_argument("--game", choices=TITLES)
    p.add_argument("--new-key", action="store_true", help="use a key pair of your own (see above)")
    args = p.parse_args()
    named = game_of(args.code)
    if args.game and named and args.game != named:
        p.error(f"{args.code.name} is the code of --game {named}")
    game = args.game or named
    if not game:
        p.error("the file name does not tell the game: add --game " + ", ".join(TITLES))
    if "0004000E" not in args.code.name.upper():
        print("Note: if this game has an update installed, use the update's code (0004000E...), not the game's.")
    code = args.code.read_bytes()
    offsets = find_key(code)
    if not offsets:
        print("The gift key is not in this file. Either the code is still compressed or encrypted, or the game keeps "
              "the key in another module. Nothing was written.", file=sys.stderr)
        return 1
    patch = ips(offsets, public_key(args.new_key))
    out = ROOT / "dist" / "luma" / "titles" / TITLES[game] / "code.ips"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(patch)
    print(f"key found at {', '.join(hex(o) for o in offsets)}\nwrote {out}\nCopy dist/luma onto the 3DS's SD card.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
