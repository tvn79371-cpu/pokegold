# Greek localization engineering plan

## Scope and compatibility requirements

- Target: the existing Pokémon Gold disassembly, on branch `greek-translation`.
- Preserve Pokémon species names in English.
- Preserve all text-engine control tokens, RAM substitutions, banked text pointers, and existing gameplay behavior.
- Treat translated strings as unverified until they assemble and are reviewed in an emulator.

## Confirmed source architecture

- `includes.asm` includes `constants/charmap.asm` before the project macros and constants.
- The English font is not UTF-8. Source strings are encoded by RGBDS charmap declarations.
- `gfx/font.asm` includes prebuilt binary assets:
  - `gfx/font/font.1bpp`
  - `gfx/font/font_extra.2bpp`
  - `gfx/font/font_battle_extra.2bpp`
- `engine/gfx/load_font.asm` loads the standard 128-tile font from character slot $80, and separately loads extra-font and battle-font ranges into VRAM.
- The PNG sources are converted to 1bpp/2bpp assets by the repository graphics build rules. Editing only `charmap.asm` cannot create visible Greek glyphs.
- ROM builds require RGBDS tools and the repository's C helper tools; the normal Gold target is `make gold`.

## Important constraints discovered

1. The text control-byte range is not free. Values such as $16, $1f, $22, $24, $25, $38, $3f, $4a, $4b, $4c, $4e-$5f have control or runtime-placeholder meanings.
2. $60-$62 are used for the solid-black tile, up-arrow, and phone icon.
3. $63-$78 are part of the extra-font load range. Some are labelled unused bold letters, but the whole range must be checked against UI and battle use before repurposing it.
4. The low-byte Japanese kana mappings are not proof of spare capacity. A candidate Greek mapping must be checked against every text source and every code path that can render those values.
5. The previous draft map is therefore a hypothesis only. It must not be installed as-is until glyph loading, byte collisions, and runtime usage are verified.

## Implementation sequence

1. Inventory all text source files and identify every use of low-byte Japanese glyphs and special control tokens.
2. Trace the font loading paths for normal dialogue, menus, battle, naming screens, and stats screens.
3. Select a collision-free Greek encoding and document the byte-to-glyph map.
4. Draw the Greek glyphs in the correct source PNG sheets, respecting tile dimensions, bit depth, and tile ordering.
5. Update charmap declarations and font loading only where required; preserve reserved control bytes.
6. Translate text in small source-controlled batches. Keep placeholders and macro/control sequences byte-for-byte intact.
7. Run static checks for missing glyphs, accidental control-byte use, string length, and untranslated English text.
8. Build the Gold ROM with the pinned RGBDS toolchain; fix all assembler/linker warnings and errors.
9. Test menus, dialogue, battle, naming, Pokédex, and save/load behavior in an emulator.
10. Produce a patch only after confirming the exact base ROM checksum and testing the patch.

## Current status

- The `greek-translation` branch exists.
- Repository source files and font-loading code have been inspected.
- Earlier translation CSVs and a proposed charmap exist as working material, not integrated game code.
- No Greek glyph assets have yet been integrated.
- No translated ROM or patch has been built or emulator-tested.

## Next technical gate

Do not begin bulk text replacement yet. First finish the byte-usage and font-loading audit, then implement and build a tiny proof of concept containing representative Greek glyphs (including accented vowels and final sigma). This isolates the most failure-prone part before translating thousands of strings.
