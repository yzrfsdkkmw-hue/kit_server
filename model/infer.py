from model.loader import load_model

def enrich_ir_with_model(ir):
    model = load_model()

    for unit in ir:
        if unit.get("type") != "letter":
            continue

        ch = unit["letter"]

        # ---- DAGESH ----
        if ch in {"ב", "פ", "כ"}:
            unit["dagesh"] = False

        # ---- SHIN ----
        if ch == "ש":
            unit["shin_type"] = "right"

        # ---- ALEF ----
        if ch == "א":
            unit["vowel"] = "a"

        # ---- VAV / YOD ----
        if ch in {"ו", "י"}:
            unit["is_consonant"] = True

        # ---- FINAL HE ----
        if ch == "ה":
            unit["silent"] = False

    return ir
