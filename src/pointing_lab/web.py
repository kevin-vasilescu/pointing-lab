"""Self-contained browser experiment page generator."""

from __future__ import annotations

from importlib.resources import files
from pathlib import Path


def write_web(out_dir: Path) -> Path:
    """Write the self-contained experiment page to out_dir/index.html.

    Args:
        out_dir: Directory to write into; created if it does not exist.

    Returns:
        The path to the written index.html.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    template = files("pointing_lab.web").joinpath("template.html").read_text(encoding="utf-8")
    lab_js = files("pointing_lab.web").joinpath("lab.js").read_text(encoding="utf-8")
    html = template.replace("/*__LAB_JS__*/", lab_js)
    target = out_dir / "index.html"
    target.write_text(html, encoding="utf-8")
    return target
