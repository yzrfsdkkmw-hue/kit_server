from fastapi import FastAPI
from pydantic import BaseModel

from ir.builder import build_ir
from model.infer import enrich_ir_with_model
from kit_core.converter import ir_to_kit_core

app = FastAPI(title="KIT Server", version="0.3")

class InputText(BaseModel):
    text: str

@app.post("/convert")
def convert_text(data: InputText):
    ir = build_ir(data.text)
    ir = enrich_ir_with_model(ir)
    kit = ir_to_kit_core(ir)

    return {
        "input": data.text,
        "ir": ir,
        "kit_core": kit
    }

@app.get("/")
def root():
    return {"status": "KIT server is running with model attached"}
