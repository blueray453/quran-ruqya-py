# Morphology and script data: misplaced lemmas/stems, missing mappings, empty count columns and script inconsistencies

Hi QUL team, thank you for the resource. While joining the morphology databases to the word-by-word (WBW) scripts by `surah:ayah:word`, I found the problems below. Each one is reproducible with the attached script `verify_qul_issues.py` (standard library only), which prints the evidence for every item. I'm happy to split this into separate issues if you prefer.

## Files checked
- Downloaded from https://qul.tarteel.ai/resources on `<DOWNLOAD DATE>` (please re-check against the current export):
  - Morphology: `word-stem.db`, `word-lemma.db`, `word-root.db`, `ayah-stem.db`, `ayah-lemma.db`, `ayah-root.db`
  - Scripts, word by word: `uthmani-wbw.json`, `imlaei-wbw.json`, `indopak-nastaleeq-wbw.json`, `uthmani-simple-wbw.json`, `imlaei-simple.json`
  - Scripts, ayah by ayah: `uthmani.json`, `imlaei-script-ayah-by-ayah.json`, `indopak-nastaleeq.json`, `uthmani-simple.json`, `imlaei-simple_1.json`
- Reference numbers: each WBW file has 83,668 entries = 77,432 words + 6,236 verse-end signs. Word counts per verse are identical across all WBW files.

Everything below is data I could check directly; I did not assume which source is authoritative.

---

## A. Morphology data errors

### 1. Lemma rows attached to verse-end signs
`lemma_words` has three rows whose `word_location` is the verse-end sign, not a word. The word that should carry the lemma has none.

| Row | Sign | Lemma on the sign | Word that has no lemma |
|---|---|---|---|
| `13:5:26` | ٥ | نَار | `13:5:22` ٱلنَّارِ |
| `2:275:46` | ٢٧٥ | نَار | `2:275:42` ٱلنَّارِ |
| `4:176:51` | ١٧٦ | ضَلَّ | `4:176:46` تَضِلُّوا۟ |

### 2. Lemmas shifted two positions onto the wrong word
Lemma sequences differ from the ayah-level lemma lists in these verses, and the lemma sits on a word that does not contain it:

| Verse | Lemma | Belongs on | Sits on |
|---|---|---|---|
| 9:74 | كَانَ | word 27 يَكُ (no lemma) | word 29 لَّهُمْ (stem هُمْ) |
| 6:102 | شَىْء | word 10 شَىْءٍ (no lemma) | word 12 وَهُوَ (stem هُوَ) |
| 2:148 | أَيْن | word 7 أَيْنَ (no lemma) | word 9 تَكُونُوا۟ |
| 2:148 | كَانَ | word 9 تَكُونُوا۟ (has أَيْن) | word 11 بِكُمُ (stem كُمُ) |

The ayah-level order in 9:74 is `… تَابَ كَانَ خَيْر …` but the word-level order is `… تَابَ خَيْر كَانَ …`.

### 3. Words without a stem, and a displaced stem
Docs say every word has exactly one stem. `stem_words` has 77,427 rows for 77,432 words. Words with no stem:
- `2:181:4`, `8:6:5`, `13:37:9` (the `مَا` of `بَعْدَ مَا`, see item 4)
- `2:282:117` تَفْعَلُوا۟: word `2:282:116` (وَإِن) carries the stem `تَفْعَلُ`, which belongs to word 117
- `2:282:124` ٱللَّهُ: no row at all (neighbours 123 and 125 are correct)

Also unused: 5 stems are not linked to any word (`بْنَ`, `لَّوِ`, `نِعِ`, `أَيَّ`, `إِ`) and 24 lemmas are not linked to any word.

### 4. `بَعْدَ مَا`: second word has no stem or lemma, and the lemma contains a space
Tanzil 1.1 replaced `بَعْدَمَا` with `بَعْدَ مَا` in 2:181, 8:6 and 13:37 (https://tanzil.net/docs/version_1.1_updates). The WBW files split it into two words, but:
- the first word (`2:181:3`, `8:6:4`, `13:37:8`) has the single lemma `بَعْدَ مَا` (lemma id 4819, used by exactly these three words);
- the second word (`2:181:4`, `8:6:5`, `13:37:9`) has no stem and no lemma.

The stems after these words are aligned correctly. Similarly, the stem `إِلْ يَاسِينَ` (id 11128) contains a space. These are the only stem or lemma entries with a space.

### 5. No lemma مَن ("who"): all such words map to the preposition مِن
`word-lemma.db` has no lemma `مَن`. All 295 words spelled exactly `مَن`, `مَنْ` or `مَّن` map to the lemma `مِن`, while `ayah-lemma.db` contains 871 `مَن` tokens. The lemma texts `مِن`, `مَنَّ` and `مَنّ` share `text_clean` = `من`.

### 6. Count columns are empty
In my files `words_count` and `uniq_words_count` are NULL in every row of `stems` (12,113) and `lemmas` (4,817), but filled in `roots`. The documentation pages for these resources show the columns populated (for example 122 words for lemma 841).

### 7. Ayah-level stem lists do not have one stem per word
In 435 verses the ayah-level stem list has a different number of tokens than the verse has words. Contracted words are split in two at ayah level, but one stem per word at word level:
- `2:3` وَمِمَّا becomes `مِ مَّا`
- `16:1` عَمَّا becomes `عَ مَّا`
- `78:1` عَمَّ becomes `عَ مَّ`

Is this intended? The docs I read describe one stem per word. The ayah-level tables also name the key column `verse_key`, while the docs I read call it `ayah_key`.

### 8. Root spelling uses two formats
`word-root.db` stores roots with one space between letters in 1,005 entries (`ق د س`) and three spaces in 637 entries (`ر   س   و`).

---

## B. Script data inconsistencies

### 9. Imlaei WBW (with diacritics): different word boundaries at 71:2
Words 2–6 hold different words than `imlaei-simple.json`, the Uthmani WBW files and the morphology data:

| Location | `imlaei-wbw.json` | `imlaei-simple.json` |
|---|---|---|
| 71:2:2 | يَا | يا قوم |
| 71:2:3 | قَوْمِ | اني |
| 71:2:4 | إِنِّي | لكم |
| 71:2:5 | لَكُمْ | نذير |
| 71:2:6 | نَذِيرٌ مُّبِينٌ | مبين |

### 10. Tanzil 1.1 applied in some files and not in others
`بَعْدَ مَا` (split, Tanzil 1.1) is in `uthmani.json`, `indopak-nastaleeq.json` and all WBW files. The old joined form `بَعْدَمَا` is still in `imlaei-script-ayah-by-ayah.json`, `uthmani-simple.json` and `imlaei-simple_1.json`.

### 11. Question: IndoPak WBW stores two words as glyph codes
`18:19:34` is `\uf658` and `73:20:8` is `\uf666` in `indopak-nastaleeq-wbw.json`. The other scripts have the words وَلْيَتَلَطَّفْ and ثُلُثَيِ. Is this intended (font-specific glyphs) and documented?

### 12. Question: WBW and ayah files differ in characters within the same script
- Uthmani: U+06ED appears 99 times in the ayah file and 4,807 in the WBW file; U+06E2 appears 510 and 2,445 times.
- Uthmani simple: the ayah file has 3,059 hamza letters (U+0621) and the WBW has none; tatweel appears 495 and 6,736 times.
- Imlaei simple: the ayah file has 1,182 ئ and 673 ؤ and the WBW has none.

Are these different editions by design? A note in the docs would help users who join the files.

### 13. Minor: WBW JSON order
Objects are not stored in id order (first ids: 1, 2, 3, 4, 5, 37, 38, 6440 …). Sorting by location restores ids 1…83,668.

---

## Not reported (documented or expected)
About 4,925 words have no lemma (6.36%), about 27,134 words have no root, `ayah-lemma` and `ayah-root` have no row for 20 and 22 verses (mostly disconnected-letter openings), and `stem_words` rows are not stored in Quran order.

## Reproduce
```
python verify_qul_issues.py <folder with the files>
```
Each check prints CONFIRMED, NOT REPRODUCED or SKIPPED with the evidence. Thank you for taking a look.
