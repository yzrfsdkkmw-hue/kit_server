import re
from .lexicon_families import build_lexicon

LEXICON = build_lexicon()

# --- Base KIT letter map (normal mode) ---
LETTER_MAP = {
    "ב": {"dagesh_true": "b",  "dagesh_false": "bh"},
    "פ": {"dagesh_true": "p",  "dagesh_false": "f"},
    "כ": {"dagesh_true": "k",  "dagesh_false": "kh"},

    "ך": "kh",
    "ף": "f",
    "ץ": "c",
    "ן": "n",
    "ם": "m",

    "ש": {"right": "sh", "left": "ss"},

    "א": "a'",   # not used directly; handled specially
    "ע": "a",    # not used directly; handled specially

    "ג": "g",
    "ד": "d",
    "ה": "h",
    "ו": "v",
    "ז": "z",
    "ח": "x",
    "ט": "t",
    "י": "y",
    "ל": "l",
    "מ": "m",
    "נ": "n",
    "ס": "s",
    "צ": "c",
    "ק": "q",
    "ר": "r",
    "ת": "tt",
}

# --- Acronym (ראשי תיבות) map (English-style caps) ---
# Note: this is NOT KIT; it's acronym rendering. Example: קמ"ש => KMSH
ACRONYM_MAP = {
    "א": "A",
    "ב": "B",
    "ג": "G",
    "ד": "D",
    "ה": "H",
    "ו": "V",
    "ז": "Z",
    "ח": "X",
    "ט": "T",
    "י": "Y",
    "כ": "K",
    "ך": "K",
    "ל": "L",
    "מ": "M",
    "ם": "M",
    "נ": "N",
    "ן": "N",
    "ס": "S",
    "ע": "A",
    "פ": "P",
    "ף": "P",
    "צ": "TS",
    "ץ": "TS",
    "ק": "K",
    "ר": "R",
    "ש": "SH",
    "ת": "T",
}

# Hebrew geresh/gershayim + common quote chars seen in TSV/text
GERESH = "\u05F3"    # ׳
GERSHAYIM = "\u05F4" # ״
ACRONYM_MARKS = {GERESH, GERSHAYIM, '"', "'"}

HEBREW_RANGE_RE = re.compile(r"[\u0590-\u05FF]")
LATIN_RE = re.compile(r"[A-Za-z]")
NIQQUD_RE = re.compile(r"[\\u0591-\\u05BD\\u05BF\\u05BC\\u05C1-\\u05C2\\u05C4-\\u05C5\\u05C7]")


def _is_hebrew(ch: str) -> bool:
    return "\u0590" <= ch <= "\u05FF"

def _extract_word_hint(token: str):
    # word-level suffix hint: ~o / ~u
    m = re.search(r"~([ou])(?=[^\u0590-\u05FF]*$)", token)
    if not m:
        return token, None
    hint = m.group(1)
    token_wo = token[:m.start()] + token[m.end():]
    return token_wo, hint

def _split_hebrew_span(token: str):
    idxs = [i for i, ch in enumerate(token) if _is_hebrew(ch)]
    if not idxs:
        return None, None, None
    start = idxs[0]
    end = idxs[-1] + 1
    return token[:start], token[start:end], token[end:]

def _strip_inline_markers(core: str) -> str:
    # removes ^<code> markers
    out = []
    i = 0
    while i < len(core):
        ch = core[i]
        if ch == "^" and i + 1 < len(core):
            i += 2
            continue
        out.append(ch)
        i += 1
    return "".join(out)

def _has_double_hebrew_letter(word: str) -> bool:
    # any consecutive identical Hebrew letter counts (includes ו/י)
    prev = None
    for ch in word:
        if not _is_hebrew(ch):
            continue
        if prev == ch:
            return True
        prev = ch
    return False

def _is_acronym(core_raw: str) -> bool:
    # acronym if contains geresh/gershayim/quotes AND has >=2 Hebrew letters
    if not any(m in core_raw for m in ACRONYM_MARKS):
        return False
    letters = [ch for ch in core_raw if _is_hebrew(ch)]
    return len(letters) >= 2

def _acronym_to_latin(core_raw: str) -> str:
    # ignore quotes/geresh; convert letters via ACRONYM_MAP; uppercase final output
    out = []
    i = 0
    while i < len(core_raw):
        ch = core_raw[i]
        # skip inline markers if any
        if ch == "^" and i + 1 < len(core_raw):
            i += 2
            continue
        if ch in ACRONYM_MARKS:
            i += 1
            continue
        if _is_hebrew(ch):
            out.append(ACRONYM_MAP.get(ch, ""))
        i += 1
    return "".join(out).upper()

def _core_to_ir(core: str):
    """
    Per-letter hints using ^<code> after a Hebrew letter.
    Codes:
      - ב/פ/כ: ^d (dagesh True), ^h (force no-dagesh)
      - ש: ^l (left => ss), ^r (right => sh)
      - א: ^a/^e/^i/^o/^u (vowel choice)
    """
    ir = []
    i = 0
    while i < len(core):
        ch = core[i]
        if not _is_hebrew(ch):
            i += 1
            continue

        unit = {"type": "letter", "letter": ch, "dagesh": None, "shin_type": None, "vowel": None}

        if i + 2 < len(core) and core[i + 1] == "^":
            code = core[i + 2]

            if ch in ("ב", "פ", "כ"):
                if code == "d":
                    unit["dagesh"] = True
                elif code == "h":
                    unit["dagesh"] = False

            elif ch == "ש":
                if code == "l":
                    unit["shin_type"] = "left"
                elif code == "r":
                    unit["shin_type"] = "right"

            elif ch == "א":
                if code in ("a", "e", "i", "o", "u"):
                    unit["vowel"] = code

            i += 3
        else:
            i += 1

        ir.append(unit)

    return ir

def ir_to_kit_core(ir):
    """
    Deterministic: every IR letter produces output (no collapsing),
    so doubled letters in Hebrew remain doubled in KIT (including v/y).
    """
    result = []
    last_vowel = None

    for unit in ir:
        if unit["type"] == "space":
            result.append(unit["value"])
            last_vowel = None
            continue

        ch = unit["letter"]

        # ALEF: vowel + apostrophe (a')
        if ch == "א":
            vowel = unit.get("vowel") or "a"
            result.append(f"\'{vowel}")
            last_vowel = vowel
            continue

        # AYIN: doubles previous vowel if exists; otherwise 'a'
        if ch == "ע":
            if last_vowel:
                result.append(last_vowel)
            else:
                result.append("a")
                last_vowel = "a"
            continue

        mapping = LETTER_MAP.get(ch)
        if mapping is None:
            result.append(ch)
            last_vowel = None
            continue

        if ch == "ש":
            out = "ss" if unit.get("shin_type") == "left" else "sh"
            result.append(out)
            last_vowel = None
            continue

        if isinstance(mapping, dict):
            out = mapping["dagesh_true"] if unit.get("dagesh") is True else mapping["dagesh_false"]
            result.append(out)
            last_vowel = None
            continue

        result.append(mapping)
        last_vowel = None

    return "".join(result)

def hebrew_text_to_kit_core(text: str) -> str:
    """
    Deterministic pipeline:
      - preserves whitespace
      - preserves existing Latin words as-is
      - converts Hebrew acronyms (geresh/gershayim) to ALL-CAPS Latin acronyms
      - supports ~o/~u and ^<code>
      - STRICT doubled-letter preservation: if a Hebrew word contains a doubled letter,
        we bypass lexicon and do character-level conversion so nothing gets "smoothed".
    """
    parts = re.split(r"(\s+)", text)
    out_parts = []

    for part in parts:
        if not part:
            continue
        if part.isspace():
            out_parts.append(part)
            continue

        # Keep anything that already contains Latin letters unchanged
        if LATIN_RE.search(part):
            out_parts.append(part)
            continue

        part = NIQQUD_RE.sub("", part)
        token, hint = _extract_word_hint(part)
        pre, core_raw, post = _split_hebrew_span(token)

        # no hebrew letters
        if core_raw is None:
            out_parts.append(token)
            continue

        # Acronym rule
        if _is_acronym(core_raw):
            out_parts.append(pre + _acronym_to_latin(core_raw) + post)
            continue

        word = _strip_inline_markers(core_raw)

        # STRICT: if the Hebrew spelling has any doubled letter, bypass lexicon
        if _has_double_hebrew_letter(word):
            ir = _core_to_ir(core_raw)
            out_parts.append(pre + ir_to_kit_core(ir) + post)
            continue

        # Lexicon rule
        if word in LEXICON:
            val = LEXICON[word]
            if isinstance(val, dict):
                chosen = val.get(hint) if hint in ("o", "u") else val.get("default")
                out_parts.append(pre + chosen + post)
            else:
                out_parts.append(pre + val + post)
            continue

        # Fallback: character-level IR (preserves doubled letters naturally)
        ir = _core_to_ir(core_raw)
        out_parts.append(pre + ir_to_kit_core(ir) + post)

    return "".join(out_parts)
