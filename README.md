# Thayer's Quest for SNES MSU-1

Thayer travels through Weigard, Illes and Iscar. Use a standard SNES pad to
choose a path, learn spells, collect relics and face Sorsabal. The game has
151 video chapters, 114 decision scenes, 16 spells and objects, local retries,
healing, hints, replay and one automatic save.

## Download & play

**First-time players need both downloads:**

1. [**Download ThayersQuest.sfc (ROM)**](https://github.com/astrobleem/SNES-ThayersQuest/releases/download/v1.0.2/ThayersQuest.sfc)
2. [**Download Thayer's Quest Converter ZIP**](https://github.com/astrobleem/SNES-ThayersQuest/releases/download/converter-v0.1/ThayersQuest-Converter.zip) to convert your own matching DAPHNE capture. No source checkout or ROM assembly required.

[Converter instructions](CONVERTER.md) · [ROM release notes](https://github.com/astrobleem/SNES-ThayersQuest/releases/tag/v1.0.2)

**Already converted?** Replace only `ThayersQuest.sfc`; keep your matching MSU, PCM tracks and saves.

1. Extract the converter ZIP and put the downloaded ROM next to `ConvertMedia.cmd`.
2. Install 64-bit Python 3.10+, NumPy, Pillow and FFmpeg. Follow [CONVERTER.md](CONVERTER.md) for setup and exact capture requirements.
3. Windows: drag your own .001 split ZIP, inner ZIP or `tq.daphne` folder onto `ConvertMedia.cmd`. Linux/WSL: run `python3 tools/build_game.py "/path/to/tq.daphne" --rom ThayersQuest.sfc` from the extracted kit.
4. Copy the complete `distribution/` folder with the ROM, MSU and all 151 numbered PCM tracks onto your MSU-1 setup.

[PLAY.txt](PLAY.txt) covers the controls. [WALKTHROUGH.txt](WALKTHROUGH.txt) contains the tested all-items solution.
Only developers rebuilding the ROM need a full source checkout; see [BUILD.md](BUILD.md).

## Attract mode

Leave the title menu idle for 25 seconds to replay the opening film.
Start, A or B returns to the same menu selection. To upgrade, replace
only `ThayersQuest.sfc`. Keep your existing MSU, PCM and save files.

## About this adaptation

The supplied DAPHNE set contains the film and sound. It does not include
the arcade program. The SNES runs a new adventure script built from the
visible choices, dialogue, action shots and reference material below.
The film sometimes lists the same destinations under different numbers.
At each decision, a panel over the paused picture lists every path and
available action. Move the sword with the D-pad and press A to confirm.
X opens the pack and Y tries a pickup when a Take row is present. Start
temporarily hides the panel so you can inspect the whole picture.

The opening trial has an eight-second deadline. Later choices wait for
input. The three-heart system allows continues with your inventory.
Seeing, Release and Understanding are single-use scrolls. A rejected
selection keeps the scroll. The fairies keep the staff after the handoff
and the route to the castle stays open. If you spend Release at the mist
or the Familiars, press Start and then X to rewind to just before the
cast. This reverses all progress made since that decision.

Existing saves load automatically. The previous build recorded which
items you picked up but did not record their use. On import we infer
spending only where your progress establishes it. Keep a backup of
your save if you plan to switch back to an older ROM.

This version omits the coin clock, original
score ranks, wound-based carrying limits and item dropping. Some paths
and consequences are inferred. The original keyboard and speech
synthesizer are not emulated.

## Inside the build

- The 65C816 game in `src/main.script` runs on the MSU-1 video engine.
  The 1 MiB HiROM header enables 2 KiB of save RAM. Each decision saves
  the scene, checkpoint, pack, spent items and lives. The checksum
  covers both the current state and the optional pre-cast decision.
- `tools/weigard.py`, `tools/illes.py` and `tools/iscar.py` hold the cuts
  and exits. Frame ranges start at the first picture of tq.m2v, include
  their start and exclude their end. The DAPHNE offset does not shift
  the soundtrack relative to the video.
- `tools/q_campaign.py` compiles 64-byte scene records, conditional
  destinations and HUD rows into bank 14. Keep the ROM and media built
  from the same revision. Rebuild the game after changing scene order.
- `tools/q_color.py` deinterlaces the film and scales it to 256 by 160.
  The converter fits eight 4bpp tile palettes to each shot, with a small
  preference for the previous palette on a stationary tile. The controls
  use separate sprite palettes.
- `tools/q_overlay.py` compiles the decision panels, inventory and hints.
  `src/q_overlay.inc` loads them into sprite memory during decisions.
  The overlay leaves the movie and chapter indices intact. The clips
  for a second use of Seeing or Release in later kingdoms retain their
  original indices for compatibility with existing media and saves.
- `tools/q_media.py` selects the appropriate left or right dialogue for
  each cut, sends it to both speakers and fades the edges over 88 samples.
  The movie runs at 15000/1001 frames per second with 44.1 kHz PCM.
- Consecutive pictures stream sequentially. R uses the chapter's frame
  pointer table to jump to the actual decision picture. It mutes the
  abandoned PCM track and waits for pending DMA before the next transfer.

## Reassemble and test

Bring your own copy of the supported DAPHNE media. The repository
includes WLA-DX for x86-64 Linux. Follow [BUILD.md](BUILD.md) to set up
Linux or WSL, then run these commands from the project directory.

```sh
make -j4
make test
make game SOURCE_DISC="/path/to/Thayer's Quest_2.zip.001"
python3 tools/check_assets.py "/path/to/tq.daphne"
python3 tools/check_game.py /path/to/snes9x_libretro.so --mode all --natural
python3 tools/check_game.py /path/to/snes9x_libretro.so --mode short
python3 tools/check_game.py /path/to/snes9x_libretro.so --mode regress
python3 tools/check_game.py /path/to/snes9x_libretro.so --mode spells
```

Assembly and graph tests need no disc files. The asset checker uses the
cache from the media build. The emulator tests use the symbol file from
assembly and drive the game with ordinary controller presses. They compare
the film outside each menu against independently decoded MSU data and
check the crystal scene through both the Take and inventory rows.
The optional CPU tests in `tools/check_msu_runtime.py` and
`tools/check_cp_input.py` use py65 and tmr4/py65816 on PYTHONPATH.

The assembled ROM has the NTSC region byte. Snes9x completed the 79-decision
all-items route on NTSC and the 66-decision shortcut on a PAL test copy.
Both runs passed at normal movie speed and with R skips. The converter
was run on Linux. The Windows launcher and physical SNES / flash cartridge
still need testing.

## Credits and references

The engine builds on [SNES VideoPlayer](https://github.com/astrobleem/SNES-VideoPlayer)
and [Super Don Quix-Ote](https://github.com/astrobleem/SNES-SuperDonQuixOte).
See LICENSE-VideoPlayer and tools/wla-dx-9.5-svn/LICENSE. The original
film and soundtrack belong to their respective owners. The repository
contains no LaserDisc images, game ROMs, video or audio.

- [RDI operation and service manual](https://www.arcade-museum.com/manuals-videogames/T/ThayersQuest_OperationServiceManual.pdf#page=25)
- [Arcade notes and revisions](https://www.ataricompendium.com/game_library/easter_eggs/arcade/arcadethayersquest.html)
- [Arcade and DVD differences](https://www.digitpress.com/reviews/thayersquest_dvd.htm)
- [DVD walkthrough](https://gamefaqs.gamespot.com/dvd/939958-thayers-quest/faqs/48693)
