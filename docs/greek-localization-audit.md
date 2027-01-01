# Greek localization audit — source inventory

## Repository and build baseline

- Work branch: `greek-translation`.
- Source baseline: the existing pret/pokegold repository; no project-wide replacement or rebase is intended.
- Required RGBDS version: `1.0.5` (from `.rgbds-version`).
- Gold build target: `make gold`.
- The upstream CI builds with RGBDS 1.0.5 on Linux and macOS. Its push trigger is restricted to `master`, while pull requests are built on either branch.

## Text-bearing source inventory

The recursive repository tree contains these dedicated text sources:

- `data/text/battle.asm`
- `data/text/common.asm`, `common_1.asm`, `common_2.asm`, `common_3.asm`
- `data/text/dakutens.asm`
- `data/text/mail_input_chars.asm`
- `data/text/name_input_chars.asm`
- `data/text/std_text.asm`
- `data/text/unused_gen1_trainer_names.asm`
- `data/text/unused_sweet_honey.asm`

Map scripts also contain dialogue and event text. They must be included in the eventual extraction/coverage report; translating only `data/text/` would be incomplete.

## Font pipeline confirmed

- `gfx/font.asm` includes the generated binary font assets.
- `gfx/font/font.png` is the standard 1bpp sheet; `font_extra.png` and `font_battle_extra.png` are 2bpp sheets.
- `engine/gfx/load_font.asm` loads the standard 128-tile range beginning at character slot $80, and separately loads extra and battle font ranges.
- The Makefile converts PNG sources into the binary assets. A charmap-only edit cannot render Greek letters.
- Some character slots are control codes, placeholders, UI icons, frame tiles, or special battle glyphs. Reusing them without a full call-site audit can break text flow or interface graphics.

## Encoding decision: not approved yet

The earlier proposed Greek byte map is retained as a research hypothesis only. It must not be copied into `constants/charmap.asm` as-is. In particular, a byte that looks unused in the visible English charmap may still be interpreted by the text engine or used by an alternate font-loading path. The mapping needs a complete source and runtime audit before implementation.

## Safe implementation gate

Before bulk translation:

1. Inventory all script/text-bearing files, including map scripts and generated/dynamic text.
2. Trace every font-loading path and identify the exact tile slots available in normal, battle, menu, naming, and stats contexts.
3. Produce a collision-checked Greek encoding table, including tonos, diaeresis if needed, and final sigma.
4. Edit the PNG glyph sheets and confirm the generated 1bpp/2bpp tile ordering.
5. Add a tiny proof-of-concept string and build it with RGBDS 1.0.5.
6. Only after that succeeds, translate text in reviewable batches while preserving all control tokens and RAM placeholders.

## Current verified status

- Branch created and an engineering-constraints note committed.
- Repository tree inspected: 4,471 entries; the recursive tree was not truncated.
- Dedicated text sources and font assets identified.
- No Greek glyph sheet, production charmap, translated source text, ROM, or patch has been committed.
- No local RGBDS build or emulator test has been performed in this environment.

This audit intentionally records verified facts and gates; it does not claim that a playable Greek ROM exists.
