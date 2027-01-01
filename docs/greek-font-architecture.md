# Greek text renderer: implementation design

## Verified renderer behavior

The English build includes `constants/charmap.asm` globally from `includes.asm`. Ordinary text bytes at or above `FIRST_REGULAR_TEXT_CHAR` ($60) are written directly as tile IDs by `PlaceString` in `home/text.asm`. Bytes below $60 are interpreted as text-engine commands, Japanese diacritic/kana handling, or other special control values.

The standard font loader copies exactly 128 1bpp tiles into `vTiles1`, corresponding to the $80-$FF character range. The extra 2bpp font is loaded into `vTiles2` at $63-$78; battle and naming/stat screens have additional, context-dependent tile layouts. Consequently, a Greek byte mapping alone cannot create Greek glyphs.

## Constraints for a correct Greek implementation

1. Preserve every control byte and every text macro command. Do not assign Greek letters to values below $60.
2. Preserve English letters used by Pokémon species, move, item, trainer, and player-entered names. These are rendered by the same general string printer, so replacing the standard Latin alphabet globally would corrupt names.
3. Preserve the special glyphs and UI tiles used by battle, textbox frames, naming screens, stats, and the Pokégear.
4. Support Greek lowercase and uppercase, tonos, and final sigma. Accented characters should be composed only after confirming the available diacritic path and tile behavior.
5. Keep line lengths within the 18-character textbox interior and audit all fixed-width menu/name-entry tables separately.

## Renderer finding

`home/text.asm:PlaceString` currently writes regular glyph bytes directly to the tilemap. Its special diacritic handling is designed around the Japanese dakuten/handakuten path and cannot simply be assumed to support Greek tonos. A proper solution needs an explicit, collision-free Greek glyph path and a way to retain the Latin glyph set for Pokémon and other proper names.

## Implementation gate

Do not bulk-translate game text until the following proof is complete:

- a documented byte-to-glyph map with no control-code collisions;
- a glyph sheet whose generated tile order matches the map;
- a deliberate Latin-name rendering strategy;
- verified normal, battle, menu, naming, and Pokédex font loading;
- a successful RGBDS 1.0.5 build and an in-game screenshot or equivalent emulator check.

## First translation scope after the proof

Start with a small, reversible batch of common interaction strings (obtaining an item, healing, and basic prompts). Preserve all `text_ram`, `text_decimal`, `text_start`, `line`, `cont`, `para`, `prompt`, and `done` directives exactly in meaning. Translate map dialogue only after this common-string batch is validated.
