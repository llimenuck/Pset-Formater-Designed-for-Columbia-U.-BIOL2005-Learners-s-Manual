"""Inject src/idx.js into src/app.html and write index.html."""
from pathlib import Path
root = Path(__file__).resolve().parent.parent
html = (root / "src/app.html").read_text(encoding="utf-8")
idx = (root / "src/idx.js").read_text(encoding="utf-8")
(root / "index.html").write_text(html.replace("/*IDX*/", idx), encoding="utf-8")
print("wrote index.html")
