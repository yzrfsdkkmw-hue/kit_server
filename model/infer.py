from model.loader import load_model

def enrich_ir_with_model(ir, text=None):
    tok, model = load_model()

    # If you don't yet have the exact prompt/format, keep server working:
    # return ir unchanged when no text provided.
    if not text:
        return ir

    # Minimal safe default: run a seq2seq forward pass without changing IR structure.
    # Replace this with your real decoding + IR-enrichment logic.
    try:
        import torch
        device = next(model.parameters()).device
        inputs = tok(text, return_tensors="pt")
        inputs = {k: v.to(device) for k, v in inputs.items()}
        with torch.no_grad():
            _ = model.generate(**inputs, max_new_tokens=64)
    except Exception:
        pass

    return ir
