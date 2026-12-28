#!/usr/bin/env python3
"""Make a pack of every event card the Generation VI and VII games can receive, as the Flipper app browses them:
packs/Ultra Sun/English/Store Distribution/Ultra Shiny Poipole 0667.udsp

    python tools/make_all.py            (cards from gallery/, a clone of projectpokemon/EventsGallery)
"""
import argparse
import re
import sys
import unicodedata
from pathlib import Path

import make_gift as mg
from distributions import NOTES, way
from distributions6 import NOTES as NOTES6, way as way6

LANGUAGES = {"ENG": "English", "FRE": "French", "GER": "German", "ITA": "Italian", "SPA": "Spanish",
             "JPN": "Japanese", "KOR": "Korean"}
CARDS = mg.ROOT / "gallery/Released/Gen 7/3DS/Wondercards"
CARDS6 = mg.ROOT / "gallery/Released/Gen 6/Wondercards"
# game: (name, its bit in the full file, make_gift.py's game)
GAME = {"x": ("X", 1, "xy"), "y": ("Y", 2, "xy"), "or": ("Omega Ruby", 8, "oras"), "as": ("Alpha Sapphire", 4, "oras"),
        "sun": ("Sun", 1, "sm"), "moon": ("Moon", 2, "sm"), "us": ("Ultra Sun", 4, "usum"), "um": ("Ultra Moon", 8, "usum")}

GEN6 = ("xy", "oras")
TAGS = {"X": 1, "Y": 2, "XY": 3, "AS": 4, "OR": 8, "ORAS": 12, "XYORAS": 15}    # a .wc6's games, by its name

TYPOS = {" (with ribbon)": "", " with Char": " + Char", " and Char": " + Char", "Vaporean": "Vaporeon", "PGLD": "PGL D", "Gescheck": "Geschenk", "Masterball": "Master Ball",
         "(GF) Mew (20th anniversary bundle)": "Mew (20th anniversary)"}


def name_of(stem: str) -> str:
    """'0667 USUM - Ultra Shiny Poipole (ENG)' -> 'Ultra Shiny Poipole'. The Flipper draws ASCII only, so a trainer's
    Japanese or Korean name is dropped; the Pokemon's is in English."""
    text = re.sub(r"^\S+[\s-]+[A-Z]+\s*-\s*", "", stem)
    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"\s*\([A-Z]{3}\)(?: \([PC]\))?", "", text).replace("&", "+").replace("\u2606", " Star")
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = " ".join(re.sub(r"[^A-Za-z0-9 .,'()+-]", " ", text).split())
    text = re.sub(r"^(Item|\(Trainer\)|P(?= [A-Z])|tv(?: \(\d+\))?|\d+(?= Shiny)) ", "", text)   # the icon says item; (Trainer) is the
    text = re.sub(r"\((\d{4})\) Poke Ball Vivillon", r"Vivillon (ID \1)", text)
    for wrong, right in TYPOS.items():                                             # player's own name; the rest is left
        text = text.replace(wrong, right)                                          # of a trainer's
    return text


def fit(name: str, note: str, size: int = 32) -> str:
    """The name the Flipper shows: at most 32 characters, so a long list of items becomes 'Sceptilite + 4 more'."""
    note = f" ({note})" if note else ""
    if len(name + note) > size:
        first, *rest = name.split(" + ")
        name = first + (f" + {len(rest)} more" if len(rest) > 1 else "")
        if len(rest) == 1 and rest[0].endswith(" Z") and len(name + note) + 4 <= size:
            name += " + Z"   # its Z-Crystal
    return name[:size - len(note)].strip() + note


def cards(game: str, code: str) -> list[tuple[Path, bytes]]:
    """A game's cards in a language, as full files. Many Generation VI cards are known only without the full file."""
    _, bit, kind = GAME[game]
    folder, found = (CARDS6 if kind in GEN6 else CARDS) / code, []
    for path in sorted(folder.glob("*.wc?full")):
        data = path.read_bytes()
        if data[0] & bit:
            found.append((path, data))
    if kind in GEN6:
        for path in sorted(folder.glob("*.wc6")):
            versions = TAGS[re.match(r"\d+ ([A-Z]+)", path.stem)[1]]
            if versions & bit and not path.with_suffix(".wc6full").exists():
                found.append((path, mg.full_from_card(path.read_bytes(), kind, versions)))
    return sorted(card for card in found if "Simulated" not in card[0].stem)    # those were trades, not gifts


def same_gift(kind: str, card: bytes, where: str) -> tuple:
    """Equal for cards that give the same thing: without the redeem limit and, for Generation VI, whose gifts were often
    repeated weekly at one place, the card's number and date and the trainer ID made from it."""
    if kind in GEN6:
        return where, card[2:0x4C], card[0x50:0x52], card[0x53:0x68], card[0x6C:]
    return card[:0x52], card[0x53:]


def make_game(game: str) -> None:
    title, _, kind = GAME[game]
    for code, language in LANGUAGES.items():
        folder = mg.ROOT / "packs" / title / language
        for old in folder.glob("*/*.udsp"):
            old.unlink()
        made, seen = 0, set()
        for card, data in cards(game, code):
            number = int(card.stem.split()[0])
            category, where = way6(number, code, card.stem) if kind in GEN6 else way(number, code)
            gift = same_gift(kind, data[0x208:], where)
            if gift in seen:       # the gallery has some cards twice
                continue
            seen.add(gift)
            name = fit(name_of(card.stem), (NOTES6 if kind in GEN6 else NOTES).get(number, ""))
            (folder / category).mkdir(parents=True, exist_ok=True)
            out = folder / category / f"{name} {number:04d}.udsp"
            n = 2
            while out.exists():
                out = folder / category / f"{name} {number:04d}-{n}.udsp"
                n += 1
            try:
                out.write_bytes(mg.make(kind, card, title=name, label=language, where=where, full=data))
                made += 1
            except (mg.GiftError, ValueError) as exc:
                print(f"skipped {card.name}: {exc}", file=sys.stderr)
        print(f"{title}, {language}: {made}")


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--game", choices=GAME, action="append", help="only this game (default: all eight)")
    for game in p.parse_args().game or GAME:
        make_game(game)
    return 0


if __name__ == "__main__":
    sys.exit(main())
