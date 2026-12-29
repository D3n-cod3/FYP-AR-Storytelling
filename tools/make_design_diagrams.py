"""Generate the Susuyan system design diagrams as draw.io files, and export PNGs.

Run from the project folder:   python tools/make_design_diagrams.py
Output: docs/new-design/ (editable .drawio files) and docs/new-design/PNG/ (images for the report).
PNG export needs draw.io Desktop (https://www.drawio.com); without it only .drawio files are made.
"""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tools.diagrams import activities, architecture, sequences, structure, usecase  # noqa: E402

OUT = ROOT / "docs" / "new-design"
DRAWIO = [Path(r"C:\Program Files\draw.io\draw.io.exe"), Path("/Applications/draw.io.app/Contents/MacOS/draw.io")]


def build(only=None):
    made = []
    groups = [
        ("Activity Diagrams", activities.ALL),
        ("Sequence Diagrams", sequences.ALL),
        ("", {"Use Case Diagram": usecase.use_case, "Class Diagram": structure.class_diagram, "ERD": structure.erd,
              "System Architecture": architecture.architecture}),
    ]
    for folder, diagrams in groups:
        for name, make in diagrams.items():
            if only and only.lower() not in name.lower():
                continue
            made.append(make().save(OUT / folder / f"{name}.drawio"))
    return made


def export(paths):
    exe = next((p for p in DRAWIO if p.exists()), None) or shutil.which("drawio")
    if not exe:
        print("draw.io Desktop not found: skipped PNG export.")
        return
    for path in paths:
        rel = path.relative_to(OUT)
        png = OUT / "PNG" / rel.with_suffix(".png")
        png.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run([str(exe), "-x", "-f", "png", "-b", "20", "-s", "1.5", "-o", str(png), str(path)],
                       check=True, capture_output=True)
        print("exported", png.relative_to(ROOT))


if __name__ == "__main__":
    only = sys.argv[1] if len(sys.argv) > 1 else None
    files = build(only)
    print(f"wrote {len(files)} draw.io files")
    export(files)
