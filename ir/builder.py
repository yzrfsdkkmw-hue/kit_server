def build_ir(text: str):
    """
    Naive IR builder:
    - keeps spaces as explicit units
    - each Hebrew char becomes a 'letter' unit with default None attributes
    """
    ir = []

    for ch in text:
        if ch.isspace():
            ir.append({"type": "space", "value": ch})
            continue

        ir.append({
            "type": "letter",
            "letter": ch,
            "dagesh": None,
            "shin_type": None,
            "vowel": None,   # used mainly for Alef (a/e/i/o/u) later
        })

    return ir
