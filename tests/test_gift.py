"""The whole path without radios: card -> pack -> the app's link code -> the board's sender -> beacons, read back
with PokeUDS's parser. The Gen 7 signing key here is a made-up one, so this cannot show a real game accepts it."""
import struct
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import make_gift as mg  # noqa: E402
from pokeuds.uds import beacon as bcn, dot11  # noqa: E402


@pytest.fixture(scope="session")
def link(tmp_path_factory):
    exe = tmp_path_factory.mktemp("bin") / "host_link"
    app, board = ROOT / "flipper_app", ROOT / "board_firmware/main"
    subprocess.run(["gcc", "-Wall", "-Wextra", "-Werror", "-g", "-fsanitize=undefined", "-fsanitize-undefined-trap-on-error", "-o", exe,
                    ROOT / "tests/host_link.c", app / "link_proto.c", app / "gift_pack.c", board / "gift_sender.c",
                    f"-I{app}"], check=True)
    return exe


@pytest.fixture
def test_key(monkeypatch):
    # 768-bit keys are below what the library makes, so build one from primes.
    from Crypto.Util.number import getPrime
    while True:
        p, q = getPrime(384), getPrime(384)
        n = p * q
        if n.bit_length() == 768 and (p - 1) * (q - 1) % 65537:
            break
    monkeypatch.setattr(mg.gen7, "RSA_N", n)
    monkeypatch.setattr(mg.gen7, "RSA_E", 65537)
    monkeypatch.setattr(mg.gen7, "RSA_D", pow(65537, -1, (p - 1) * (q - 1)))


def card(tmp_path, suffix):
    data = bytearray((i * 37 ^ i >> 3) & 0xFF for i in range(264))
    data[0:2] = struct.pack("<H", 667)
    data[2:0x4C] = "Test Poipole".encode("utf-16-le").ljust(0x4A, b"\0")
    path = tmp_path / f"card{suffix}"
    path.write_bytes(data)
    return path


def on_air(link, tmp_path, data):
    pack = tmp_path / "gift.udsp"
    pack.write_bytes(data)
    out = subprocess.run([link, pack], check=True, capture_output=True, text=True).stdout
    return [(int(t), bytes.fromhex(h)) for t, h in (line.split() for line in out.splitlines())]


@pytest.mark.parametrize("game,suffix,comm", [("usum", ".wc7", 0x164810), ("sm", ".wc7", 0x164810),
                                              ("oras", ".wc6", 0x55D10)])
def test_a_console_scanning_hears_the_gift(link, tmp_path, test_key, game, suffix, comm):
    path = card(tmp_path, suffix)
    module = mg.GAMES[game][0]
    heard = {}
    sent = on_air(link, tmp_path, mg.make(game, path))
    for n, (t, frame) in enumerate(sent):
        b = bcn.parse_beacon(dot11.parse(frame), 11)
        assert b.sha1_valid and b.nodes and b.nodes[0].name == "PokeUDS"
        assert (b.info.wlan_comm_id, b.info.id, b.info.max_nodes, b.channel) == (comm, 2, 2, 11)
        assert frame[24:32] == struct.pack("<Q", t) and struct.unpack_from("<H", frame, 22)[0] == n << 4
        part = module.parse(b.info.application_data)
        heard[part.index] = part
    full = module.reassemble(list(heard.values()))
    assert full == mg.load_full(path, game)
    assert full[0x208:] == path.read_bytes() and full[0] == mg.GAMES[game][2]


def test_no_key_is_a_clear_error(tmp_path, monkeypatch):
    monkeypatch.setattr(mg.gen7, "RSA_D", None)
    monkeypatch.setattr(mg, "ROOT", tmp_path)
    with pytest.raises(mg.GiftError, match="no signing key"):
        mg.make("usum", card(tmp_path, ".wc7"))


def test_wrong_game_and_damage_are_refused(tmp_path):
    full = bytearray(mg.full_from_card(card(tmp_path, ".wc7").read_bytes(), "sm"))
    path = tmp_path / "x.wc7full"
    path.write_bytes(full)
    with pytest.raises(mg.GiftError, match="not for US/UM"):
        mg.load_full(path, "usum")
    full[0x300] ^= 1
    path.write_bytes(full)
    with pytest.raises(mg.GiftError, match="damaged"):
        mg.load_full(path, "sm")
    with pytest.raises(mg.GiftError, match="not a Gen 6"):
        mg.load_full(path, "xy")


def test_selftest_pack(link, tmp_path):
    assert len(on_air(link, tmp_path, mg.selftest())) > 10


def test_a_patched_game_accepts_our_own_key(tmp_path, monkeypatch):
    import patch_game as pg
    g = mg.gen7
    for name in ("RSA_N", "RSA_D", "PUBLIC_KEY"):
        monkeypatch.setattr(g, name, getattr(g, name))
    monkeypatch.setattr(mg, "ROOT", tmp_path)
    assert pg.MODULUS in g.PUBLIC_KEY
    code = bytearray(b"\x11" * 5000 + g.PUBLIC_KEY + b"\x22" * 5000)
    own = pg.own_key(tmp_path / "own_key.json")
    patch = pg.ips(pg.find_key(bytes(code)), int(own["n"], 16).to_bytes(96, "big"))
    at, size = int.from_bytes(patch[5:8], "big"), int.from_bytes(patch[8:10], "big")
    code[at:at + size] = patch[10:10 + size]
    assert patch[10 + size:] == b"EOF" and not pg.find_key(bytes(code))
    original = g.RSA_N, g.PUBLIC_KEY
    pack = mg.make("usum", card(tmp_path, ".wc7"))
    # The signed stream, read as the patched game reads it, then as an unpatched one does.
    full = mg.load_full(tmp_path / "card.wc7", "usum")
    signed = g.message(full)[8:]
    g.PUBLIC_KEY = bytes(code[5000:5000 + len(g.PUBLIC_KEY)])
    assert pack and g.lz10_decompress(g.opssr_verify(signed)) == full
    g.RSA_N, g.PUBLIC_KEY = original
    assert g.opssr_verify(signed) is None


def test_the_pack_header_carries_the_dex_entry():
    data = mg.pack([bytes(40)], 11, "Shiny Poipole", "US/UM English", 2, "GameStop", 803, 667)
    assert data[4] == 2 and data[0x40:0x60].rstrip(b"\0") == b"GameStop"
    assert struct.unpack_from("<HH", data, 0x60) == (803, 667) and data[0x70:0x72] == struct.pack("<H", 40)


def test_every_way_fits_the_app():
    import distributions as d
    ways = list(d.WAYS.values()) + [w for table in d.BY_LANGUAGE.values() for w in table.values()]
    assert all(len(category) < 32 and len(where) <= 32 and where.isascii() for category, where in ways)
    assert d.way(667, "ENG") == ("Store Distribution", "GameStop") and d.way(654, "GER")[0] == "Online Distribution"


def test_the_patch_tool_knows_each_game(tmp_path, monkeypatch, capsys):
    import patch_game as pg
    assert pg.game_of(Path("0004000E001B5000.code")) == "us" and pg.game_of(Path("0004000000175e00.dec.code")) == "moon"
    assert pg.game_of(Path("code.bin")) is None
    monkeypatch.setattr(pg, "ROOT", tmp_path)
    shared = tmp_path / "shared_key.txt"
    shared.write_text("ab" * 96)
    own = tmp_path / "own_key.json"
    monkeypatch.setattr(pg.public_key, "__defaults__", (False, own, shared))
    dump = tmp_path / "0004000E00164800.code"
    dump.write_bytes(bytes(5000) + pg.MODULUS + bytes(50))
    monkeypatch.setattr(sys, "argv", ["patch_game.py", str(dump)])
    assert pg.main() == 0 and (tmp_path / "dist/luma/titles/0004000000164800/code.ips").is_file()
    assert (tmp_path / "dist/luma/titles/0004000000164800/code.ips").read_bytes()[10:106] == b"\xab" * 96
    assert not own.exists() and pg.public_key(True) != b"\xab" * 96 and own.exists()   # only --new-key makes one
    monkeypatch.setattr(sys, "argv", ["patch_game.py", str(dump), "--game", "us"])
    with pytest.raises(SystemExit):
        pg.main()


def test_every_oras_way_fits_the_app():
    import distributions6 as d
    ways = [*d.WAYS.values(), *d.BY_NAME.values(), *(w for table in d.BY_LANGUAGE.values() for w in table.values())]
    assert all(len(category) < 32 and len(where) <= 32 and where.isascii() for category, where in ways)
    assert d.way(553, "ENG", "0553 XYORAS - Mac Hoopa (ENG)")[1].startswith("McDonald's")
    assert d.way(553, "ENG", "0553 XYORAS - Harry Hoopa (ENG)")[1] == "Stores in Europe"


def test_repeats_are_the_same_gift_only_for_gen_6():
    import make_all as a
    first = bytes(264)
    later = bytes([1]) + bytes(0x4B) + bytes([9]) + bytes(0x1B) + bytes([7]) + bytes(264 - 0x69)
    assert len(later) == 264
    assert a.same_gift("oras", first, "x") == a.same_gift("oras", later, "x") != a.same_gift("oras", later, "y")
    assert a.same_gift("sm", first, "x") != a.same_gift("sm", later, "x")


def test_a_bare_card_can_be_for_one_version(tmp_path):
    bare = bytes(264)
    assert mg.full_from_card(bare, "xy", 1)[0] == 1 and mg.full_from_card(bare, "xy")[0] == 3
