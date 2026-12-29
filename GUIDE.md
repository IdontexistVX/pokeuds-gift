# PokeUDS Gift: the full guide

To just send or receive gifts, start with the [README](README.md).

Sends a Pokemon Mystery Gift to a 3DS from a Flipper Zero with the official Wi-Fi Developer Board (ESP32-S2). The PC
prepares the gift once, using [PokeUDS](https://github.com/Gr3nSkyDragon/PokeUDS)'s code; after that no PC is needed.

    Wonder Card --(PC: make_gift.py)--> gift pack on the SD card --(Flipper app)--> Wi-Fi board --(beacons)--> 3DS

**Works on hardware (2026-12-28):** an Omega Ruby cartridge, and with the patches below Sun v1.2, a Moon v1.2 cartridge and a retail
Ultra Sun v1.2. X, Y, Alpha Sapphire and Ultra Moon should work in theory, but are not tried yet.

## PC setup

Needed only to make patches or gifts, build, or flash the board. In this folder, with Python 3.11 or newer:

    python3 -m venv .venv
    .venv/bin/pip install pycryptodome pyserial esptool ufbt pytest
    git clone https://github.com/Gr3nSkyDragon/PokeUDS upstream && git -C upstream checkout fdbb4c0693859633236a0c7aae00469df1cd247a

On Windows, use `.venv\Scripts\python` for `.venv/bin/python`, and the board's `COM` port for `/dev/ttyACM0`.

## Making a patch

Sun/Moon and USUM only accept gifts signed with Nintendo's private key, which this project does not have. Instead,
your own game is patched to check gifts against this project's public key (`shared_key.txt`), which the released gifts are
signed for. The patches for all four games at v1.2 are ready in `dist/luma`. Ultra Moon's is a best guess, copied from Ultra Sun's: if it fails, make one as below and share the `code.ips`. It works only on a 3DS with Luma3DS and this patch,
made from the game version you play (v1.2 for all four). Every game needs its own patch. Back up the save with Checkpoint first.

1. In GodMode9, dump the decompressed code of your game: open the game's NCCH (`.app`, or the cartridge's
   partition 0), NCCH image options, **Extract .code**. If an update is installed, you must use the **update's**: the key is at a different place.
   The file lands in `/gm9/out/`; keep its name, which tells the game:

   | game | the update's code | patch folder |
   |---|---|---|
   | Sun | `0004000E00164800` | `0004000000164800` |
   | Moon | `0004000E00175E00` | `0004000000175E00` |
   | Ultra Sun | `0004000E001B5000` | `00040000001B5000` |
   | Ultra Moon | `0004000E001B5100` | `00040000001B5100` |

2. `.venv/bin/python tools/patch_game.py THAT_FILE`
3. Copy `dist/luma` onto the SD card, merging with the `luma` folder there.
4. Hold SELECT while booting, turn on **Enable game patching**, save.

To undo it, delete `code.ips` from the game's folder in `/luma/titles/`. 

**Signing your own gifts** needs a private key, and the project's is not published. `patch_game.py --new-key` makes your
own pair in `own_key.json` and uses it from then on. Keep that file safe and private. A game patched with it takes only your gifts, not the shared ones.

Without the patch, PKSM can put a `.wc7` card straight into the save.

Omega Ruby, Alpha Sapphire, X and Y gifts have no signature, so those games need no key and no patch.

## Setting up the Flipper

### 1. Let your user open the board's USB port (Bazzite)

    echo 'SUBSYSTEMS=="usb", ATTRS{idVendor}=="303a", TAG+="uaccess", ENV{ID_MM_DEVICE_IGNORE}="1"' | sudo tee /etc/udev/rules.d/42-espressif.rules
    sudo udevadm control --reload

### 2. Put the firmware on the Wi-Fi board

This replaces what is on the board now (Black Magic, Marauder...), so the backup comes first.

1. Take the board off the Flipper and connect the board's own USB-C port to the PC with a data cable.
2. Hold BOOT, press and release RESET, release BOOT. `ls /dev/ttyACM*` shows the port.
3. From this folder:

       .venv/bin/python -m esptool --chip esp32s2 --port /dev/ttyACM0 --before no-reset --after no-reset read-flash 0 0x400000 board_backup.bin
       .venv/bin/python -m esptool --chip esp32s2 --port /dev/ttyACM0 --before no-reset --after no-reset write-flash 0x0 dist/pokeuds_gift_board_esp32s2.bin

   If the second command cannot connect, repeat step 2 first.
4. Press RESET. The LED turns blue: ready.

To go back: step 2, then `write-flash 0x0 board_backup.bin`.

### Using a BW16 instead

New in v1.7. It was tried on one BW16 board made for the Flipper: a PC heard its beacons, but no gift received by a 3DS has been reported yet.
The 3DS has only 2.4 GHz Wi-Fi, so the BW16's 5 GHz is not used. This firmware replaces what is on the BW16; keep a way to put that back
(a flash dump, or its maker's web updater) before you start.

`pokeuds_gift_board_bw16.bin`, in the [v1.7 test release](../../releases/tag/v1.7) with the app that goes with it, is a whole flash image for address 0, for any flash tool for the RTL8720DN (AmebaD). Realtek's own tool, which
comes with its [Arduino boards package](https://github.com/ambiot/ambd_arduino), takes the image as three files:

    head -c 4500 pokeuds_gift_board_bw16.bin > km0_boot_all.bin
    tail -c +16385 pokeuds_gift_board_bw16.bin | head -c 4456 > km4_boot_all.bin
    tail -c +24577 pokeuds_gift_board_bw16.bin > km0_km4_image2.bin
    cp .../ameba_d_tools/1.1.3/tools/linux/image_tool/imgtool_flashloader_amebad.bin .
    .../ameba_d_tools/1.1.3/upload_image_tool_linux "$PWD" /dev/ttyUSB0 "Ai-Thinker BW16 (RTL8720DN)" Enable Disable 1500000

A board made for the Flipper just plugs in. Otherwise wire Flipper 13 (TX) to PB2, 14 (RX) to PB1, and GND to GND; PA8 and PA7 work too. If no board
answers, the app switches the Flipper's 5V pin on until it is closed. Attach only one board at a time: both use the same pins.

### 3. Put the app on the Flipper

The files in `dist/` are on the Releases page, or [build them](#rebuilding).

Copy with qFlipper's file manager (or a card reader):

| file | to |
|---|---|
| `dist/pokeuds_gift_official_88.2.fap` | `SD Card/apps/GPIO/` |
| the folders in `packs/` | `SD Card/apps_data/pokeuds_gift/` |

`pokeuds_gift_official_88.2.fap` is for official firmware (tested on 1.5.1); `pokeuds_gift.fap` is built for Momentum (API 87.1). If the
Flipper says the API does not match, rebuild (below).

### 4. Check it

Flipper off, attach the board, Flipper on. Open Apps > GPIO > PokeUDS Gift, choose any gift and press OK. The app should
load the board and start counting the time, with no radio errors, and the board's LED adds green.

## Sending a gift

1. **Get a card.** Project Pokemon's [EventsGallery](https://github.com/projectpokemon/EventsGallery), folder
   `Released/Gen 7/3DS/Wondercards/ENG`, has the real events. Pick a name with `USUM` or `SMUSUM`; `.wc7full` is best,
   `.wc7` works.
2. **Make the pack** (after `patch_game.py --new-key`; the released gifts need none of this):

       .venv/bin/python tools/make_gift.py usum "0667 USUM - Ultra Shiny Poipole (ENG).wc7full"

   Or make every card the eight games can receive (needs a clone of EventsGallery in `gallery/`):

       .venv/bin/python tools/make_all.py

   They come out as `packs/Ultra Sun/English/Store Distribution/...`: game, language, how it was given out.
   `--game x`, `y`, `or`, `as`, `sun`, `moon`, `us` or `um` makes only that game's.
3. Copy the game folders in `packs/` to `SD Card/apps_data/pokeuds_gift/`. A pack copied there on its own shows under "Other Gifts".
4. On the Flipper, open PokeUDS Gift, wait for the warning's countdown and **hold OK** (first time only; delete
   `apps_data/pokeuds_gift/.warning_read` to see it again). Then:
   - Left/Right picks the game, then the language's Rotom Dex; OK opens it.
   - In a Dex, Left/Right changes how the gifts were given out (stores first); Up/Down and OK choose a gift.
   - Its entry shows the Dex number, card number and where it was given out. OK sends; leave it on while the 3DS receives.
5. On the 3DS, with wireless on and within a metre or two: start the game and, on its **main menu** (before
   Continue), choose **Mystery Gift > Receive Gift > Get via Local Wireless**. Accept the gift and let it save.
6. Continue the game and talk to the **delivery person in a Pokemon Center**, with a free party slot.

## If it does not work

| what you see | try |
|---|---|
| Wi-Fi board not answering | Unplug the board and plug it in again; the LED must be blue. Is this firmware on it? |
| Sending, but the 3DS finds nothing | Move closer and search again, for a minute. Is the card for USUM? |
| The 3DS finds it, then sticks (at 66, say) | The patch is missing, off, or for another version or key. |
| The 3DS finds it, then refuses it | The save may already have had this card (most are one per save). |
| `make_gift.py`: no signing key | `patch_game.py --new-key`; see "Making a patch" |

## X, Y, Omega Ruby and Alpha Sapphire

Their gifts are sent the same way, but only with checksums. About half of the known cards exist only without the
"full file" a distributor sends. `make_gift.py` rebuilds it: for all 422 official full files, that gives the same bytes
apart from the greeting text, a sparkle effect on 11 cards, and the random-choice settings of one. Cards marked (M) or (F)
are one gift, saved once as a male and once as a female. A gift repeated weekly at the same place is listed once.

## Where the categories come from

`tools/distributions.py` (Gen 7) and `tools/distributions6.py` (X, Y, Omega Ruby and Alpha Sapphire) list how each card was given out, from Bulbapedia's Generation VII lists
([American codes](https://bulbapedia.bulbagarden.net/wiki/List_of_American_region_serial_code_event_Pok%C3%A9mon_distributions_in_Pok%C3%A9mon_Sun%2C_Moon%2C_Ultra_Sun%2C_and_Ultra_Moon),
[European codes](https://bulbapedia.bulbagarden.net/wiki/List_of_PAL_region_serial_code_event_Pok%C3%A9mon_distributions_in_Pok%C3%A9mon_Sun%2C_Moon%2C_Ultra_Sun%2C_and_Ultra_Moon),
[Japanese codes](https://bulbapedia.bulbagarden.net/wiki/List_of_Japanese_region_serial_code_event_Pok%C3%A9mon_distributions_in_Pok%C3%A9mon_Sun%2C_Moon%2C_Ultra_Sun%2C_and_Ultra_Moon),
[Korean codes](https://bulbapedia.bulbagarden.net/wiki/List_of_Korean_region_serial_code_event_Pok%C3%A9mon_distributions_in_Pok%C3%A9mon_Sun%2C_Moon%2C_Ultra_Sun%2C_and_Ultra_Moon),
[local events](https://bulbapedia.bulbagarden.net/wiki/List_of_local_event_Pok%C3%A9mon_distributions_in_Pok%C3%A9mon_Sun%2C_Moon%2C_Ultra_Sun%2C_and_Ultra_Moon),
[items](https://bulbapedia.bulbagarden.net/wiki/List_of_other_event_distributions_in_Generation_VII)) and the same lists for Generation VI.
A gift given out in several ways is under one of them: a serial code card handed out in a store counts as a store
distribution, and the store named for English is the US one. To move a gift, edit that file and run `make_all.py` again.

## Rebuilding

    (cd flipper_app && ../.venv/bin/ufbt)   # for the SDK that `ufbt update` last fetched
    podman run --rm --security-opt label=disable -v "$PWD":/project -w /project/board_firmware docker.io/espressif/idf:release-v5.4 bash -c 'idf.py build && cd build && esptool.py --chip esp32s2 merge_bin -o /project/dist/pokeuds_gift_board_esp32s2.bin @flash_args'
    tools/build_bw16.sh                     # the BW16 firmware; its first lines say what it needs
    .venv/bin/python -m pytest -q tests

`flipper_app/` is the app, `board_firmware/` the ESP32-S2 board, `board_firmware_bw16/` the BW16, `tools/make_gift.py` the PC side, `upstream/` a copy of
PokeUDS. Everything here is AGPL-3.0.
