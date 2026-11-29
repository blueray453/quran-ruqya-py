# WBW and annotation consistency report

## 1. Word-by-word files

| Script | Entries | Entries with letters (words) | Entries without letters | Verses |
|---|---|---|---|---|
| imlaei | 83,668 | 77,432 | 6,236 | 6236 |
| uthmani | 83,668 | 77,432 | 6,236 | 6236 |
| indopak | 83,668 | 77,430 | 6,238 | 6236 |

**Reading:** an entry is one location `surah:ayah:word`. Every verse ends with one extra entry that is the verse-end sign (a number such as ٢ in Imlaei/Uthmani, a glyph code in IndoPak). So entries = real words + 6,236 verse-end signs.

- Same location keys in all WBW files: **True**
- Verses whose word count differs between scripts: **0**
- imlaei: non-contiguous word numbers in 0 verses; verses where the sign-only entry is not exactly the last entry: 0
- uthmani: non-contiguous word numbers in 0 verses; verses where the sign-only entry is not exactly the last entry: 0
- indopak: non-contiguous word numbers in 0 verses; verses where the sign-only entry is not exactly the last entry: 2
- `id` follows location order but the JSON object is not stored in that order (first ids: [1, 2, 3, 4, 5, 37, 38, 6440]). Always sort by location, never by file order.

## 2. Why 'word counts' differ between files

Three different things get called a word count:
| Script | WBW entries | Real words (entries − verse-end signs) | Entries with an attached waqf sign | Entries holding 2+ lettered parts | Space-separated tokens in ayah file | …of which have letters |
|---|---|---|---|---|---|---|
| imlaei | 83,668 | 77,432 | 4,566 | 367 | 82,161 | 77,797 |
| uthmani | 83,668 | 77,432 | 4,575 | 2 | 82,011 | 77,433 |
| indopak | 83,668 | 77,432 | 5,227 | 2 | 88,898 | 77,432 |

**Reading:** the annotation databases use the WBW *real words* (same number in every script). Space-separated tokens differ because (a) waqf signs are separate tokens in the ayah files but are attached inside the WBW entry, (b) the Imlaei file writes vocatives and similar as two tokens (يَا أَيُّهَا, يَا قَوْمِ…) while its WBW treats them as one word, (c) IndoPak adds many sign/format tokens.

## 3. WBW text vs ayah-level text (same script)

| Script | Same characters (ignoring spaces and verse numbers)? | Largest differences |
|---|---|---|
| imlaei | no | U+06DE ayah=0 wbw=199; U+06E9 ayah=0 wbw=15; U+064E ayah=121,438 wbw=121,436; U+0627 ayah=43,542 wbw=43,543 |
| uthmani | no | U+06ED ayah=99 wbw=4,807; U+06E2 ayah=510 wbw=2,445; U+0653 ayah=5,376 wbw=5,373; U+0622 ayah=0 wbw=3 |
| indopak | yes | — |

Note: digits are excluded (the WBW file carries the verse number; the ayah file does not). A mismatch such as U+06ED / U+06E2 means the two files follow different editions of the same script.

## 4. Word-level annotation coverage

| Type | Link rows | Duplicate locations | Locations not in WBW | Attached to verse-end sign | Real words with no annotation | Links to unknown parent | Parent rows never linked | words_count NULL |
|---|---|---|---|---|---|---|---|---|
| stem | 77,427 | 0 | 0 | 0 | 5 (0.01%) | 0 | 5 | 12113/12113 |
| lemma | 72,510 | 0 | 0 | 3 | 4,925 (6.36%) | 0 | 24 | 4817/4817 |
| root | 50,298 | 0 | 0 | 0 | 27,134 (35.04%) | 0 | 0 | 0/1642 |

**Reading:** roots are expected to be missing for particles and pronouns (≈35% of words), and lemmas for some particles/pronouns and the disconnected letters. Stems should cover every word.
- Root spelling formats in word-root.db: {'single-space': 1005, 'triple-space': 637} (same letters, different spacing: normalise before comparing).
- Word without stem: `2:181:4` مَا
- Word without stem: `2:282:117` تَفْعَلُوا۟
- Word without stem: `2:282:124` ٱللَّهُ ۗ
- Word without stem: `8:6:5` مَا
- Word without stem: `13:37:9` مَا
- lemma on verse-end sign: `13:5:26` (٥) → نَار  — expected on the previous real word.
- lemma on verse-end sign: `2:275:46` (٢٧٥) → نَار  — expected on the previous real word.
- lemma on verse-end sign: `4:176:51` (١٧٦) → ضَلَّ  — expected on the previous real word.

## 5. Ayah-level vs word-level annotations


Most frequent lemma disagreements (ayah-level → word-level), same-length verses only:
- مَن → مِن ×442 (e.g. `16:2:7` مَن)
- خَلْق → خَلَقَ ×33 (e.g. `67:3:9` خَلْقِ)
- كَانَ → خَيْر ×1 (e.g. `9:74:28` خَيْرًۭا)
- خَيْر → كَانَ ×1 (e.g. `9:74:29` لَّهُمْ ۖ)
- شَىْء → عَبَدَ ×1 (e.g. `6:102:11` فَٱعْبُدُوهُ ۚ)
- عَبَدَ → شَىْء ×1 (e.g. `6:102:12` وَهُوَ)
| Type | Verses missing at ayah level | Which | Verses with different token count | Same count, different content | Disagreeing tokens |
|---|---|---|---|---|---|
| stem | 0 |  | 436 | 0 | 0 |
| lemma | 20 | 2:1, 3:1, 7:1, 19:1, 20:1, 26:1 … | 1415 | 419 | 490 |
| root | 22 | 2:1, 3:1, 7:1, 19:1, 20:1, 26:1 … | 324 | 0 | 0 |

**Reading:** ayah-level lists are not just the word-level lists joined. In the stem data, words made of prefix + stem (e.g. عَمَّا) appear as two tokens at ayah level but only one stem at word level.

## 6. Summary of findings

Issue rows written to annotation_issues.csv: 1,198  ({'medium': 12, 'info': 2, 'low': 1181, 'high': 3}). Counts by check:
- ayah_vs_word_stem_count: 400
- ayah_vs_word_lemma_count: 400
- ayah_vs_word_root_count: 324
- annotation_never_used: 29
- ayah_vs_word_lemma_content: 17
- text_edition_mismatch: 16
- word_without_annotation: 5
- annotation_on_verse_end_sign: 3
- wbw_pua_word: 2
- token_vs_word: 2