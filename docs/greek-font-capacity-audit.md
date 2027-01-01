# Greek font capacity audit

## Verified layout

- The standard font loader copies 128 1bpp tiles into VRAM tile IDs $80-$FF.
- The standard-font section of constants/charmap.asm currently assigns 102 of those byte values.
- The 24 genuinely unassigned byte values are:
  $BA-$BF, $C6-$CF, and $D7-$DE. The apparent gaps $E4-$E5 are not free: they are the handakuten and dakuten glyphs used by the Japanese text renderer.
- The six German-letter mappings occupy $C0-$C5. A source scan of all 953 literal `text` strings in `data/text` found zero uses of Ä, Ö, Ü, ä, ö, or ü. The same scan found 213 uses of the seven apostrophe contraction tokens (`'d`, `'l`, `'m`, `'r`, `'s`, `'t`, `'v`), so those contraction mappings must be preserved unless their source strings are deliberately rewritten.
- The same scan of `data/maps` found no literal `text` strings.
- The inventory distinguishes 49 base Greek letters (24 uppercase and 25 lowercase, including final sigma) from 20 accented forms that can be composed using marker tiles. Fourteen uppercase forms can reuse visually matching Latin tiles; the remaining 35 base forms need new glyph artwork.
- The existing English alphabet, digits, punctuation, and the special é glyph must remain usable. Pokémon species names are still required to render in English.

## Consequence

A Greek charmap can use the 24 unassigned standard-font slots without immediately displacing an existing standard-font mapping. The six German-letter slots are additional candidates because none of those glyphs appears in the scanned game text literals; repurposing them would still require checking all non-text code and the German charmap's intended compatibility. Together these provide up to 30 candidate standard-font slots (24 gaps plus six unused German-letter mappings), not a complete standalone mapping for every Greek uppercase, lowercase, tonos, and diaeresis form. Reusing Latin-shaped uppercase glyphs and/or designing a compact accent strategy must be evaluated before changing the map.

The unused German-letter slots and the apostrophe-contraction slots are not assumed to be free: their use in source text must be audited before any reassignment. The extra-font and battle-font ranges are also context-dependent and are not treated as general-purpose capacity.

## Safe implementation order

1. Audit actual use of the existing German and contraction mappings.
2. Design a complete Greek/Latin glyph map, explicitly preserving English Pokémon names.
3. Draw and encode the glyph tiles in the correct standard-font order.
4. Verify the normal, battle, menu, naming, and Pokédex font loaders.
5. Build with RGBDS and test the ROM in an emulator before integrating the translation batch.

This document is an implementation audit, not a claim that Greek glyphs have been added to the ROM.

## Diacritic rendering opportunity

The existing text renderer recognizes the Japanese dakuten and handakuten codes before ordinary glyph placement. Its `Diacritic` routine places a small diacritic tile one tile row above the current character position. This is a potential foundation for Greek tonos and diaeresis, but it is not yet a working Greek accent implementation: a dedicated encoding/decoder path and tests are needed to avoid affecting Japanese text and to verify line layout and text-box boundaries.

The current extra font has 14 explicitly unused glyph slots in the range loaded by `_LoadFontsExtra` (including unused bold letters and kana placeholders). Those slots may provide additional base-letter capacity, but they must be checked against every font-loading context before assignment.
