# Greek character map proposal

Status: design proposal only; no charmap, renderer, or font graphics have been changed by this document.

## Base alphabet strategy

The Greek uppercase forms that can share the existing Latin uppercase tile without losing legibility are:

| Greek | Existing tile |
|---|---|
| Α | A |
| Β | B |
| Ε | E |
| Ζ | Z |
| Η | H |
| Ι | I |
| Κ | K |
| Μ | M |
| Ν | N |
| Ο | O |
| Ρ | P |
| Τ | T |
| Υ | Y |
| Χ | X |

This leaves 10 distinct uppercase glyphs and 25 lowercase glyphs (including final sigma), for 35 new base glyph designs. The English Latin mappings remain unchanged, so Pokémon species names continue to render in English.

The standard font has 24 unassigned tile IDs and six German-letter tile IDs with no occurrences in the scanned data/text literals. The extra font has 14 explicitly unused tiles in the loaded $63-$78 range. These are candidate locations, not yet approved assignments: the German slots and extra-font slots require compatibility checks across all relevant screens.

## Accent strategy

The renderer already has a Diacritic routine. It writes a small marker tile one tile row above the current text position without advancing the text cursor. The existing Japanese dakuten/handakuten codes use this behavior.

A promising Greek implementation is to:
1. Add an acute-tonos marker tile and a dedicated marker code.
2. Route that marker through the existing Diacritic placement routine.
3. Reuse the existing two-dot dakuten glyph for Greek dialytika, after verifying its visual fit.
4. Encode accented Greek letters as a marker followed by the corresponding base vowel in translation source.
5. Add a combined dialytika-tonos marker tile for the rare combined forms (ΐ and ΰ), or implement a safe two-marker composition if tilemap testing proves it works.

This avoids allocating a separate full-size font tile for every accented vowel. It also avoids consuming the current Japanese diacritic codes for unrelated purposes.

## Capacity estimate

- 34 distinct Greek base glyph designs after Latin-lookalike sharing.
- 24 unassigned standard-font tiles plus six currently unused German-letter tiles provide 30 standard-font candidates.
- 14 explicitly unused extra-font tiles are additional candidates where that font is loaded.
- Two or three small accent-marker tiles can cover tonos and dialytika variants, subject to runtime and layout tests.

The raw count suggests the design is feasible without changing the existing English alphabet or Pokémon names. It is not proof of correct rendering: the extra font's availability in battle, naming, menus, and Pokédex screens must be verified, and the 1bpp/2bpp tile art still needs to be drawn and tested.

## Required validation before integration

- Confirm every candidate tile is loaded in each screen where Greek appears.
- Preserve the seven contraction codes used 213 times in the scanned text literals.
- Preserve the two Japanese diacritic codes and all Japanese text behavior.
- Test accent placement on the first and second text rows, at line wraps, and near textbox borders.
- Test uppercase, lowercase, final sigma, tonos, dialytika, and combined accent forms.
- Verify that English Pokémon names, move names, item names, and all dynamic text buffers remain readable.
