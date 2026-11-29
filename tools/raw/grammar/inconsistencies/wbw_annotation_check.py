#!/usr/bin/env python3
"""
wbw_annotation_check.py
Consistency checker for Quran word-by-word (WBW) text files and the stem / lemma /
root SQLite annotation databases.

Usage:  python wbw_annotation_check.py [folder] [output_folder]

Expects in the folder (names matched loosely):
  *imlaei*wbw*.json, *uthmani*wbw*.json, *indopak*wbw*.json     (word-by-word text)
  word-stem.db, word-lemma.db, word-root.db                      (per word location)
  ayah-stem.db, ayah-lemma.db, ayah-root.db                      (per verse)
Optional ayah-level text: imlaei-script-ayah-by-ayah.json, uthmani.json, indopak-nastaleeq.json

Outputs: annotation_report.md, annotation_issues.csv
No third-party packages needed.
"""
import collections, csv, json, re, sqlite3, sys
from pathlib import Path

LET = re.compile("[\u0621-\u064A\u0671]")           # has an Arabic letter
PUA = re.compile("[\ue000-\uf8ff]")
folder = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
out = Path(sys.argv[2]) if len(sys.argv) > 2 else folder
out.mkdir(parents=True, exist_ok=True)
issues, md = [], []                                   # issues rows: (check, severity, location, detail)

def sl(loc): return [int(p) for p in loc.split(":")]
def H(t): md.append(f"\n## {t}\n")
def P(t=""): md.append(t)
def issue(check, sev, loc, detail): issues.append((check, sev, loc, detail))
def find(*words):
    for p in sorted(folder.glob("*.json")):
        if all(w in p.name.lower() for w in words): return p
def table(head, rows):
    P("| " + " | ".join(head) + " |"); P("|" + "---|" * len(head))
    for r in rows: P("| " + " | ".join(str(x) for x in r) + " |")

# ------------------------------------------------------------------ load WBW
WBW = {}
for s in ("imlaei", "uthmani", "indopak"):
    p = find(s, "wbw")
    if p: WBW[s] = json.loads(p.read_text(encoding="utf-8-sig"))
if not WBW: sys.exit("No *-wbw.json files found")
ref = "uthmani" if "uthmani" in WBW else next(iter(WBW))
R = WBW[ref]
verse_of = lambda loc: loc.rsplit(":", 1)[0]
words_by_verse = collections.defaultdict(list)
for loc in R: words_by_verse[verse_of(loc)].append(loc)
for v in words_by_verse: words_by_verse[v].sort(key=sl)
markers = {l for l, v in R.items() if not LET.search(v["text"])}
real = [l for l in R if l not in markers]

P("# WBW and annotation consistency report")
H("1. Word-by-word files")
rows = []
for s, d in WBW.items():
    pa = collections.Counter(verse_of(l) for l in d)
    nm = [l for l, v in d.items() if not LET.search(v["text"])]
    rows.append([s, f"{len(d):,}", f"{len(d)-len(nm):,}", f"{len(nm):,}", len(pa)])
table(["Script", "Entries", "Entries with letters (words)", "Entries without letters", "Verses"], rows)
P(f"\n**Reading:** an entry is one location `surah:ayah:word`. Every verse ends with one extra entry that is the "
  f"verse-end sign (a number such as ٢ in Imlaei/Uthmani, a glyph code in IndoPak). So entries = real words + {len(markers):,} verse-end signs.")
same_keys = len({frozenset(d) for d in WBW.values()}) == 1
cnts = {s: collections.Counter(verse_of(l) for l in d) for s, d in WBW.items()}
unequal = [v for v in cnts[ref] if len({c[v] for c in cnts.values()}) > 1]
P(f"\n- Same location keys in all WBW files: **{same_keys}**")
P(f"- Verses whose word count differs between scripts: **{len(unequal)}**")
for s, d in WBW.items():
    byv = collections.defaultdict(list)
    for l, v in d.items(): byv[verse_of(l)].append((int(v["word"]), v["text"]))
    gaps = [v for v, ws in byv.items() if sorted(i for i, _ in ws) != list(range(1, len(ws) + 1))]
    mid = [(v, [i for i, t in sorted(ws) if not LET.search(t)][:3]) for v, ws in byv.items()
           if [i for i, t in sorted(ws) if not LET.search(t)] != [len(ws)]]
    P(f"- {s}: non-contiguous word numbers in {len(gaps)} verses; verses where the sign-only entry is not exactly the last entry: {len(mid)}")
    for v, idx in mid:
        for i in idx:
            if i != len(byv[v]):
                t = dict(byv[v])[i]
                issue("wbw_pua_word", "medium", f"{v}:{i}", f"{s}: word stored as private-use glyph code {t.encode('unicode_escape').decode()} "
                      f"(other scripts: {', '.join(WBW[o][f'{v}:{i}']['text'] for o in WBW if o != s)})")
P(f"- `id` follows location order but the JSON object is not stored in that order (first ids: {[v['id'] for v in list(R.values())[:8]]}). Always sort by location, never by file order.")

H("2. Why 'word counts' differ between files")
P("Three different things get called a word count:")
rows = []
A = {}
for s, names in (("imlaei", ("imlaei", "ayah")), ("uthmani", ("uthmani",)), ("indopak", ("indopak", "nastaleeq"))):
    p = next((q for q in sorted(folder.glob("*.json")) if all(w in q.name.lower() for w in names) and "wbw" not in q.name.lower()), None)
    if p: A[s] = {k: v["text"] for k, v in json.loads(p.read_text(encoding="utf-8-sig")).items()}
for s in WBW:
    d = WBW[s]
    parts = collections.Counter()
    for v in d.values():
        t = v["text"].strip()
        if " " in t:
            parts["two+ lettered parts in ONE entry" if sum(bool(LET.search(x)) for x in t.split()) >= 2 else
                  "word + attached waqf/mark sign" if LET.search(t) else "sign-only entry"] += 1
    r = [s, f"{len(d):,}", f"{len(d)-len(markers):,}", f"{parts['word + attached waqf/mark sign']:,}", f"{parts['two+ lettered parts in ONE entry']:,}"]
    if s in A:
        toks = [t for v in A[s].values() for t in v.split()]
        r += [f"{len(toks):,}", f"{sum(bool(LET.search(t)) for t in toks):,}"]
    else: r += ["–", "–"]
    rows.append(r)
table(["Script", "WBW entries", "Real words (entries − verse-end signs)", "Entries with an attached waqf sign",
       "Entries holding 2+ lettered parts", "Space-separated tokens in ayah file", "…of which have letters"], rows)
P("\n**Reading:** the annotation databases use the WBW *real words* (same number in every script). Space-separated tokens differ "
  "because (a) waqf signs are separate tokens in the ayah files but are attached inside the WBW entry, "
  "(b) the Imlaei file writes vocatives and similar as two tokens (يَا أَيُّهَا, يَا قَوْمِ…) while its WBW treats them as one word, "
  "(c) IndoPak adds many sign/format tokens.")
for s in A:
    if s in WBW:
        extra = sum(bool(LET.search(t)) for v in A[s].values() for t in v.split()) - (len(WBW[s]) - len(markers))
        if extra: issue("token_vs_word", "info", s, f"{s}: ayah file has {extra:+d} lettered tokens vs WBW real words")

H("3. WBW text vs ayah-level text (same script)")
rows = []
for s in A:
    if s not in WBW: continue
    byv = collections.defaultdict(list)
    for l, v in WBW[s].items(): byv[verse_of(l)].append((sl(l), v["text"]))
    ca, cb = collections.Counter(), collections.Counter()
    for k, t in A[s].items():
        ca.update(re.sub(r"\s", "", t)); cb.update(re.sub(r"\s", "", "".join(x for _, x in sorted(byv[k]))))
    diff = {c: (ca[c], cb[c]) for c in set(ca) | set(cb) if ca[c] != cb[c] and not ("\u0660" <= c <= "\u0669")}
    top = sorted(diff.items(), key=lambda x: -abs(x[1][0] - x[1][1]))[:4]
    rows.append([s, "yes" if not diff else "no", "; ".join(f"U+{ord(c):04X} ayah={a:,} wbw={b:,}" for c, (a, b) in top) or "—"])
    for c, (a, b) in diff.items():
        issue("text_edition_mismatch", "medium" if abs(a - b) > 100 else "low", s, f"U+{ord(c):04X}: ayah file {a:,} vs WBW {b:,}")
table(["Script", "Same characters (ignoring spaces and verse numbers)?", "Largest differences"], rows)
P("\nNote: digits are excluded (the WBW file carries the verse number; the ayah file does not). "
  "A mismatch such as U+06ED / U+06E2 means the two files follow different editions of the same script.")

# ------------------------------------------------------------------ annotations
def load(db, main, link, fk, col):
    c = sqlite3.connect(folder / db)
    m = {loc: t for loc, t in c.execute(f"select l.word_location, p.{col} from {link} l join {main} p on p.id=l.{fk}")}
    rows = c.execute(f"select count(*) from {link}").fetchone()[0]
    orphan = c.execute(f"select count(*) from {link} where {fk} not in (select id from {main})").fetchone()[0]
    unused = c.execute(f"select id,{col} from {main} where id not in (select {fk} from {link})").fetchall()
    nulls = None
    try: nulls = c.execute(f"select count(*), sum(words_count is null) from {main}").fetchone()
    except sqlite3.Error: pass
    return m, rows, orphan, unused, nulls
ANN = {}
for name, db, main, link, fk, col in (("stem", "word-stem.db", "stems", "stem_words", "stem_id", "text"),
                                      ("lemma", "word-lemma.db", "lemmas", "lemma_words", "lemma_id", "text"),
                                      ("root", "word-root.db", "roots", "root_words", "root_id", "arabic_trilateral")):
    if (folder / db).exists(): ANN[name] = load(db, main, link, fk, col)

H("4. Word-level annotation coverage")
rows = []
for name, (m, nrows, orphan, unused, nulls) in ANN.items():
    unk = [l for l in m if l not in R]; onmark = [l for l in m if l in markers]
    miss = [l for l in real if l not in m]
    rows.append([name, f"{nrows:,}", f"{nrows-len(m):,}", len(unk), len(onmark), f"{len(miss):,} ({100*len(miss)/len(real):.2f}%)",
                 orphan, len(unused), f"{nulls[1]}/{nulls[0]}" if nulls else "–"])
    for l in onmark: issue("annotation_on_verse_end_sign", "high", l, f"{name} '{m[l]}' attached to verse-end sign {R[l]['text']!r}")
    for l in unk: issue("annotation_unknown_location", "high", l, f"{name} location not in WBW")
    for l in miss if len(miss) < 60 else []: issue("word_without_annotation", "medium", l, f"{name}: no row for {R[l]['text']!r}")
    for i, t in unused[:50]: issue("annotation_never_used", "low", f"{name}#{i}", f"{name} entry {t!r} is not linked to any word")
table(["Type", "Link rows", "Duplicate locations", "Locations not in WBW", "Attached to verse-end sign", "Real words with no annotation",
       "Links to unknown parent", "Parent rows never linked", "words_count NULL"], rows)
if "root" in ANN:
    P("\n**Reading:** roots are expected to be missing for particles and pronouns (≈35% of words), and lemmas for some particles/pronouns "
      "and the disconnected letters. Stems should cover every word.")
    fmt = collections.Counter(("triple-space" if "   " in v else "single-space") for v in set(ANN["root"][0].values()))
    P(f"- Root spelling formats in word-root.db: {dict(fmt)} (same letters, different spacing: normalise before comparing).")
if "stem" in ANN:
    for l in real:
        if l not in ANN["stem"][0]: P(f"- Word without stem: `{l}` {R[l]['text']}")
for name, (m, *_r) in ANN.items():
    for l in m:
        if l in markers: P(f"- {name} on verse-end sign: `{l}` ({R[l]['text']}) → {m[l]}  — expected on the previous real word.")

H("5. Ayah-level vs word-level annotations")
rows = []
norm = lambda s: re.sub(r"\s", "", s)
for name, db, tb in (("stem", "ayah-stem.db", "stems"), ("lemma", "ayah-lemma.db", "lemmas"), ("root", "ayah-root.db", "roots")):
    if name not in ANN or not (folder / db).exists(): continue
    AY = dict(sqlite3.connect(folder / db).execute(f"select verse_key,text from {tb}").fetchall())
    M = ANN[name][0]
    nomatch = sorted(set(words_by_verse) - set(AY), key=sl)
    cntdiff = same_cnt_diff = 0; pairs = collections.Counter(); ex = {}
    for v, locs in words_by_verse.items():
        if v not in AY: continue
        wl = [(l, M[l]) for l in locs if l in M and l not in markers]
        ay = AY[v].split()
        if name == "root": ay = [norm(x) for x in ay]; wl = [(l, norm(t)) for l, t in wl]
        if len(ay) != len(wl):
            cntdiff += 1
            if cntdiff <= 400: issue(f"ayah_vs_word_{name}_count", "low", v, f"ayah-level {len(ay)} tokens vs word-level {len(wl)}")
        elif ay != [t for _, t in wl]:
            same_cnt_diff += 1
            for a, (l, b) in zip(ay, wl):
                if a != b: pairs[(a, b)] += 1; ex.setdefault((a, b), l)
    rows.append([name, f"{len(nomatch)}", ", ".join(nomatch[:6]) + (" …" if len(nomatch) > 6 else ""), cntdiff, same_cnt_diff, sum(pairs.values())])
    for (a, b), n in pairs.most_common(60):
        issue(f"ayah_vs_word_{name}_content", "medium" if n > 5 else "low", ex[(a, b)], f"ayah-level '{a}' vs word-level '{b}' (x{n})")
    if name == "lemma" and pairs:
        P("\nMost frequent lemma disagreements (ayah-level → word-level), same-length verses only:")
        for (a, b), n in pairs.most_common(6): P(f"- {a} → {b} ×{n} (e.g. `{ex[(a, b)]}` {R[ex[(a, b)]]['text']})")
table(["Type", "Verses missing at ayah level", "Which", "Verses with different token count", "Same count, different content", "Disagreeing tokens"], rows)
P("\n**Reading:** ayah-level lists are not just the word-level lists joined. In the stem data, words made of prefix + stem "
  "(e.g. عَمَّا) appear as two tokens at ayah level but only one stem at word level.")

H("6. Summary of findings")
sev = collections.Counter(i[1] for i in issues)
P(f"Issue rows written to annotation_issues.csv: {len(issues):,}  ({dict(sev)}). Counts by check:")
for c, n in collections.Counter(i[0] for i in issues).most_common(): P(f"- {c}: {n}")
(out / "annotation_report.md").write_text("\n".join(md), encoding="utf-8")
with open(out / "annotation_issues.csv", "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh); w.writerow(["check", "severity", "location", "detail"]); w.writerows(issues)
print("\n".join(md)); print(f"\nWrote {out/'annotation_report.md'} and {out/'annotation_issues.csv'}")
