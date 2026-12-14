"""M3-13 frozen phrase rules (reference implementation of PHRASE_RULES_M3_13.md).
Written 2026-12-10 before any opinion text was opened. Tested only on synthetic strings (test_rules_m3_13.py).
Pure functions; no I/O. Any change after hashing = append-only amendment (AMENDMENTS.md), and term sets/window may never change."""
import re, unicodedata

WINDOW = 300  # characters, gap between term match and citation span

# ---- Normaliser N (frozen) ----
_QUOTES = {"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"', "\u00a0": " ", "\u00ad": ""}
def normalise(text: str) -> str:
    t = unicodedata.normalize("NFKC", text)
    for a, b in _QUOTES.items():
        t = t.replace(a, b)
    t = re.sub(r"(\w)-[ \t]*\r?\n[ \t]*(\w)", r"\1\2", t)  # line-break hyphenation only
    t = re.sub(r"\s+", " ", t)
    return t

# ---- Term sets (frozen) ----
R1_TERMS = re.compile(r"\b(?:overrul(?:e|ed|es|ing)|no longer good law|abandon(?:ed|s|ing)?|disapprov(?:e|ed|es|ing))\b", re.I)
# R3: Lab operationalisation of FLP's published STRONG list (prose in FLP triage checklist; FLP's own regex not seen).
R3_TERMS = re.compile(r"\b(?:" + "|".join([
    r"overrul\w*", r"abrogat\w*", r"disapprov\w*", r"distinguish\w*", r"declin\w* to follow",
    r"limit\w*(?:\W+\w+){0,6}?\W+to (?:its|their) (?:own )?facts", r"critici[sz]\w*", r"call\w* into question",
    r"cast\w* doubt", r"no longer good law", r"not persuasive", r"reject\w* the reasoning", r"inapposite",
    r"supersed\w*", r"repudiat\w*", r"disavow\w*", r"undermin\w*", r"(?:do|does|did) not follow", r"question\w* the validity",
]) + r")\b", re.I)

NOMINATIVE = {"Dall": "Dall", "Cranch": "Cranch", "Wheat": "Wheat", "Pet": "Pet", "How": "How", "Black": "Black", "Wall": "Wall"}
NAME_STOP = {"united states", "state", "states", "people", "commonwealth", "city", "county", "board", "ex parte", "in re",
             "company", "co", "inc", "corp", "corporation", "the", "town", "district", "territory"}

def cite_patterns(us_vol=None, us_page=None, nom=None):
    """nom = (vol, abbr, page) with abbr in NOMINATIVE. Returns compiled regexes for reporter-cite spans."""
    pats = []
    if us_vol and us_page:
        pats.append(re.compile(r"\b%d\s*U\.\s*S\.\s*,?\s*%d\b" % (int(us_vol), int(us_page))))
    if nom:
        v, a, p = nom
        pats.append(re.compile(r"\b%d\s*%s\.?\s*,?\s*%d\b" % (int(v), re.escape(NOMINATIVE[a]), int(p))))
    return pats

def name_pattern(short_name):
    """Case-sensitive whole-word short-name span; None if the name is a stop name or < 3 chars."""
    if not short_name or len(short_name) < 3 or short_name.strip().lower() in NAME_STOP:
        return None
    return re.compile(r"(?<![A-Za-z])%s(?![A-Za-z])" % re.escape(short_name.strip()))

def spans(text, pats):
    out = []
    for p in pats:
        if p is not None:
            out += [(m.start(), m.end()) for m in p.finditer(text)]
    return sorted(set(out))

def _gap(a, b):
    return max(0, a[0] - b[1], b[0] - a[1])

def fires_window(text, cite_spans, terms, window=WINDOW):
    if not cite_spans:
        return False
    tms = [(m.start(), m.end()) for m in terms.finditer(text)]
    return any(_gap(t, s) <= window for t in tms for s in cite_spans)

# ---- Sentence segmenter for R2 (frozen) ----
ABBR = {"u", "s", "v", "vs", "co", "inc", "corp", "ry", "r", "mr", "mrs", "ct", "st", "no", "id", "ibid", "cf", "e.g", "i.e", "pp", "p",
        "ed", "dall", "cranch", "wheat", "pet", "how", "black", "wall", "mass", "n.y", "cal", "pa", "ill", "ohio", "f", "supp", "l", "art", "sec",
        "cl", "amend", "stat", "rev", "j", "jj", "c.j", "op", "ch", "seq", "et", "al", "n", "ff"}
_SPLIT = re.compile(r"[.!?][\"')\]]*\s+(?=[A-Z\"'(\[])")
def sentences(text):
    """Return list of (start, end). A split after '.' is suppressed if the preceding token is an abbreviation,
    a single letter, or a number."""
    out, start = [], 0
    for m in _SPLIT.finditer(text):
        last = re.findall(r"(\S+)$", text[start:m.start()])
        lt = last[0].lower().rstrip(".") if last else ""
        if text[m.start()] == "." and (lt in ABBR or len(lt) == 1 or lt.isdigit()):
            continue
        out.append((start, m.end()))
        start = m.end()
    out.append((start, len(text)))
    return out

def fires_sentence(text, cite_spans, terms):
    if not cite_spans:
        return False
    tms = [(m.start(), m.end()) for m in terms.finditer(text)]
    for a, b in sentences(text):
        if any(a <= s[0] < b for s in cite_spans) and any(a <= t[0] < b for t in tms):
            return True
    return False

def evaluate_pair(text, cite_pats, name_pat):
    """text must already be normalised and scoped. Returns dict of arm -> bool for one (opinion, cited case) pair."""
    sp = spans(text, list(cite_pats) + ([name_pat] if name_pat is not None else []))
    sp_cite = spans(text, list(cite_pats))
    return {
        "B0": bool(sp),
        "R1": fires_window(text, sp, R1_TERMS),
        "R2": fires_sentence(text, sp, R1_TERMS),
        "R3": fires_window(text, sp, R3_TERMS),
        "R1_cite_only": fires_window(text, sp_cite, R1_TERMS),
    }
