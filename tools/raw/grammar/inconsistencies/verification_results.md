# QUL issue verification
Folder: /mnt/user-data/uploads

## Q1: Lemma rows attached to verse-end signs instead of words
**CONFIRMED**
lemma rows on verse-end signs: 3; stem rows on them: 0
- 2:275:46 (sign ٢٧٥) has lemma نَار; same-verse words with no lemma whose letters contain it: 42:ٱلنَّارِ ۖ
- 4:176:51 (sign ١٧٦) has lemma ضَلَّ; same-verse words with no lemma whose letters contain it: 46:تَضِلُّوا۟ ۗ
- 13:5:26 (sign ٥) has lemma نَار; same-verse words with no lemma whose letters contain it: 22:ٱلنَّارِ ۖ

## Q2: Lemmas attached to the wrong word (shifted two positions) in 9:74, 6:102, 2:148
**CONFIRMED**
- OK 9:74: lemma كَانَ belongs on word 27 يَكُ (which has NONE) but sits on word 29 لَّهُمْ ۖ (stem هُمْ)
- OK 6:102: lemma شَىْء belongs on word 10 شَىْءٍۢ (which has NONE) but sits on word 12 وَهُوَ (stem هُوَ)
- OK 2:148: lemma أَيْن belongs on word 7 أَيْنَ (which has NONE) but sits on word 9 تَكُونُوا۟ (stem تَكُونُ)
- OK 2:148: lemma كَانَ belongs on word 9 تَكُونُوا۟ (which has أَيْن) but sits on word 11 بِكُمُ (stem كُمُ)
  9:74 ayah-level lemma order: حَلَفْ اللَّه مَا قَالَ قَد قَالَ كَلِمَة كُفْر كَفَرَ بَعْد إِسْلَٰم هَمَّ مَا لَم يَنَالُ مَا نَقَمُ إِلَّا أَن أَغْنَىٰ اللَّه رَسُول مِن فَضْل إِن تَابَ كَانَ خَيْر إِن تَوَلَّىٰ عَذَّبَ اللَّه عَذَاب أَلِيم فِى دُّنْيَا آخِر مَا فِى أَرْض مِن وَلِىّ لَا نَصِير
  9:74 word-level lemma order: حَلَفْ اللَّه مَا قَالَ قَد قَالَ كَلِمَة كُفْر كَفَرَ بَعْد إِسْلَٰم هَمَّ مَا لَم يَنَالُ مَا نَقَمُ إِلَّا أَن أَغْنَىٰ اللَّه رَسُول مِن فَضْل إِن تَابَ خَيْر كَانَ إِن تَوَلَّىٰ عَذَّبَ اللَّه عَذَاب أَلِيم فِى دُّنْيَا آخِر مَا فِى أَرْض مِن وَلِىّ لَا نَصِير
  6:102 ayah-level lemma order: ذَٰلِك اللَّه رَبّ لَا إِلَٰه إِلَّا خَٰلِق كُلّ شَىْء عَبَدَ عَلَىٰ كُلّ شَىْء وَكِيل
  6:102 word-level lemma order: ذَٰلِك اللَّه رَبّ لَا إِلَٰه إِلَّا خَٰلِق كُلّ عَبَدَ شَىْء عَلَىٰ كُلّ شَىْء وَكِيل
  2:148 ayah-level lemma order: كُلّ وِجْهَة مُوَلِّي اسْتَبَقَ خَيْرَٰت أَيْن مَا كَانَ أَتَى اللَّه جَمِيع إِنّ اللَّه عَلَىٰ كُلّ شَىْء قَدِير
  2:148 word-level lemma order: كُلّ وِجْهَة مُوَلِّي اسْتَبَقَ خَيْرَٰت مَا أَيْن أَتَى كَانَ اللَّه جَمِيع إِنّ اللَّه عَلَىٰ كُلّ شَىْء قَدِير

## Q3: Words with no stem; stem displaced at 2:282:116/117
**CONFIRMED**
real words: 77,432; word->stem rows: 77,427; words without a stem: 5
- no stem: 2:181:4 مَا
- no stem: 2:282:117 تَفْعَلُوا۟
- no stem: 2:282:124 ٱللَّهُ ۗ
- no stem: 8:6:5 مَا
- no stem: 13:37:9 مَا
stems whose letters do not occur in their own word: 1 -> 2:282:116 وَإِن has stem تَفْعَلُ
2:282:116 -> تَفْعَلُ ; 2:282:117 -> NONE ; 2:282:124 -> NONE
stems never linked to any word: 5 ['بْنَ', 'لَّوِ', 'نِعِ', 'أَيَّ', 'إِ']
lemmas never linked to any word: 24

## Q4: بَعْدَ مَا (Tanzil 1.1 split) has no stem/lemma on the second word; lemma contains a space
**CONFIRMED**
- 2:181:3 بَعْدَ lemma='بَعْدَ مَا' stem='بَعْدَ' | 2:181:4 مَا lemma=NONE stem=NONE
- 8:6:4 بَعْدَ lemma='بَعْدَ مَا' stem='بَعْدَ' | 8:6:5 مَا lemma=NONE stem=NONE
- 13:37:8 بَعْدَ lemma='بَعْدَ مَا' stem='بَعْدَ' | 13:37:9 مَا lemma=NONE stem=NONE
lemma entries containing a space: [(4819, 'بَعْدَ مَا', 3)]; stem entries containing a space: [(11128, 'إِلْ يَاسِينَ', 1)]
Context: https://tanzil.net/docs/version_1.1_updates replaced بَعْدَمَا with بَعْدَ مَا in these three verses.

## Q5: No lemma مَن ("who"): every word spelled مَن is mapped to the preposition lemma مِن
**CONFIRMED**
lemma entries equal to 'مَن': 0; lemmas whose plain text is 'من': ['مِن', 'مَنَّ', 'مَنّ']
words spelled مَن/مَنْ/مَّن: 295 -> lemma counts {'مِن': 295}
ayah-lemma tokens equal to 'مَن': 871

## Q6: words_count / uniq_words_count are NULL in stems and lemmas (docs show them populated)
**CONFIRMED**
stems: words_count NULL in 12,113/12,113; uniq_words_count NULL in 12,113/12,113
lemmas: words_count NULL in 4,817/4,817; uniq_words_count NULL in 4,817/4,817
roots: words_count NULL in 0/1,642; uniq_words_count NULL in 0/1,642

## Q7: Ayah-level stem lists do not have one stem per word (docs: one stem per word)
**CONFIRMED**
ayah-stem columns: ['verse_key', 'text']
verses whose ayah-level stem count differs from the number of words: 435
- 16:1: أَتَىٰٓ أَمْرُ اللَّهِ لَا تَسْتَعْجِلُ سُبْحَٰنَ تَعَٰلَىٰ عَ مَّا يُشْرِكُ
- 78:1: عَ مَّ يَتَسَآءَلُ
- 2:3 (8 words): الَّذِينَ يُؤْمِنُ غَيْبِ يُقِيمُ صَّلَوٰةَ مِ مَّا رَزَقْ يُنفِقُ
first mismatches (verse, ayah-level stems, word-level stem rows, words): [('2:3', 9, 8, 8), ('2:11', 12, 11, 11), ('2:14', 17, 16, 16), ('2:23', 21, 20, 20), ('2:36', 20, 19, 19), ('2:61', 60, 59, 59)]

## Q8: word-root.db stores the same kind of root with different letter spacing
**CONFIRMED**
root spacing formats: {'3 spaces': 637, '1 space': 1005}
examples: ['ث   و   ي', 'ض ف د ع', 'ق د س'] ... ['ث   و   ي', 'ر   س   و', 'ش   ط   ط']

## Q9: Imlaei WBW (with diacritics) has different word boundaries at 71:2
**CONFIRMED**
locations where Imlaei WBW differs from Imlaei-simple WBW (consonants): 5
- 71:2:2: imlaei يَا | imlaei-simple يا قوم | uthmani-simple يـقوم
- 71:2:3: imlaei قَوْمِ | imlaei-simple اني | uthmani-simple انى
- 71:2:4: imlaei إِنِّي | imlaei-simple لكم | uthmani-simple لكم
- 71:2:5: imlaei لَكُمْ | imlaei-simple نذير | uthmani-simple نذيرۭ
- 71:2:6: imlaei نَذِيرٌ مُّبِينٌ | imlaei-simple مبين | uthmani-simple مبين

## Q10: Tanzil 1.1 بَعْدَ مَا applied in some QUL files but not in others
**CONFIRMED**
- uthmani.json: ['split', 'split', 'split']
- indopak-nastaleeq.json: ['split', 'split', 'split']
- imlaei-script-ayah-by-ayah.json: ['joined', 'joined', 'joined']
- uthmani-simple.json: ['joined', 'joined', 'joined']
- imlaei-simple_1.json: ['joined', 'joined', 'joined']

## Q11: IndoPak WBW stores two words as private-use glyph codes
**CONFIRMED**
2 word(s) stored as glyph codes
- 18:19:34: indopak \uf658 | uthmani وَلْيَتَلَطَّفْ | imlaei وَلْيَتَلَطَّفْ
- 73:20:8: indopak \uf666 | uthmani ثُلُثَىِ | imlaei ثُلُثَيِ

## Q12: Different editions inside one script: WBW vs ayah-level characters (question to QUL)
**CONFIRMED**
Uthmani:        U+06ED: ayah 99 / WBW 4,807, U+06E2: ayah 510 / WBW 2,445, U+06DE: ayah 199 / WBW 199, U+06E9: ayah 15 / WBW 15
Uthmani simple: U+0621: ayah 3,059 / WBW 0, U+0640: ayah 495 / WBW 6,736, U+06DE: ayah 1 / WBW 199
Imlaei simple:  U+0626: ayah 1,182 / WBW 0, U+0624: ayah 673 / WBW 0, U+06DE: ayah 0 / WBW 199

## Q13: WBW JSON objects are not stored in id/location order
**CONFIRMED**
first ids in file order: [1, 2, 3, 4, 5, 37, 38, 6440, 6441, 10121]
ids sequential when sorted by location: True

Expected / documented behaviour (NOT reported as issues):
- WBW entries 83,668 = 77,432 words + 6,236 verse-end signs
- words without a lemma: 4,925 (6.36%) (docs: ~72,500 lemmatised; letters/pronouns excluded)
- words without a root: 27,134 (particles/pronouns have none)
- ayah-lemma.db: 20 verses have no row (mostly disconnected-letter openings)
- ayah-root.db: 22 verses have no row (mostly disconnected-letter openings)
- Imlaei WBW entries holding two lettered words (e.g. يَا أَيُّهَا): 367