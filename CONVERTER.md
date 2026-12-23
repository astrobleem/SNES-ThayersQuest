# Thayer's Quest converter: start here

This kit converts your own matching DAPHNE capture into the MSU-1 video
and audio files for the prebuilt ROM. No assembler, arcade program, original
film, soundtrack, or SNES ROM is included.

1. Extract the ZIP into a writable folder and separately download
   [ThayersQuest.sfc (v1.0.2)](https://github.com/astrobleem/SNES-ThayersQuest/releases/download/v1.0.2/ThayersQuest.sfc).
   Place it beside `ConvertMedia.cmd`.
2. Install 64-bit Python 3.10+ with NumPy and Pillow, and FFmpeg with
   `-fps_mode` support. On Windows, install Python from python.org (the
   `py` launcher must be available, or `python` must be on PATH).
   In a Command Prompt in the kit folder, run
   `py -3 -m pip install -r requirements.txt` (or use the same Python
   via `python -m pip install -r requirements.txt` if using python on PATH).
   Install FFmpeg on PATH or place `ffmpeg.exe` next to the launcher.
   For Ubuntu Linux or WSL, install:

   ```sh
   sudo apt update
   sudo apt install python3 python3-numpy python3-pil ffmpeg
   ```

3. Use your matching `Thayer's Quest_2.zip.001` with all three split
   archive parts together, the inner `Thayer's Quest.zip`, or the extracted
   `tq.daphne` folder. The media is checked against the expected
   frame-accurate capture before conversion. Other transfers may not
   have the same frame numbers. You need several gigabytes free; allow
   at least 4 GB for the temporary output, final files and video cache.
4. Windows: drag the .001, inner ZIP or folder onto `ConvertMedia.cmd`
   (or put it beside the launcher and double-click). Linux/WSL: run from
   the extracted kit's directory:

   ```sh
   python3 tools/build_game.py "/path/to/tq.daphne" --rom ThayersQuest.sfc
   ```

   This converts and joins the video chapters and audio from your own
   source into `distribution/`. Choose `--output NEW-FOLDER` for a
   separate new output; the default updates matching game files in
   `distribution/`. Keep `cache/` for repeat conversions.
   For an independent full media verification, run
   `python3 tools/check_assets.py "/path/to/tq.daphne"` (use your same
   Windows Python command if applicable).
5. Copy the ROM, MSU and all 151 numbered PCM files from
   `distribution/` into one game folder on your MSU-1 setup. See
   [PLAY.txt](PLAY.txt) for controls.

Already converted? Replace only `ThayersQuest.sfc` and retain the matched
MSU, PCM and save files. No new media conversion is needed for this ROM
update.

## Matching capture

The expected extracted files are:

| File | Bytes | CRC32 |
| --- | ---: | --- |
| tq.m2v | 709,858,748 | EA5502DA |
| tq.ogg | 33,939,745 | 4C531218 |
