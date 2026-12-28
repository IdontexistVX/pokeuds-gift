#!/usr/bin/env python3
"""Make a pack of every event card the Gen 7 games can receive, as the Flipper app browses them:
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

LANGUAGES = {"ENG": "English", "FRE": "French", "GER": "German", "ITA": "Italian", "SPA": "Spanish",
             "JPN": "Japanese", "KOR": "Korean"}
CARDS = mg.ROOT / "gallery/Released/Gen 7/3DS/Wondercards"
# game: (name, its bit in the full file, make_gift.py's game)
GAME = {"sun": ("Sun", 1, "sm"), "moon": ("Moon", 2, "sm"), "us": ("Ultra Sun", 4, "usum"), "um": ("Ultra Moon", 8, "usum")}


def name_of(stem: str) -> str:
    """'0667 USUM - Ultra Shiny Poipole (ENG)' -> 'Ultra Shiny Poipole'. The Flipper draws ASCII only, so a trainer's
    Japanese or Korean name is dropped; the Pokemon's is in English."""
    text = re.sub(r"^\S+[\s-]+[A-Z]+\s+-\s*", "", stem)
    text = re.sub(r"\s*\([A-Z]{3}\)$", "", text).replace("&", "+").replace("\u2606", " Star")
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = " ".join(re.sub(r"[^A-Za-z0-9 .,'()+-]", " ", text).split())
    return re.sub(r"^(Item|\(Trainer\)) ", "", text)   # the icon says item; (Trainer) is the player's own name


def fit(name: str, note: str, size: int = 32) -> str:
    """The name the Flipper shows: at most 32 characters, so a long list of items becomes 'Sceptilite + 4 more'."""
    note = f" ({note})" if note else ""
    if len(name + note) > size:
        first, *rest = name.split(" + ")
        name = first + (f" + {len(rest)} more" if len(rest) > 1 else "")
        if len(rest) == 1 and rest[0].endswith(" Z") and len(name + note) + 4 <= size:
            name += " + Z"   # its Z-Crystal
    return name[:size - len(note)].strip() + note


def make_game(game: str) -> None:
    title, bit, kind = GAME[game]
    for code, language in LANGUAGES.items():
        folder = mg.ROOT / "packs" / title / language
        for old in folder.glob("*/*.udsp"):
            old.unlink()
        made, seen = 0, set()
        for card in sorted((CARDS / code).glob("*.wc7full")):
            data = card.read_bytes()
            gift = data[0x208:0x25A] + data[0x25B:]     # without the redeem limit, some cards' only difference
            if not data[0] & bit or gift in seen:       # the gallery has some cards twice
                continue
            seen.add(gift)
            number = int(card.stem.split()[0])
            name = fit(name_of(card.stem), NOTES.get(number, ""))
            category, where = way(number, code)
            (folder / category).mkdir(parents=True, exist_ok=True)
            out = folder / category / f"{name} {number:04d}.udsp"
            n = 2
            while out.exists():
                out = folder / category / f"{name} {number:04d}-{n}.udsp"
                n += 1
            try:
                out.write_bytes(mg.make(kind, card, title=name, label=language, where=where))
                made += 1
            except (mg.GiftError, ValueError) as exc:
                print(f"skipped {card.name}: {exc}", file=sys.stderr)
        print(f"{title}, {language}: {made}")


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--game", choices=GAME, action="append", help="only this game (default: all four)")
    for game in p.parse_args().game or GAME:
        make_game(game)
    return 0


if __name__ == "__main__":
    sys.exit(main())
