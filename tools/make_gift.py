#!/usr/bin/env python3
"""Turn a Wonder Card into a gift pack (.udsp) for the PokeUDS Gift app on a Flipper Zero.

    python tools/make_gift.py usum "0667 USUM - Ultra Shiny Poipole (ENG).wc7full"
    python tools/make_gift.py --selftest

The gift protocol is PokeUDS's own code (upstream/); this only writes its beacons to a file. Gen 7 (sm, usum)
needs a signing key: own_key.json, made by patch_game.py --new-key; Gen 6 (xy, oras) needs no key. See GUIDE.md.
"""
from __future__ import annotations

import argparse
import json
import os
import struct
import sys
import unicodedata
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "upstream"))

from pokeuds.games.gen6 import delivery as gen6  # noqa: E402
from pokeuds.games.gen7 import delivery as gen7  # noqa: E402
from pokeuds.uds import beacon as bcn  # noqa: E402
from pokeuds.util import random_mac  # noqa: E402

# game: (delivery module, comm id, the full file's version bits, name)
GAMES = {
    "xy": (gen6, 0x00055D10, 1 | 2, "X/Y"),
    "oras": (gen6, 0x00055D10, 4 | 8, "OR/AS"),
    "sm": (gen7, 0x00164810, 1 | 2, "Sun/Moon"),
    "usum": (gen7, 0x00164810, 4 | 8, "US/UM"),
}
CARD_SIZE, FULL_SIZE = 264, 784
INTERVAL_US = 102_400      # a beacon every 100 TU, as a 3DS host
DWELL_US = 250_000         # PokeUDS's time on each fragment
MAX_FRAMES, MAX_MPDU = 64, 512
KINDS = {0: 1, 1: 2, 3: 3, 2: 4}   # the card's kind (Pokemon, item, BP, beans): the pack's (gift_pack.h)


class GiftError(Exception):
    pass


def full_from_card(card: bytes, game: str, versions: int = 0) -> bytes:
    """The 784-byte file a distributor sends, from a bare .wc6/.wc7 (docs/mystery_gift.md, "The full file")."""
    full = bytearray(0x208) + card
    full[0] = versions or GAMES[game][2]
    title = card[2:2 + 0x4A].decode("utf-16-le", "ignore").split("\0")[0]
    text = f"{title}\nwill be given to you as a gift!".encode("utf-16-le")
    full[4:4 + len(text)] = text
    full[0x200] = 1 if game in ("sm", "usum") and card[0x52] & 4 else 0
    full[0x205] = 0x46 if game in ("xy", "oras") else 0
    full[0x206:0x208] = b"\x46\x46"
    struct.pack_into("<H", full, 0x202, gen7.crc16_ccitt(bytes(full)))
    return bytes(full)


def load_full(path: Path, game: str) -> bytes:
    data = path.read_bytes()
    generation = "6" if GAMES[game][0] is gen6 else "7"
    if generation != ("6" if ".wc6" in path.suffix.lower() else "7"):
        raise GiftError(f"{path.name} is not a Gen {generation} card, which {GAMES[game][3]} needs")
    if len(data) == CARD_SIZE:
        data = full_from_card(data, game)
    if len(data) != FULL_SIZE:
        raise GiftError(f"{path.name} is {len(data)} bytes; a card is {CARD_SIZE} and a full file {FULL_SIZE}")
    blank = data[:0x202] + b"\0\0" + data[0x204:]
    if struct.unpack_from("<H", data, 0x202)[0] != gen7.crc16_ccitt(blank):
        raise GiftError(f"{path.name} is damaged (its checksum is wrong)")
    if not data[0] & GAMES[game][2]:
        raise GiftError(f"this card is not for {GAMES[game][3]} (its version bits are {data[0]})")
    return data


def beacons(fragments: list[bytes], comm_id: int, module, mac: bytes | None = None) -> list[bytes]:
    """One beacon frame per fragment, all of one network, as PokeUDS's Station.host builds them."""
    host = bcn.NodeInfo.named("PokeUDS", int.from_bytes(os.urandom(7), "big"), 1)
    nodes = [host] + [bcn.NodeInfo() for _ in range(module.MAX_NODES - 1)]
    info = bcn.NetworkInfo(host_mac=mac or random_mac(), channel=module.CHANNEL, wlan_comm_id=comm_id,
                           id=module.NETWORK_ID8, network_id=int.from_bytes(os.urandom(4), "big") or 1,
                           total_nodes=1, max_nodes=module.MAX_NODES)
    frames = []
    for fragment in fragments:
        info.application_data = fragment
        frames.append(bcn.beacon_frame(info, nodes))
    return frames


def ascii_field(text: str, size: int) -> bytes:
    plain = unicodedata.normalize("NFKD", text).encode("ascii", "ignore")
    return plain[:size].ljust(size, b"\0")


def pack(frames: list[bytes], channel: int, title: str, game: str, kind: int = 0, where: str = "",
         species: int = 0, card: int = 0) -> bytes:
    if not 1 <= len(frames) <= MAX_FRAMES or max(map(len, frames)) > MAX_MPDU:
        raise GiftError("the gift is too large for the board")
    out = b"UDSP" + bytes([2, channel, len(frames), kind]) + struct.pack("<II", INTERVAL_US, DWELL_US)
    out += ascii_field(title, 32) + ascii_field(game, 16) + ascii_field(where, 32)
    out += struct.pack("<HH12x", species, card)
    out += b"".join(struct.pack("<H", len(f)) + f for f in frames)
    return out + struct.pack("<I", zlib.crc32(out))


def use_own_key(path: Path) -> bool:
    """Sign with the key pair patch_game.py made; only a game with its code.ips accepts the result."""
    if not path.is_file():
        return False
    own = json.loads(path.read_text())
    n = int(own["n"], 16)
    gen7.PUBLIC_KEY = gen7.PUBLIC_KEY.replace(gen7.RSA_N.to_bytes(96, "big"), n.to_bytes(96, "big"))
    gen7.RSA_N, gen7.RSA_D = n, int(own["d"], 16)
    return True


def make(game: str, card: Path, key: Path | None = None, title: str | None = None, label: str = "",
         where: str = "", full: bytes | None = None) -> bytes:
    module, comm_id, _, name = GAMES[game]
    full = full or load_full(card, game)
    if module is gen7:
        if key or not use_own_key(ROOT / "own_key.json"):
            for path in [key] if key else [card.parent / "rsa_d_key.txt", ROOT / "rsa_d_key.txt"]:
                if gen7.use_key_file(path):
                    break
        if gen7.RSA_D is None:
            raise GiftError("Sun/Moon and USUM only accept signed gifts, and there is no signing "
                            "key. Make one with tools/patch_game.py --new-key. See GUIDE.md, \"The signing key\".")
    fragments, kind = module.fragments(full), full[0x208 + 0x51]
    if module is gen7 and gen7.reassemble([gen7.parse(f) for f in fragments]) != full:
        raise GiftError("the signed gift does not read back")
    return pack(beacons(fragments, comm_id, module), module.CHANNEL, title or card.stem,
                f"{name} {label}".strip(), KINDS.get(kind, 0), where,
                struct.unpack_from("<H", full, 0x208 + 0x82)[0] if kind == 0 else 0, struct.unpack_from("<H", full, 0x208)[0])


def selftest() -> bytes:
    """A pack no game accepts, for checking the Flipper, the board and its radio."""
    parts = [bytes([i]) * 200 for i in range(3)]
    return pack(beacons(parts, 0x00164810, gen7), gen7.CHANNEL, "Radio test (not a gift)", "test")


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("game", nargs="?", choices=GAMES)
    p.add_argument("card", nargs="?", type=Path, help=".wc7full/.wc7 (sm, usum) or .wc6full/.wc6 (xy, oras)")
    p.add_argument("--key", type=Path, help="rsa_d_key.txt (default: beside the card, or in the project folder)")
    p.add_argument("--title", help="the name shown on the Flipper")
    p.add_argument("--out", type=Path, help="default: packs/<card name>.udsp")
    p.add_argument("--selftest", action="store_true", help="write packs/radio_test.udsp instead")
    args = p.parse_args()
    if not args.selftest and not args.card:
        p.error("give a game and a card, or --selftest")
    try:
        data = selftest() if args.selftest else make(args.game, args.card, args.key, args.title)
    except (GiftError, OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    out = args.out or ROOT / "packs" / ("radio_test.udsp" if args.selftest else args.card.stem + ".udsp")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    print(f"{out} ({data[6]} beacons). Copy it to SD card/apps_data/pokeuds_gift/ on the Flipper.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
