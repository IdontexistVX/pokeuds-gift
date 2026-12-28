# PokeUDS Gift

Send Pokemon Mystery Gifts to a 3DS from a Flipper Zero with its Wi-Fi Developer Board, for X, Y, Omega Ruby,
Alpha Sapphire, Sun, Moon, Ultra Sun and Ultra Moon. The 3DS receives them over the games' own **Get via Local Wireless**.

**No Flipper Zero? You only need one friend who has one.** Any Flipper running this app can send you
gifts. X, Y, Omega Ruby and Alpha Sapphire need nothing on the 3DS; the others need a patch once, and everybody's uses the same key.

![Picking Ultra Sun and sending Shiny Poipole from the Flipper](docs/demo.gif)

| game | patch | tried on a real 3DS |
|---|---|---|
| X | none needed | not yet, should work in theory |
| Y | none needed | not yet, should work in theory |
| Omega Ruby | none needed | yes, works |
| Alpha Sapphire | none needed | not yet, should work in theory |
| Sun | in the release | not yet, should work in theory |
| Moon | in the release | yes, works |
| Ultra Sun | in the release | yes, works |
| Ultra Moon | in the release, **a best guess** | not yet, see below |

**X, Y and Alpha Sapphire should work in theory:** they take gifts exactly as Omega Ruby does. None of the four signs its
gifts, so there is nothing to patch. Nobody has tried these three on a real 3DS yet.

**Sun should work in theory:** its patch was made from a real copy of Sun v1.2, and came out identical to Moon's. Nobody has
received a gift with it yet.

**Ultra Moon's patch is a best guess:** it is a copy of Ultra Sun's, because Sun and Moon turned out to need the same one. It has not
been checked against a real copy of Ultra Moon, so it may crash the game; back up your save first. **If you have Ultra Moon and this
doesn't work, let us know** in an issue. You may have to dump your game's `.code` file and [run the patch tool on it](GUIDE.md#making-a-patch),
then share the `code.ips` it makes.

All downloads are on the [Releases page](../../releases/latest).

## I want to receive gifts

**X, Y, Omega Ruby or Alpha Sapphire:** back up your save if you can, then go straight to step 3.

**Sun, Moon, Ultra Sun or Ultra Moon:** you need a 3DS with [Luma3DS](https://3ds.hacks.guide/) and your own copy of the game, cartridge or digital, **updated to v1.2**.

> **The patch is for v1.2 only.** Check the version on the title screen first. On any other version it changes the wrong
> part of the game, which may crash. Back up your save with Checkpoint before you start.

1. Download `3ds_patches_v1.2.zip` and copy its `luma` folder onto the 3DS's SD card, merging it with the one there.
2. Hold SELECT while the 3DS starts, turn on **Enable game patching**, and save.
3. Meet your friend, within a metre or two. In the game's main menu, before Continue, choose
   **Mystery Gift > Receive Gift > Get via Local Wireless**. Your friend picks your game and a gift, and presses OK.
4. Continue the game and collect the gift from the **delivery person in a Pokemon Center**.

To undo it, delete `code.ips` from the game's folder in `/luma/titles/`: Sun is `0004000000164800`, Moon is
`0004000000175E00`, Ultra Sun is `00040000001B5000`, Ultra Moon is `00040000001B5100`. While the patch is on, the game does not accept local gifts signed by Nintendo.

## I want to send gifts

You need a Flipper Zero with an SD card and the official Wi-Fi Developer Board (ESP32-S2).

1. **App:** copy the `.fap` for your firmware to `SD Card/apps/GPIO/`. `pokeuds_gift_momentum.fap` is for Momentum dev
   (API 87.1), `pokeuds_gift_official.fap` for official firmware (API 88.2). For others, [build it](GUIDE.md#rebuilding).
2. **Gifts:** unpack `flipper_gifts.zip` onto the Flipper's SD card. It makes `apps_data/pokeuds_gift/`, with 3,486 gifts
   sorted by game, language and how they were given out.
3. **Board:** put `pokeuds_gift_board_esp32s2.bin` on the Wi-Fi board; see [the guide](GUIDE.md#2-put-the-firmware-on-the-wi-fi-board).
   It replaces what is there now (Black Magic, Marauder...), so make the backup first.
4. Attach the board and open **Apps > GPIO > PokeUDS Gift**. Pick the game, the language and the gift, and press OK.

[GUIDE.md](GUIDE.md) has the details, troubleshooting, and how to make patches and gifts yourself.

## How it works

A gift is a Wonder Card, sent over and over in Wi-Fi beacons that the 3DS listens for. X, Y, Omega Ruby and Alpha Sapphire check
only that it arrived intact.

Sun, Moon, Ultra Sun and Ultra Moon only accept gifts signed with a private key that Nintendo never released. The patch replaces the 96-byte
public key that the game checks against with this project's, and the gifts here are signed to match. It contains only
that key and where it goes, no game code.

The project's private key is not published. To sign your own gifts, make your own key pair with
`patch_game.py --new-key`; then only games with *your* patch take them.

**Can you help?** If you own X, Y, Alpha Sapphire, Sun or Ultra Moon, please try a gift and open an issue saying how it went,
whether it worked or not. If a patch fails, make one from your own game and attach the `code.ips`. Never upload the dumped game code itself.

## Credits and licence

- [PokeUDS](https://github.com/Gr3nSkyDragon/PokeUDS), which worked out the gift protocol. This project is built on its code.
- Project Pokemon's [EventsGallery](https://github.com/projectpokemon/EventsGallery), where the event cards come from.
- [Bulbapedia](https://bulbapedia.bulbagarden.net/), for how each gift was given out.

The code is under the [AGPL-3.0](LICENSE), like PokeUDS. This is a fan project, not affiliated with or endorsed by Nintendo, Game Freak, Creatures
or The Pokemon Company; Pokemon and the event gifts are theirs.
