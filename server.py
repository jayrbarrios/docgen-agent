"""
DocGen Agent — FastAPI service (runs on the GB10, pure Python).

    pip install -r requirements.txt
    uvicorn server:app --host 0.0.0.0 --port 8200

Endpoints
---------
POST /generate   Give it a finished spec (JSON body following SPEC.md) and it
                 returns the built .docx/.xlsx/.pptx. This is the deterministic
                 backbone — it works today, no model required.

POST /author     The full agent loop, left as a STUB with two clearly marked
                 hooks for you to wire on the GB10:
                   1) EXTRACT  — reuse your existing extractors.py
                   2) PLAN     — call your local LLM to emit a spec (SPEC.md)
                 then hand the spec to generate().
"""
import os

from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import FileResponse, JSONResponse

from docgen.generate import generate

app = FastAPI(title="DocGen Agent", version="0.1")
OUT_DIR = "/tmp/docgen"


@app.get("/health")
async def health():
    return {"ok": True, "doc_types": ["proposal", "report", "presentation"]}


@app.post("/generate")
async def generate_endpoint(spec: dict):
    """Deterministic backbone: spec JSON -> file."""
    try:
        path = generate(spec, out_dir=OUT_DIR)
    except Exception as e:  # noqa: BLE001
        return JSONResponse({"error": str(e)}, status_code=400)
    return FileResponse(path, filename=os.path.basename(path))


@app.post("/author")
async def author_endpoint(goal: str = Form(...), doc_type: str = Form(...),
                          files: list[UploadFile] = File(default=[])):
    """STUB — wire the two hooks below, then call generate()."""
    # ---- HOOK 1: EXTRACT (reuse your extractors.py) -----------------------
    #   sources = []
    #   for f in files:
    #       ext = os.path.splitext(f.filename)[1].lstrip(".").lower()
    #       sources.append(EXTRACTORS[ext](await f.read()))
    #
    # ---- HOOK 2: PLAN (your local LLM -> a spec dict per SPEC.md) ----------
    #   spec = plan_spec(goal=goal, doc_type=doc_type, sources=sources)
    #   # prompt the model to return ONLY JSON matching the SPEC.md contract,
    #   # then json.loads() it. Keep temperature low for structure.
    #
    # ---- GENERATE ----------------------------------------------------------
    #   path = generate(spec, out_dir=OUT_DIR)
    #   return FileResponse(path, filename=os.path.basename(path))
    return JSONResponse(
        {
            "status": "stub",
            "todo": [
                "HOOK 1: extract text/data from uploads with extractors.py",
                "HOOK 2: call the local planner LLM to produce a spec (see SPEC.md)",
                "then: return generate(spec)",
            ],
            "received": {"goal": goal, "doc_type": doc_type,
                         "files": [f.filename for f in files]},
        },
        status_code=501,
    )
