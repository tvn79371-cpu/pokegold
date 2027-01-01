# Greek font capacity audit

## Verified layout

- The standard font loader copies 128 1bpp tiles into VRAM tile IDs $80-$FF.
- The standard-font section of constants/charmap.asm currently assigns 102 of those byte values.
- The 26 currently unassigned byte values are:
  $BA-$BF, $C6-$CF, $D7-$DE, and $E4-$E5.
- None of the 67 Greek glyphs audited by tools/greek_font_inventory.py currently has a standard-font mapping.
- The existing English alphabet, digits, punctuation, and the special é glyph must remain usable. Pokémon species names are still required to render in English.

## Consequence

A Greek charmap can use the 26 unassigned standard-font slots without immediately displacing an existing standard-font mapping. That is not enough to assign every Greek uppercase, lowercase, tonos, and diaeresis form as a separate tile. Reusing Latin-shaped uppercase glyphs and/or designing a compact accent strategy must be evaluated before changing the map.

The unused German-letter slots and the apostrophe-contraction slots are not assumed to be free: their use in source text must be audited before any reassignment. The extra-font and battle-font ranges are also context-dependent and are not treated as general-purpose capacity.

## Safe implementation order

1. Audit actual use of the existing German and contraction mappings.
2. Design a complete Greek/Latin glyph map, explicitly preserving English Pokémon names.
3. Draw and encode the glyph tiles in the correct standard-font order.
4. Verify the normal, battle, menu, naming, and Pokédex font loaders.
5. Build with RGBDS and test the ROM in an emulator before integrating the translation batch.

This document is an implementation audit, not a claim that Greek glyphs have been added to the ROM.
