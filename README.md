# Neorude 2 — translation project

An English fan translation of Neorude 2 for the original PlayStation. The supported disc is the Japanese **SLPS-01112** edition.

## Contribute

We need readers to check character voices and testers to play the later battles, puzzle branches and ending. Report issues on the [Retro Trans Discord](https://discord.gg/nZBZfTDfCP). Include the build number, location, steps to reproduce and a screenshot. For dialogue, include the line before the problem if possible.

## Play it

[Download v0.8.0](https://github.com/retro-trans/Neorude-2/releases/tag/v0.8.0), the first public English patch. It translates dialogue, choices, inventory, books, menus and save screens. It adds English subtitles to the opening and ending. You can build it from your own disc using the instructions below.

### Apply

In [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest), refresh the Automatic catalog, select your clean BIN, choose **Latest** and patch to a new file.

| Original disc | Full patch |
| --- | --- |
| Neorude 2 (Japan), SLPS-01112, single MODE2/2352 track | [Neorude2-0.8.0.xdelta](https://github.com/retro-trans/Neorude-2/releases/download/v0.8.0/Neorude2-0.8.0.xdelta) |

For manual installation, place the patch beside your original BIN and run this command. With either method, copy your original CUE beside the new BIN under a new name and change its FILE entry to match the new BIN filename. Open that CUE to play. Keep the original pair intact.

```powershell
xdelta3 -d -s "Neorude 2 (Japan).bin" Neorude2-0.8.0.xdelta Neorude2-0.8.0.bin
```

| File | SHA-256 |
| --- | --- |
| Original BIN | `9d6582d7186a2eb4c4032c3fd298d2a52e8877d96a94559cbb9fba78134c30cf` |
| Patched BIN | `ec266730b0e5338487613fd0fe1b14d68a01450030f2464f20c203156244deeb` |
| Release patch | [SHA256SUMS.txt](https://github.com/retro-trans/Neorude-2/releases/download/v0.8.0/SHA256SUMS.txt) |

Back up your memory card and boot the new disc before choosing Continue. A 0.3.1 save loaded in 0.3.2. Compatibility with all earlier saves is unverified. Avoid carrying emulator save states across builds.

## Check the translation

After building, search for a phrase or record ID with the [debugger](tools/debug.py).

```powershell
py -3.11 -X utf8 tools/debug.py "sky pirate"
```

For area dialogue, compare the locally extracted Japanese with the English line and check its record ID and references. Use the ID in corrections so similar lines stay distinct.

## Translate it

Follow the [editing and validation guide](docs/debug_tools.md). Install the prerequisites below and put only the original BIN and matching CUE at the project root alongside this README.

```powershell
py -3.11 -X utf8 tools/extract.py --write
```

Edit the English text in [area6.en.json](work/translation/en/area6.en.json) or another file under [work/translation/en](work/translation/en). Preserve IDs, source hashes and control codes. Use `|` for a line break. Check accuracy against the original, edit for clarity and voice, then proofread in context.

```powershell
py -3.11 -X utf8 tools/strip_jp.py --write
py -3.11 -X utf8 tools/build.py --write
py -3.11 -X utf8 tools/verify.py
```

The builder writes the patched BIN, CUE and xdelta patch to `work/output` and checks that decoding the patch reproduces the BIN. Keep extracted material local. Commit only the English exports for script changes.

## What is here

| Path | Purpose |
| --- | --- |
| [work/translation/en](work/translation/en) | English records, captions and memory card labels |
| [work/glossary](work/glossary) | Names and terminology |
| [work/ui](work/ui) | Card layout and test regions |
| [tools](tools) | Extraction, variable-width rendering, reinsertion and validation |
| [docs](docs) | Coverage, review notes, build metadata and changelog |

## Using these tools

Use Python 3.11 with assertions enabled and xdelta3 on PATH. The builder also accepts xdelta3 in `work/source`. Run the following from the repository root on Windows.

```powershell
py -3.11 -m pip install Pillow numpy unicorn keystone-engine
```

After building, check installed assets, timed dialogue and changed sectors.

```powershell
py -3.11 -X utf8 tools/check_assets.py
py -3.11 -X utf8 tools/check_scenes.py
py -3.11 -X utf8 tools/check_sectors.py --write
```

## Do not sell this

Supply your own copy of the game. Noncommercial forks and further translations are welcome with credit. Original tools use PolyForm Noncommercial 1.0.0. English text, documentation and our contributions to released patches use CC BY-NC 4.0. See [licensing and attribution](LICENSE.md) for exceptions.

## Credits

- **pow** — project lead
- OpenAI Codex assisted with reverse engineering, translation, editorial review and testing.
- [Fusion Pixel Font](https://github.com/TakWolf/fusion-pixel-font) by TakWolf and contributors supplies the English lettering.
- [FFmpeg](tools/mpeg12data.c) supplies MPEG tables. DuckStation was used for playtesting.
- [PSX DataCenter](https://psxdatacenter.com/games/SLPS-01112.html) supplied the Japanese cover reference for the [project preview](docs/social-preview.png).

## Status

Build 0.8.0 includes 4,025 selected area events and choices, 464 alternate records, 59 timed commands, 97 items, 107 pages, 78 text textures and 22 video cues. Whether the game displays all alternate records remains unknown.

The area scripts went through accuracy, editorial and proofreading passes with AI assistance. Human proofreading coverage has not been measured. Other text received technical checks and spot review.

DuckStation tests covered the opening, town, saving and loading, the first temple and selected later scenes. Play the Freemel briefing at normal speed. Repeated confirmation during fast-forward can stall it. A full playthrough and original hardware testing remain outstanding.

See the [coverage notes](docs/coverage.md) and [changelog](docs/CHANGELOG.md).
