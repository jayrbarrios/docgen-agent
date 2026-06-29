"""Theme handling: derive a small, consistent palette from a primary color.

A spec supplies (optionally) a `theme` block; anything missing falls back to
sensible defaults. Builders call `resolve()` once and read the returned dict.
"""

DEFAULT_THEME = {
    "primary": "0B5FA5",   # headers, title bars, accents
    "accent": "1F76C8",
    "text": "1A1A1A",      # body text
    "bg": "FFFFFF",        # slide / page background
    "muted": "5A5A5A",     # meta / secondary text
}


def _hex(c: str) -> str:
    return (c or "").lstrip("#").upper()


def _lum(hexcolor: str) -> float:
    h = _hex(hexcolor)
    if len(h) != 6:
        return 0.5
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return (0.299 * r + 0.587 * g + 0.114 * b) / 255


def on_color(hexcolor: str) -> str:
    """Readable text color (near-black or white) to place on `hexcolor`."""
    return "1A1A1A" if _lum(hexcolor) > 0.6 else "FFFFFF"


def tint(hexcolor: str, factor: float) -> str:
    """Lighten `hexcolor` toward white by `factor` in 0..1."""
    h = _hex(hexcolor)
    if len(h) != 6:
        return h
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    r = int(r + (255 - r) * factor)
    g = int(g + (255 - g) * factor)
    b = int(b + (255 - b) * factor)
    return f"{r:02X}{g:02X}{b:02X}"


def resolve(spec_theme: dict | None) -> dict:
    t = dict(DEFAULT_THEME)
    for k, v in (spec_theme or {}).items():
        if v:
            t[k] = _hex(v)
    t["on_primary"] = on_color(t["primary"])     # text that sits on the primary color
    t["header_tint"] = tint(t["primary"], 0.82)  # light fill for total rows etc.
    return t
