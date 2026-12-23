# Build Thayer's Quest for MSU-1

**First-time players:** use the [standalone converter ZIP](https://github.com/astrobleem/SNES-ThayersQuest/releases/download/converter-v0.1/ThayersQuest-Converter.zip) with the separately downloaded ROM and [converter instructions](CONVERTER.md). This page is for developers rebuilding the ROM from source.

The assembler and linker in this repository run on x86-64 Linux. Windows
users can build through WSL. Allow about 3 GB for temporary media, the
frame cache and the completed game. No arcade ROM is needed.

## Set up Linux or WSL

Use GNU Make, 64-bit Python 3.10 or newer, NumPy, Pillow and FFmpeg with
`-fps_mode` support. On Windows, use an x86-64 Linux distribution under
WSL and install the packages there. For Ubuntu 24.04 run

```sh
sudo apt update
sudo apt install make ffmpeg python3 python3-venv python3-numpy python3-pil
```

## Windows

Extract or clone the repository into a writable folder. Leave all three
ZIP parts together. Drag `Thayer's Quest_2.zip.001` onto
`BuildGame.cmd`. You can also drag the inner `Thayer's Quest.zip`
or the extracted `tq.daphne` folder. If the media is beside the launcher,
double-click the launcher.

The launcher passes the Windows path to your default WSL distribution
and runs the same build as Linux. If Pillow or NumPy is missing, it
installs the Python dependencies in a local virtual environment.

## Linux

From the source directory, run the following command with your media path.

```sh
make -j4 game SOURCE_DISC="/path/to/Thayer's Quest_2.zip.001"
```

The input can also be the inner ZIP or the extracted DAPHNE folder.
Use `WORKERS=2` for lower memory use. Keep `cache/` for repeat conversions.
To assemble the SNES ROM alone, use `make` without any media.

## Play

Copy the entire `distribution/` folder to the SD card. Keep the ROM,
`.msu` and all 151 numbered `.pcm` files together, then open
`ThayersQuest.sfc`. See [PLAY.txt](PLAY.txt) for controls.

## Supported capture

The game uses frame numbers from this specific recording. The converter
checks both files before encoding. If validation fails, check that the
three parts belong together and that the extracted files match this table.

| File | Bytes | CRC32 |
| --- | ---: | --- |
| tq.m2v | 709,858,748 | EA5502DA |
| tq.ogg | 33,939,745 | 4C531218 |
