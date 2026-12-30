# Neorude 2 • English test build 0.3.5

Japanese PlayStation SLPS-01112, single MODE2/2352 track. Revision identified by the source SHA-256 in build.json. No independent pressing number established. Run from project root with Python 3.11 and xdelta3 on PATH. Do not use Python optimization, which disables assertions.

    py -3.11 tools/disc.py
    py -3.11 -X utf8 tools/extract.py
    py -3.11 -X utf8 tools/extract.py --write
    py -3.11 -X utf8 tools/debug.py "no neorude"
    py -3.11 -X utf8 tools/debug.py AREA0A.OVR:005dc4
    py -3.11 -X utf8 tools/auditpac.py
    py -3.11 -X utf8 tools/strip_jp.py --write
    py -3.11 -X utf8 tools/build.py
    py -3.11 -X utf8 tools/build.py --write
    py -3.11 -X utf8 tools/verify.py
    py -3.11 -X utf8 tools/check_scenes.py
    py -3.11 -X utf8 tools/check_assets.py
    py -3.11 -X utf8 tools/check_sectors.py --write
    py -3.11 -X utf8 tools/progress.py --write
    py -3.11 -X utf8 tools/resources.py --write

The extractor previews by default. Write mode hashes the original, then creates local source records, executable, overlays and inventory. The debugger searches both languages and IDs, prints event references and reads relocated card messages through the rebuilt pointer tables. The card importer reads work/translation/en/card.txt in source order. Vertical bars encode explicit breaks. The two Select fragments draw separately from the common suffix a file. Keep these entries together. The two leading spaces in the card suffix are intentional. They compensate for the fixed 48-pixel origin offset.

Run tools/strip_jp.py to check source fingerprints and controls across all area files. Its --write mode retains English fields only. Keep Japanese records local. Run tools/progress.py --write after each build. Use tools/verify.py to replay the MIPS decoder and sample glyph tiles from the actual output image. Dependencies include Pillow, keystone-engine and unicorn. Rendering uses Fusion Pixel at 12 pixels with smaller strikes for compact graphics. See tools/fusion.py and the licenses in tools/fonts.

## Reproduction

Use private muted headless DuckStationAI. At title point left to Start and confirm with Circle. Advance with Circle through the opening tutorial. From the fountain select the vendor on the right. AREA6.OVR:01878a displays a three-line spices offer. Compare work/ui/spices-0.2.4.png. Search with tools/debug.py spices. Old emulator states contain old dictionaries and overlays. Use a fresh boot when changing builds.

## Hardware limits

The new image retains its sector layout, executable size and RAM allocation. Only original dialogue spans are allocated for compressed events. The decoder at 80016AAC handles FE-prefixed text at 80054224 and falls back to the BIOS copy routine. The event dispatch table at 80012FFC now uses byte offsets and the saved space holds the pair dictionary. The renderer at 8001692C uses a 16 by 16 tile at 80016B1C and eight adjacent bytes for cursor and carry state. Glyphs span up to 14 pixels. The 122-byte row dictionary at 800A0274 occupies relocated common text space. Code 5D pads wide runs without drawing. Test on a cold boot because the scratch addresses changed. Font calls at 80071C1C and 8008D0D8 retain native glyph fallback. Event boxes use up to 16 double-byte cells by four lines. Recheck widths on other surfaces.

This reuses GPU diagnostic strings at 80010388 and two diagnostic routines at 80016924 and 80016AA4. Their diagnostic output is lost. Real console timing, cache behavior, shared scratch use, unusual command paths and long live buffers remain untested. Emulator and decoder tests cover only part of that risk. The private emulator may hang on shutdown. Verify ownership and PID before closing a hung test instance.

## Other resources

The builder reads the source BIN directly for movies. Use NumPy and the included Fusion Pixel strikes. The MPEG lookup tables in tools/mpeg12data.c come from FFmpeg, with their original license notice. The optional tools/movies.py and tools/speech.py --write require FFmpeg, and speech screening also uses faster-whisper's Silero detector. Neither optional command is needed to build. All paths assume the project root and one original BIN there.

The three system hooks include 8004387C. SCENE.OVR uses the same tile generator at file offset 7434, a new classifier at 6FE8, and a two-byte adjustment at 5B60. Scene names and lines share the VWF. The classification test emulates the BIOS uppercase operation for ASCII commands. A bar in scenes.en.json separates text segments around existing control commands. It is not always a line break. Keep the original number of segments. NRS streams use 20 cells per line, books use 24, inventory uses 16 by three rows, and card messages use 16 native cells per line. The fixed battle and field strings retain their original storage budgets or share a bounded region. TIM labels must fit their original dimensions and compressed slots.

On 0.2.13 leave the town fountain to the south. Click outside the district map and choose Airship Dock to the west. On Freemel click the blue floor symbol to the right. Use an empty file for testing. After restart choose Continue, then the middle file on card 1 to reload the local test save. No save is included in the patch.

For isolated regression testing only, earlier runs temporarily selected the ending movie in emulator RAM by copying 12 bytes from 8009F8D0 to 8009F8DC before the title loop. To exercise scene 42 or the credits separately, the title movie dispatch pointer at 80011C70 was temporarily switched from 800419F4 to 800418F4 or 80041B00 respectively. Reset between tests. These overrides are absent from the disc. Confirm that Rufrain's line SCN_42-2784 starts with An ancient ship! and continues on a second line. The original MDEC video timing, sector allocation and XA audio remain unchanged. The replacement captions occupy the bottom 48 video pixels. Some frames use coarser quantization to fit and may show compression artifacts.

In the same isolated test after loading the prologue, select a different NRS by setting the instruction at 80041900 to ori v1,zero,index in emulator RAM. Indices 0, 1, 2 and 3 select scenes 34, 36, 42 and 64. The unmodified word is 8E030008. Never include the temporary selector in a disc build. Use 800B8C3C as a breakpoint on the last cell of a speaker name.

The second scripted battle uses ATBATTLE.OVR. For a local playback test the RAM dispatch pointer 80011C70 was set to 80041A3C with the temporary instruction 34050001 at 80041A54 to select battle 1. Confirm English on the lower edge of the battle image, e.g. Your power... and the later line ATBATTLE.OVR:00030c. Restore by cold booting the unmodified test image.



The system width scanner at 80059694 originally failed to advance for unknown leads. At 80059708 and 80059724 the default branch now counts a two-byte glyph at 800596D4. The explicit newline and four-byte item paths remain. This uses existing code and the original delay slots. Unknown single-byte control codes on untested paths could still desynchronize scanning. Original hardware remains untested. Alternate records keep their offsets, but the new dimensions in formerly zero headers have no known live callers.



Build 0.3.4 places three aligned MIPS helpers following the row dictionary in the original common message range. The relocated common messages leave the first 324 bytes available. The routine at 80071C2C distinguishes proportional card glyphs by the scratch pointer. The row selector at 80071C98 uses odd ink indices to preserve overlapping strokes. The palette setup at 80071BCC shades only the 0421 ink and 4210 shadow pair and returns via DrawSync. The field tile keeps the native diagonal shadow at one pixel down and right. Other colors remain flat. No new framebuffer, CLUT, or VRAM allocation. Verify shading on hardware before assuming identical timing.


