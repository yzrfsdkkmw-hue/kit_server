"""
Single place to manage lexicon + safe derivations.
"""

# You asked: pronouns -> if they contain ה, use "ha"
# If later you want to revert: set PRONOUN_HEH_PREFIX = "h"
PRONOUN_HEH_PREFIX = "ha"   # "ha" or "h"

def _apply_prefix(value, kit_prefix: str):
    if isinstance(value, dict):
        return {k: kit_prefix + v for k, v in value.items()}
    return kit_prefix + value

def _apply_suffix(value, kit_suffix: str):
    if isinstance(value, dict):
        return {k: v + kit_suffix for k, v in value.items()}
    return value + kit_suffix

def build_lexicon():
    # Fixed exact forms
    FIXED = {
        # From your spec/examples
        "אדם": "a'dam",
        "אין": "e'n",
        "של": "shel",
        "על": "aal",
        "לו": "lo",
        "בהם": "bahem",
        "אליו": "e'lav",
        "ממנו": "mimeno",
        # "עליה" has 2 senses in the doc; keep 1 as default for now
        "עליה": "aaliya",

        # Your earlier rules/tests
        "עם": "iim",
        "כל": "kol",

        "כח": "khoax",
        "כוח": "khoax",

        "פיתוח": "pyittuax",

        "נוח": "noax",
        "מנוח": "manoax",
        "מפוח": "mapoax",
        "מרוח": "maruax",
        "שכוח": "shakhuax",
        "זנוח": "zanuax",
        "דלוח": "daluax",
        "תנוח": "ttanuax",
    }

    # Pronouns (you requested: if there is ה -> use ha-)
    # NOTE: These are deterministic placeholders; adjust if you want different vowel choices.
    PRONOUNS = {
        "הוא": f"{PRONOUN_HEH_PREFIX}u'",
        "היא": f"{PRONOUN_HEH_PREFIX}i'",
        "הם": f"{PRONOUN_HEH_PREFIX}em",
        "הן": f"{PRONOUN_HEH_PREFIX}en",
    }
    FIXED.update(PRONOUNS)

    # Ambiguous forms (chosen by ~o/~u)
    AMBIGUOUS = {
        "לקוח": {"default": "laqoax", "o": "laqoax", "u": "laquax"},
    }

    # Derivations (deterministic)
    # IMPORTANT: ה־ (definite article / prefix) is "ha" (not "h")
    PREFIX_RULES = {
        "ו": "v",
        "ה": "ha",
        "ב": "bh",
        "ל": "l",
        "מ": "m",
        "ש": "sh",
        "כ": "kh",
    }

    SUFFIX_RULES = {
        "ה": "ah",
        "ים": "im",
    }

    BASES = {
        "פיתוח": {"prefixes": ["ו", "ה", "ב", "ל", "מ", "ש"], "suffixes": ["ה", "ים"]},
        "מפוח":  {"prefixes": ["ו", "ה", "ב", "ל", "מ", "ש"], "suffixes": []},
        "שכוח":  {"prefixes": ["ו", "ה", "ב", "ל", "מ", "ש"], "suffixes": []},
        "לקוח": {"default": "laqoax", "o": "laqoax", "u": "laquax"},
    }

    lex = {}
    lex.update(FIXED)
    lex.update(AMBIGUOUS)

    # Generate: prefixed / suffixed / prefix+suffix forms for selected bases
    for base_he, cfg in BASES.items():
        if base_he not in lex:
            continue

        base_val = lex[base_he]
        prefixes = cfg.get("prefixes", [])
        suffixes = cfg.get("suffixes", [])

        for p in prefixes:
            if p in PREFIX_RULES:
                he_form = p + base_he
                if he_form not in lex:
                    lex[he_form] = _apply_prefix(base_val, PREFIX_RULES[p])

        for s in suffixes:
            if s in SUFFIX_RULES:
                he_form = base_he + s
                if he_form not in lex:
                    lex[he_form] = _apply_suffix(base_val, SUFFIX_RULES[s])

        for p in prefixes:
            if p not in PREFIX_RULES:
                continue
            for s in suffixes:
                if s not in SUFFIX_RULES:
                    continue
                he_form = p + base_he + s
                if he_form not in lex:
                    tmp = _apply_prefix(base_val, PREFIX_RULES[p])
                    lex[he_form] = _apply_suffix(tmp, SUFFIX_RULES[s])

    return lex
