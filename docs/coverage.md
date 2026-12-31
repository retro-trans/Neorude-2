# English release 0.8.0

Neorude 2, Japan, PlayStation SLPS-01112. Use the single original MODE2/2352 track identified below. The patched BIN matches local build 0.3.5 byte for byte. Only the delta and verification files ship.

## What was inserted

|Resource|Installed|Evidence|
|---|---:|---|
|Area events and choices|4,025 of 4,025 selected|Pointer readback, MIPS decoder replay, three editorial passes in review_early.md, review_middle.md and review_town.md|
|Timed scenes|59 commands across scenes 34, 36, 42 and 64, plus six sample labels|NRS archive round trip, speaker and control advance tests|
|Alternate records|464 of 464|Fixed slots and decoder verification. Reachability unknown.|
|Inventory|97 items with four text fields, 344 distinct source strings|7,760 pointer checks in 20 overlays|
|Books, memories, legend and related text|107 pages in 15 resources|32 installed copies including duplicates|
|Extra field and shared text|34 field, 89 common, 45 battle, 12 location or save|Readback from the rebuilt files|
|System and card|57 system records and 20 card fragments|Readback including the split file selection heading|
|Text graphics|78 textures|19 startup, 40 configuration, 16 map, two card and one battle prologue|
|Video|9 opening and 13 ending cues|373 and 655 captioned frames respectively, at 15 fps. Original Japanese in the image remains visible above subtitles.|

See build.json for source and output hashes and insertion metadata, progress.json for area counts, resources.json for the 111 disc files, archives.json for 69 PAC directories and sectors.json for the 36 changed files. The original extraction counts in inventory.json are heuristic and precede classification. The scene files in the 23 area archives contained no timed dialogue commands. Atlas review covered 5,288 TIM entries using 1,970 distinct pixel payloads. A thumbnail review can miss small writing or palette variants.

## Retained material and limits

- 464 candidate strings have English in alternates.en.json but no confirmed aligned text reference. This includes 237 duplicate records in AREA7B. All 464 English records occupy their original slots. Counts by overlay are AREA0A 112, 1B 4, 1D 9, 1E 4, 2A 33, 3A 5, 4A 6, 4B 37, 6 17 and 7B 237. Readback verifies each slot independently of the 4,025 events. No new branches were added.
- Trick Mansion uses Eastern writing as puzzle imagery. Keep the seasonal symbols, calligraphy and direction arrows matched to the English clues. The original logo, decorative signs and existing English credits remain. Credits were sampled during playback. The nine PICTIM illustrations have not all been decoded separately.
- MAPDATA.BIN and BATLEDAT.BIN show uniform-looking 15-bit data and no confirmed readable script. Their format remains unresolved. Apparent short binary matches in code are listed in resources.json. This audit cannot establish that every possible indirect reference has been found.
- The TECNO movie contains an English logo. Speech screening covered three movie tracks and seven channels in each of eight XA banks. No movie or SCENE1 candidate was found. Six short detections occurred near the beginnings of BGM3 channels 4 and 7, BGM5 channels 3 and 7 and BGM6 channels 1 and 7. A local Japanese ASR check of the first ten seconds did not identify intelligible dialogue. Automated screening can miss speech. No audio sectors were changed.

## Playback and verification

0.3.5 shadow comparison (local `work/playtests/shadow-0.3.4/index.html`) covers the opening, the fountain dialogue and Continue. Frames 1 and 14 show the shadow change. The field palette matched Neorude Kizamareta Monshou in live RAM. See the test report alongside the gallery.

0.3.3 font comparison (local `work/playtests/font-0.3.3/index.html`) shows the same fountain text in frames 4 and 5. The airship, tutorial and inventory were checked in muted DuckStation. The 14 renderer tests compare complete rows of sequential cells against Fusion Pixel bitmaps, including wide letters across seams.

A clean-source xdelta reconstruction matched the output SHA-256. The disc contains 10,048 changed sectors. File locations and size were preserved. The local patch is 13,140,282 bytes. See debug_tools.md for rebuild and test commands, modified routines and real hardware risks.

The 0.3.0–0.3.2 local playtest (local `work/playtests/neorude2-20261230-1511/report.md`) covered the fountain, tavern, airship, temple, save and reload, first battle, defeat, recovery and rewards. Fast-forward with repeated confirms can stall the departure briefing. Play that conversation at normal speed. The 0.3.2 scanner ran 74 width cases including icons and a native cell.

Muted DuckStation checks on 0.2.13 covered the opening, new game, town, world map, Airship Dock, saving, continuing, restarting, reloading Freemel and declining overwrite. Separate checks on 0.2.13 invoked scenes 34, 36 and 64 and the scripted battle. All four NRS archives now have live English samples across 0.2.12 and 0.2.13. Only two ATBATTLE sectors differ from 0.2.12. Earlier checks covered inventory, Options, tutorial, a vendor, the prologue, scene 42, ending cues and English staff credits. The scene, credits and ending were invoked directly for isolated tests. The test screenshots in work/ui carry their build numbers. See scene 36 (local `work/ui/scene36-0.2.13.png`), scene 42 (local `work/ui/scene42-rufrain-0.2.12.png`), battle dialogue (local `work/ui/battle-surpass-0.2.13.png`) and load screen (local `work/ui/load-freemel-0.2.13.png`).

No full beginning-to-end playthrough or original hardware run has been completed. The remaining live checks include later battles, reward icons such as i129, book pagination, memories, puzzle branches, alternate routes, and the normal transition into the ending. The inactive Fast and Slow labels are faint. Non-event text has received technical checks and spot review. The three complete script review reports apply to area events. English working entries retain their draft flags where final in-game review is pending.

## Reconstructing the image

    xdelta3 -d -s "Neorude 2 (Japan).bin" work/output/Neorude2-0.8.0.xdelta Neorude2-0.8.0.bin

Use the generated CUE beside the matching BIN. The original SHA-256 is 9d6582d7186a2eb4c4032c3fd298d2a52e8877d96a94559cbb9fba78134c30cf. The output SHA-256 is ec266730b0e5338487613fd0fe1b14d68a01450030f2464f20c203156244deeb. See [release checksums](https://github.com/retro-trans/Neorude-2/releases/download/v0.8.0/SHA256SUMS.txt) for the published patch.
