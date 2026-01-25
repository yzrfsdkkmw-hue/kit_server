import os

MODEL = None
TOKENIZER = None

def load_model():
    global MODEL, TOKENIZER
    if MODEL is not None and TOKENIZER is not None:
        return TOKENIZER, MODEL

    model_dir = os.environ.get("KIT_MODEL_DIR", "").strip()
    if not model_dir:
        raise RuntimeError("KIT_MODEL_DIR is not set (must point to a local model folder like .../models/byt5-kit-v3)")

    from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

    print(f"Loading tokenizer/model from: {model_dir}")
    TOKENIZER = AutoTokenizer.from_pretrained(model_dir, local_files_only=True)
    MODEL = AutoModelForSeq2SeqLM.from_pretrained(model_dir, local_files_only=True)

    try:
        import torch
        if torch.backends.mps.is_available():
            MODEL = MODEL.to("mps")
    except Exception:
        pass

    MODEL.eval()
    return TOKENIZER, MODEL
