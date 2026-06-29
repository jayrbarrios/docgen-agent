# DocGen Agent (MVP scaffold)

Turn uploaded files into polished Office documents — a **proposal** (`.docx`), an
**Excel report** (`.xlsx`), or a **themed presentation** (`.pptx`) — all generated
locally on the GB10.

This repo is the **deterministic backbone**: a clean JSON *spec* contract plus
three builders that turn a spec into a real file. It runs today with no model.
You add the two intelligent hooks — **extract** and **plan** — to complete the
agent.

```
uploads ─▶ EXTRACT ─▶ PLAN (LLM → spec JSON) ─▶ GENERATE (this repo) ─▶ REVIEW
              ▲hook 1      ▲hook 2                ▲ done                  ▲ optional
```

The principle that makes this reliable: **the model only plans a structured
spec; deterministic code builds the file.** The LLM never emits Office binary.

## What's included

```
docgen/
  theme.py                 # derive a palette from a primary color
  generate.py              # generate(spec) -> file  (dispatcher)
  builders/
    docx_builder.py        # proposal   (python-docx)
    xlsx_builder.py        # report     (openpyxl, live SUM totals, optional chart)
    pptx_builder.py        # presentation (python-pptx, themed)
server.py                  # FastAPI: /generate works now; /author is the agent stub
SPEC.md                    # the JSON contract your planner targets
examples/                  # one spec per type + run_examples.py
requirements.txt
```

## Install & try it

```
pip install -r requirements.txt
cd examples && python run_examples.py        # builds all three into examples/output/
```

The Excel report uses live `SUM()` formulas; recalculate once (e.g. open in
Excel/LibreOffice, or a headless recalc) so cached totals display.

## Run the service (on the GB10)

```
uvicorn server:app --host 0.0.0.0 --port 8200
# POST a spec (see SPEC.md) to /generate and get the file back:
curl -X POST localhost:8200/generate -H "Content-Type: application/json" \
     -d @examples/proposal_spec.json -o proposal.docx
```

## Completing the agent — the two hooks

In `server.py`, the `/author` endpoint is a stub with both hooks marked:

1. **EXTRACT** — reuse your existing `extractors.py` to pull text/data from each
   uploaded docx/pdf/pptx/xlsx/md/html (and your vision tier for images).
2. **PLAN** — prompt your local LLM to turn *(goal + extracted text)* into a spec
   that matches `SPEC.md`. Keep temperature low and instruct it to return JSON
   only, then `json.loads()` it and pass it to `generate()`.

Recommended tools to wire in as the agent grows:
- **sheet-query** for any figures pulled from an uploaded spreadsheet — compute
  them deterministically (text-to-SQL), then drop the results into the spec.
- **RAG / `@kb`** to retrieve the relevant parts of very large inputs instead of
  stuffing everything into the planner's context.
- A **review pass** (render → check → fix) once you want self-correcting output.

## Notes & limitations

- Builders are pure Python — no Office, no GPU; the GPU is only for your planner.
- Faithful extraction of messy/scanned PDFs is the real hard part and lives in
  the EXTRACT hook, not here.
- The spec is intentionally small. Extend it (images, footers, multi-level
  bullets, more slide layouts) as needs grow — add a field, handle it in one
  builder.
