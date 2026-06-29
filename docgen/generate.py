"""Dispatcher: take a spec dict and build the right artifact.

    from docgen.generate import generate
    path = generate(spec, out_dir="outputs")
"""
import os

from .builders.docx_builder import build_proposal
from .builders.xlsx_builder import build_report
from .builders.pptx_builder import build_presentation

_EXT = {"proposal": ".docx", "report": ".xlsx", "presentation": ".pptx"}
_BUILDERS = {"proposal": build_proposal, "report": build_report, "presentation": build_presentation}


def _safe(name: str, fallback: str) -> str:
    s = "".join(c for c in (name or "") if c.isalnum() or c in " -_").strip()
    return (s or fallback)[:60]


def generate(spec: dict, out_dir: str = "outputs") -> str:
    """Build the artifact described by `spec`. Returns the output file path."""
    dt = spec.get("doc_type")
    if dt not in _BUILDERS:
        raise ValueError(f"unknown doc_type {dt!r}; expected one of {list(_BUILDERS)}")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, _safe(spec.get("title"), dt) + _EXT[dt])
    return _BUILDERS[dt](spec, path)
