MODEL = None

def load_model():
    global MODEL
    if MODEL is None:
        print("Loading model into memory...")
        # TODO: replace with real model loading
        MODEL = "MODEL_LOADED"
    return MODEL
