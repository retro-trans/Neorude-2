# Changelog

## 0.8.0

First public English patch for the Japanese PlayStation disc SLPS-01112. Includes the translated events, alternate records, menus, books, opening and ending captions, and Fusion Pixel lettering from 0.3.5. The game image is unchanged. Added Retro Trans Automatic support, a full xdelta patch and verification records.

## Repository setup

Added build and review instructions, licensing and the project preview. The builder creates its output directory and finds xdelta3 on PATH or in work/source. The game content remains at 0.3.5.

## 0.3.5

Restored the word space in Select a file. The fixed suffix begins 48 pixels after the first draw call and Select advances 51. Added two four-pixel spaces to the suffix. Retained the 0.3.4 shadow.

## 0.3.4

Matched the warm diagonal shadow and brown-to-black lettering from Neorude Kizamareta Monshou on field dialogue. Preserved the existing glyph widths and flat palette colors for other prompts. Proportional bold card text uses a single ink layer.

## 0.3.3

Matched the first Neorude’s 12 px Fusion Pixel dialogue proportions. Wide letters now carry across tile edges. Reflowed text to fit the original windows and shortened eight constrained entries including the Smoke Mt. Mine system label. Retained the original executable size and disc layout.

## 0.3.2

B03. Advance the system message width scanner past English glyph pairs. This fixes the lockup during defeat and covers the same scanner when calculating rewards.

## 0.3.1

B01. Keep Select together in the memory card heading so the two independent draw calls break at a word boundary.

## 0.3.0

Switched event, menu, card and scene rendering to Fusion Pixel. Rebuilt English UI textures and movie captions with the same family. Reinserted 464 alternate records at original offsets without adding story branches. Compressed the longer strings and retained native controls. The original zero dimension placeholders now carry English box sizes. The engine still determines reachability.

## 0.2.13

Clarified that Sheel is the first to surpass Ragnarok. Only ATBATTLE.OVR sectors 3787 and 3820 differ from 0.2.12. Verified 4,025 area events, 59 timed commands, the assets, all changed sector parity and xdelta reconstruction. Booted in muted DuckStation, traveled from Alfau to the airship, saved in the previously empty middle file on card 1, continued, reset, and loaded the Freemel save. Checked the overwrite dialog and declined. Added disc resource and audio screening reports. Checked English in scenes 34, 36 and 64 and the scripted battle via temporary RAM selection.

## 0.2.12

Fixed the four-byte speaker command after changing the scene classifier. Rendered names in the proportional font and added MIPS regression tests for all 59 scene advances. DuckStation showed both lines of Rufrain's reaction in scene 42. Also checked the credits, empty card, tutorial, inventory and cursor speed legend. The inactive speed labels are faint. Asset readback, event replay and xdelta reconstruction passed.

## 0.2.11

Recovered four single-character event branches and reviewed 4,025 area events. Replaced the prologue card. Verified the prologue and ending cues on DuckStation, using a temporary movie selection in RAM for the ending. Added archive inventory and asset readback. Live scene testing found a name advance bug that can skip dialogue after a speaker tag. Use the next revision for playing.

## 0.2.10

Inserted 59 timed scene commands and their speaker names, six sample prompts and 57 system strings. Added hooks for the scene and system fonts. Verified all event decoder tests, bitmap pairs and patch reconstruction. Found the prologue graphic in EFFECTAT during a live test.

## 0.2.9

Added 22 timed English subtitles to the opening and ending movies. Replaced video sectors in place and retained the audio. Adjusted the cursor speed legend. Verified opening playback in DuckStation and checked the rebuilt streams and patch round trip. The separate prologue card still appears in Japanese.

## 0.2.8

Added 89 shared messages, 45 battle lines, 12 location and save strings, and 77 UI textures. Verified the inventory and options screens in DuckStation. The cursor speed legend is split across sprites and needs adjustment. Battle text and save locations still require live checks. Disc parity and xdelta verification passed.

## 0.2.7

Inserted 36 more events including character variants and wait and speed controls, bringing the identified total to 4,021. Added 34 direct field strings, Rimfire's Tale in 18 overlays, the Alfau legend, eight memories and related narration. Checked all event records with the MIPS decoder and verified the xdelta round trip. Live book and memory playback remain open.

## 0.2.6

Fixed double wrapping in full-width inventory rows. Verified item 092.1 on a fresh boot, including the last word in the third row. Added a row simulator to tools/items.py.

## 0.2.5

Inserted 344 unique inventory strings in 20 area files. Verified 7,760 references, the disc delta and all event decoder tests. A fresh boot showed the scrap icon and dynamic potion quantity. Item 092.1 exposed an extra blank row after a full line. Superseded for testing.

## 0.2.4

Added 1,841 Alfau event records, including shop exchanges, changing NPC conversations, the Black Gang clues and the Harmia rewards. All 3,985 identified event records passed MIPS decoding, pointer and layout checks. Verified 38 font pairs and an xdelta round trip. 238 raw sectors changed. This is a partial localization in editorial review.

## 0.2.3

Reached 2,144 inserted events with AREA2A, AREA3A/B and AREA4A/B. Kept the directional and seasonal puzzle marks. Verified the rebuilt patch and decoder.

## 0.2.2

Reached 1,215 events including the airship introduction, remaining first dungeon events and AREA5A/B. Tested the intro and town arrival and recorded Japanese inventory UI.

## 0.2.1

Reached 250 events, adding AREA1A and town tutorial lines. Tested four-line text and button icons. Added executable decoder verification.

## 0.2.0

Introduced the proportional English font, compressed event text and relocation within vacated dialogue spans. Inserted 118 AREA0A lines. Tested the renderer with a live text preview.


## 0.1.1

Fixed the three-cell load heading prefix. Verified Select a file, Slot 1 and the missing-save message on a fresh muted DuckStation boot. Added English dialogue drafts, glossary, pointer inspector and screen measurements.

## 0.1.0

Inventoried the supplied Japanese disc. Added event and card extraction, a card string importer, parity regeneration and xdelta verification. First boot exposed a clipped heading on Continue. Superseded by 0.1.1.





