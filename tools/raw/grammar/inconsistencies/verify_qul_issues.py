#!/usr/bin/env python3
"""
verify_qul_issues.py
Re-checks every issue listed in github_issue_qul.md against the QUL files, so anyone
(including QUL maintainers) can reproduce them.  No third-party packages needed.

Usage:  python verify_qul_issues.py [folder_with_files] [output_folder]

Each check prints CONFIRMED / NOT REPRODUCED / SKIPPED plus the evidence.
NOT REPRODUCED usually means the data was fixed upstream, so re-download the files
from https://qul.tarteel.ai/resources first.  Exit code 1 if any check is NOT REPRODUCED.
"""
import collections, json, re, sqlite3, sys, unicodedata as ud
from pathlib import Path

LET = re.compile("[\u0621-\u064A\u0671]")
sl = lambda loc: [int(p) for p in loc.split(":")]
verse_of = lambda loc: loc.rsplit(":", 1)[0]
FOLD = str.maketrans({"ٱ": "ا", "أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ئ": "ي", "ؤ": "و", "ة": "ه", "ـ": ""})

def plain(t):            # letters only, variants folded, spaces removed
    t = ud.normalize("NFD", t)
    s = "".join(c for c in t if not ud.category(c).startswith("M") and ud.category(c) not in ("Lm", "Cf")
                and c not in "۞۩ۖۗۘۙۚۛۜ")
    return s.translate(FOLD).replace(" ", "")
cons = lambda t: re.sub("[اويء]", "", plain(t))          # consonant skeleton
def subseq(a, b):
    it = iter(b); return all(c in it for c in a)

folder = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
outdir = Path(sys.argv[2]) if len(sys.argv) > 2 else folder
FILES = {  # key -> file name
    "uth_wbw": "uthmani-wbw.json", "imlaei_wbw": "imlaei-wbw.json", "indopak_wbw": "indopak-nastaleeq-wbw.json",
    "imlaei_simple_wbw": "imlaei-simple.json", "uth_simple_wbw": "uthmani-simple-wbw.json",
    "uth_ayah": "uthmani.json", "imlaei_ayah": "imlaei-script-ayah-by-ayah.json", "indopak_ayah": "indopak-nastaleeq.json",
    "uth_simple_ayah": "uthmani-simple.json", "imlaei_simple_ayah": "imlaei-simple_1.json"}
DBS = ["word-stem.db", "word-lemma.db", "word-root.db", "ayah-stem.db", "ayah-lemma.db", "ayah-root.db"]
_cache = {}
class Missing(Exception): pass
def need(*names):
    miss = [n for n in names if not (folder / n).exists()]
    if miss: raise Missing("missing file(s): " + ", ".join(miss))
def wbw(key):
    f = FILES[key]; need(f)
    return _cache.setdefault(key, json.loads((folder / f).read_text(encoding="utf-8-sig")))
def ayah(key):
    f = FILES[key]; need(f)
    return _cache.setdefault(key, {k: v["text"] for k, v in json.loads((folder / f).read_text(encoding="utf-8-sig")).items()})
def db(name):
    need(name); return sqlite3.connect(folder / name)
def links(dbname, main, link, fk, col="text"):
    return dict(db(dbname).execute(f"select w.word_location, p.{col} from {link} w join {main} p on p.id=w.{fk}").fetchall())
def lemma_map(): return _cache.setdefault("lm", links("word-lemma.db", "lemmas", "lemma_words", "lemma_id"))
def stem_map(): return _cache.setdefault("sm", links("word-stem.db", "stems", "stem_words", "stem_id"))
def real_words():
    if "rw" not in _cache:
        W = wbw("uth_wbw"); _cache["rw"] = sorted((l for l, v in W.items() if LET.search(v["text"])), key=sl)
    return _cache["rw"]
def words_by_verse():
    if "wbv" not in _cache:
        d = collections.defaultdict(list)
        for l in real_words(): d[verse_of(l)].append(l)
        _cache["wbv"] = d
    return _cache["wbv"]

RESULTS = []
def check(qid, title):
    def deco(fn):
        def run():
            try:
                status, ev = fn()
            except Missing as e:
                status, ev = "SKIPPED", [str(e)]
            RESULTS.append((qid, title, status, ev))
        run.qid = qid; CHECKS.append(run); return fn
    return deco
CHECKS = []

# ----------------------------------------------------------------------------------------------
@check("Q1", "Lemma rows attached to verse-end signs instead of words")
def q1():
    W = wbw("uth_wbw"); L = lemma_map(); S = stem_map()
    markers = {l for l, v in W.items() if not LET.search(v["text"])}
    rows = [l for l in sorted(L, key=sl) if l in markers]
    ev = [f"lemma rows on verse-end signs: {len(rows)}; stem rows on them: {sum(l in markers for l in S)}"]
    for l in rows:
        v = verse_of(l); lem = L[l]
        cand = [x for x in words_by_verse()[v] if x not in L and plain(lem) in plain(W[x]["text"])]
        ev.append(f"- {l} (sign {W[l]['text']}) has lemma {lem}; same-verse words with no lemma whose letters contain it: "
                  + (", ".join(f"{x.split(':')[2]}:{W[x]['text']}" for x in cand) or "none"))
    return ("CONFIRMED" if rows else "NOT REPRODUCED"), ev

@check("Q2", "Lemmas attached to the wrong word (shifted two positions) in 9:74, 6:102, 2:148")
def q2():
    W = wbw("uth_wbw"); L = lemma_map(); S = stem_map()
    rules = [("9:74", 27, 29, "كَانَ"), ("6:102", 10, 12, "شَىْء"), ("2:148", 7, 9, "أَيْن"), ("2:148", 9, 11, "كَانَ")]
    ev, ok = [], True
    for v, expect, got, lem in rules:
        e, g = f"{v}:{expect}", f"{v}:{got}"
        holds = L.get(e) != lem and L.get(g) == lem
        ok &= holds
        ev.append(f"- {'OK ' if holds else 'NO '}{v}: lemma {lem} belongs on word {expect} {W[e]['text']} (which has {L.get(e, 'NONE')}) "
                  f"but sits on word {got} {W[g]['text']} (stem {S.get(g)})" if holds else
                  f"- NO {v}: word {expect} lemma={L.get(e, 'NONE')}, word {got} lemma={L.get(g, 'NONE')}")
    try:
        A = dict(db("ayah-lemma.db").execute("select verse_key,text from lemmas").fetchall())
        for v in ("9:74", "6:102", "2:148"):
            wl = [L[l] for l in words_by_verse()[v] if l in L]
            ev.append(f"  {v} ayah-level lemma order: {A.get(v, '')}")
            ev.append(f"  {v} word-level lemma order: {' '.join(wl)}")
    except Missing: pass
    return ("CONFIRMED" if ok else "NOT REPRODUCED"), ev

@check("Q3", "Words with no stem; stem displaced at 2:282:116/117")
def q3():
    W = wbw("uth_wbw"); S = stem_map()
    missing = [l for l in real_words() if l not in S]
    bad = [l for l, t in S.items() if l in W and cons(t) and not subseq(cons(t), cons(W[l]["text"]))]
    ev = [f"real words: {len(real_words()):,}; word->stem rows: {len(S):,}; words without a stem: {len(missing)}"]
    ev += [f"- no stem: {l} {W[l]['text']}" for l in missing]
    ev.append(f"stems whose letters do not occur in their own word: {len(bad)} -> "
              + ", ".join(f"{l} {W[l]['text']} has stem {S[l]}" for l in bad))
    ev.append(f"2:282:116 -> {S.get('2:282:116')} ; 2:282:117 -> {S.get('2:282:117', 'NONE')} ; 2:282:124 -> {S.get('2:282:124', 'NONE')}")
    unl = db("word-stem.db").execute("select id,text from stems where id not in (select stem_id from stem_words)").fetchall()
    ev.append(f"stems never linked to any word: {len(unl)} {[t for _, t in unl]}")
    unl2 = db("word-lemma.db").execute("select count(*) from lemmas where id not in (select lemma_id from lemma_words)").fetchone()[0]
    ev.append(f"lemmas never linked to any word: {unl2}")
    return ("CONFIRMED" if missing else "NOT REPRODUCED"), ev

@check("Q4", "بَعْدَ مَا (Tanzil 1.1 split) has no stem/lemma on the second word; lemma contains a space")
def q4():
    W = wbw("uth_wbw"); L = lemma_map(); S = stem_map()
    ev, hit = [], 0
    for v in ("2:181", "8:6", "13:37"):
        for i in sorted(int(l.split(":")[2]) for l in W if l.startswith(v + ":")):
            l = f"{v}:{i}"
            if plain(W[l]["text"]) == "بعد" and plain(W.get(f"{v}:{i+1}", {"text": ""})["text"]) == "ما":
                n = f"{v}:{i+1}"
                ev.append(f"- {l} {W[l]['text']} lemma='{L.get(l)}' stem='{S.get(l)}' | {n} {W[n]['text']} lemma={L.get(n, 'NONE')} stem={S.get(n, 'NONE')}")
                hit += n not in S
    sp_l = db("word-lemma.db").execute("select p.id,p.text,(select count(*) from lemma_words w where w.lemma_id=p.id) from lemmas p where p.text like '% %'").fetchall()
    sp_s = db("word-stem.db").execute("select p.id,p.text,(select count(*) from stem_words w where w.stem_id=p.id) from stems p where p.text like '% %'").fetchall()
    ev.append(f"lemma entries containing a space: {sp_l}; stem entries containing a space: {sp_s}")
    ev.append("Context: https://tanzil.net/docs/version_1.1_updates replaced بَعْدَمَا with بَعْدَ مَا in these three verses.")
    return ("CONFIRMED" if hit == 3 else "NOT REPRODUCED"), ev

@check("Q5", "No lemma مَن (\"who\"): every word spelled مَن is mapped to the preposition lemma مِن")
def q5():
    W = wbw("uth_wbw"); L = lemma_map()
    has_man = db("word-lemma.db").execute("select count(*) from lemmas where text='مَن'").fetchone()[0]
    forms = {"مَن", "مَنْ", "مَّن"}
    locs = [l for l, v in W.items() if v["text"].replace("ٱ", "ا") in forms]
    c = collections.Counter(L.get(l) for l in locs)
    same_clean = [r[0] for r in db("word-lemma.db").execute("select text from lemmas where text_clean = ?", ("من",))]
    ev = [f"lemma entries equal to 'مَن': {has_man}; lemmas whose plain text is 'من': {same_clean}",
          f"words spelled مَن/مَنْ/مَّن: {len(locs)} -> lemma counts {dict(c)}"]
    try:
        A = db("ayah-lemma.db").execute("select text from lemmas").fetchall()
        ev.append(f"ayah-lemma tokens equal to 'مَن': {sum(t.split().count('مَن') for (t,) in A):,}")
    except Missing: pass
    return ("CONFIRMED" if has_man == 0 and locs and set(c) == {"مِن"} else "NOT REPRODUCED"), ev

@check("Q6", "words_count / uniq_words_count are NULL in stems and lemmas (docs show them populated)")
def q6():
    ev, bad = [], 0
    for name, tb in (("word-stem.db", "stems"), ("word-lemma.db", "lemmas"), ("word-root.db", "roots")):
        c = db(name); cols = [r[1] for r in c.execute(f"pragma table_info({tb})")]
        n = c.execute(f"select count(*) from {tb}").fetchone()[0]
        parts = []
        for col in ("words_count", "uniq_words_count"):
            if col in cols:
                k = c.execute(f"select sum({col} is null) from {tb}").fetchone()[0] or 0
                parts.append(f"{col} NULL in {k:,}/{n:,}")
                if tb != "roots": bad += k == n
        ev.append(f"{tb}: " + "; ".join(parts))
    return ("CONFIRMED" if bad else "NOT REPRODUCED"), ev

@check("Q7", "Ayah-level stem lists do not have one stem per word (docs: one stem per word)")
def q7():
    W = wbw("uth_wbw"); S = stem_map()
    A = dict(db("ayah-stem.db").execute("select verse_key,text from stems").fetchall())
    cols = [r[1] for r in db("ayah-stem.db").execute("pragma table_info(stems)")]
    by = words_by_verse()
    diff = [(v, len(A[v].split()), sum(l in S for l in ls), len(ls)) for v, ls in by.items() if v in A and len(A[v].split()) != len(ls)]
    ev = [f"ayah-stem columns: {cols}", f"verses whose ayah-level stem count differs from the number of words: {len(diff)}"]
    for v in ("16:1", "78:1"):
        ev.append(f"- {v}: {A[v]}")
    ev.append(f"- 2:3 ({len(by['2:3'])} words): {A['2:3']}")
    ev.append("first mismatches (verse, ayah-level stems, word-level stem rows, words): " + str(diff[:6]))
    return ("CONFIRMED" if diff else "NOT REPRODUCED"), ev

@check("Q8", "word-root.db stores the same kind of root with different letter spacing")
def q8():
    R = [r[0] for r in db("word-root.db").execute("select arabic_trilateral from roots")]
    fmt = collections.Counter("3 spaces" if "   " in r else "1 space" if " " in r else "none" for r in R)
    ev = [f"root spacing formats: {dict(fmt)}", f"examples: {R[:3]} ... {[r for r in R if '   ' in r][:3]}"]
    return ("CONFIRMED" if len([k for k in fmt if k != 'none']) > 1 else "NOT REPRODUCED"), ev

@check("Q9", "Imlaei WBW (with diacritics) has different word boundaries at 71:2")
def q9():
    D, S2, U = wbw("imlaei_wbw"), wbw("imlaei_simple_wbw"), wbw("uth_simple_wbw")
    mis = [l for l in sorted(D, key=sl) if LET.search(D[l]["text"]) and cons(D[l]["text"]) != cons(S2[l]["text"])]
    ev = [f"locations where Imlaei WBW differs from Imlaei-simple WBW (consonants): {len(mis)}"]
    for l in mis: ev.append(f"- {l}: imlaei {D[l]['text']} | imlaei-simple {S2[l]['text']} | uthmani-simple {U[l]['text']}")
    return ("CONFIRMED" if mis else "NOT REPRODUCED"), ev

@check("Q10", "Tanzil 1.1 بَعْدَ مَا applied in some QUL files but not in others")
def q10():
    rows, joined, split = [], 0, 0
    for key in ("uth_ayah", "indopak_ayah", "imlaei_ayah", "uth_simple_ayah", "imlaei_simple_ayah"):
        A = ayah(key); res = []
        for v in ("2:181", "8:6", "13:37"):
            toks = [plain(x) for x in A[v].split()]
            res.append("joined" if "بعدما" in toks else "split" if any(a == "بعد" and b == "ما" for a, b in zip(toks, toks[1:])) else "?")
        rows.append(f"- {FILES[key]}: {res}")
        joined += "joined" in res; split += "split" in res
    return ("CONFIRMED" if joined and split else "NOT REPRODUCED"), rows

@check("Q11", "IndoPak WBW stores two words as private-use glyph codes")
def q11():
    I, U, M = wbw("indopak_wbw"), wbw("uth_wbw"), wbw("imlaei_wbw")
    last = {}
    for l, v in I.items(): last[verse_of(l)] = max(last.get(verse_of(l), 0), int(v["word"]))
    out = []
    for l in sorted(I, key=sl):
        v = I[l]
        if not LET.search(v["text"]) and int(v["word"]) != last[verse_of(l)]:
            out.append(f"- {l}: indopak {v['text'].encode('unicode_escape').decode()} | uthmani {U[l]['text']} | imlaei {M[l]['text']}")
    return ("CONFIRMED" if out else "NOT REPRODUCED"), [f"{len(out)} word(s) stored as glyph codes"] + out

@check("Q12", "Different editions inside one script: WBW vs ayah-level characters (question to QUL)")
def q12():
    ev = []
    def diff(wkey, akey, chars):
        W, A = wbw(wkey), ayah(akey); by = collections.defaultdict(list)
        for l, v in W.items(): by[verse_of(l)].append((int(v["word"]), v["text"]))
        a, b = collections.Counter(), collections.Counter()
        for k, t in A.items():
            a.update(t); b.update("".join(x for _, x in sorted(by[k])))
        return ", ".join(f"U+{ord(c):04X}: ayah {a[c]:,} / WBW {b[c]:,}" for c in chars)
    ev.append("Uthmani:        " + diff("uth_wbw", "uth_ayah", "\u06ED\u06E2\u06DE\u06E9"))
    ev.append("Uthmani simple: " + diff("uth_simple_wbw", "uth_simple_ayah", "\u0621\u0640\u06DE"))
    ev.append("Imlaei simple:  " + diff("imlaei_simple_wbw", "imlaei_simple_ayah", "\u0626\u0624\u06DE"))
    return "CONFIRMED", ev

@check("Q13", "WBW JSON objects are not stored in id/location order")
def q13():
    W = wbw("uth_wbw"); ids = [v["id"] for v in W.values()]
    srt = [v["id"] for v in sorted(W.values(), key=lambda v: sl(v["location"]))]
    ev = [f"first ids in file order: {ids[:10]}", f"ids sequential when sorted by location: {srt == list(range(1, len(srt)+1))}"]
    return ("CONFIRMED" if ids != srt and srt == list(range(1, len(srt)+1)) else "NOT REPRODUCED"), ev

# ---------------------------------------------------------------------------- informational
def info():
    out = ["Expected / documented behaviour (NOT reported as issues):"]
    try:
        W = wbw("uth_wbw"); real = real_words()
        L, S = lemma_map(), stem_map()
        out.append(f"- WBW entries {len(W):,} = {len(real):,} words + {len(W)-len(real):,} verse-end signs")
        out.append(f"- words without a lemma: {sum(l not in L for l in real):,} ({100*sum(l not in L for l in real)/len(real):.2f}%) (docs: ~72,500 lemmatised; letters/pronouns excluded)")
        R = links("word-root.db", "roots", "root_words", "root_id", "arabic_trilateral")
        out.append(f"- words without a root: {sum(l not in R for l in real):,} (particles/pronouns have none)")
        for n, t in (("ayah-lemma.db", "lemmas"), ("ayah-root.db", "roots")):
            keys = {r[0] for r in db(n).execute(f"select verse_key from {t}")}
            allv = {verse_of(l) for l in W}
            out.append(f"- {n}: {len(allv-keys)} verses have no row (mostly disconnected-letter openings)")
        I = wbw("imlaei_wbw")
        out.append(f"- Imlaei WBW entries holding two lettered words (e.g. يَا أَيُّهَا): "
                   f"{sum(sum(bool(LET.search(x)) for x in v['text'].split()) >= 2 for v in I.values())}")
    except Missing as e: out.append("(skipped: " + str(e) + ")")
    return out

def main():
    for c in CHECKS: c()
    lines = ["# QUL issue verification", f"Folder: {folder.resolve()}", ""]
    for qid, title, status, ev in RESULTS:
        lines += [f"## {qid}: {title}", f"**{status}**", *ev, ""]
    lines += info()
    text = "\n".join(lines)
    print(text)
    (outdir / "verification_results.md").write_text(text, encoding="utf-8")
    (outdir / "verification_results.json").write_text(json.dumps(
        [{"id": q, "title": t, "status": s, "evidence": e} for q, t, s, e in RESULTS], ensure_ascii=False, indent=2), encoding="utf-8")
    sys.exit(1 if any(r[2] == "NOT REPRODUCED" for r in RESULTS) else 0)

if __name__ == "__main__":
    main()
