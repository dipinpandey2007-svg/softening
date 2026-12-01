"""Turn report/writeup.md into report/writeup.pdf.

Needs the `markdown` package (present in the UMA environment) and Microsoft Edge (Windows).
Run from softening/:  python src/render_writeup.py
"""

import shutil
import subprocess
import tempfile
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parents[1]
EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
CSS = """
@page{size:A4;margin:12mm 14mm}
body{font:9.3pt/1.26 Calibri,'Segoe UI',sans-serif;color:#111}
h1{font-size:13.5pt;margin:0 0 3px} h2{font-size:11pt;margin:7px 0 2px}
p,ul{margin:3.5px 0} ul{padding-left:18px}
table{border-collapse:collapse;width:100%;margin:4px 0;font-size:8.6pt;break-inside:avoid}
td,th{border:1px solid #bbb;padding:1px 5px;text-align:left}
img{display:block;margin:3px auto 0;width:59%}
em{font-style:italic}
a{color:#1d4f91;text-decoration:none}
ol{margin:3px 0;padding-left:18px;font-size:8pt;line-height:1.2}
"""

source = ROOT / "report" / "writeup.md"
target = source.with_suffix(".pdf")
body = markdown.markdown(source.read_text(encoding="utf-8"), extensions=["tables"])
html = (f"<!doctype html><meta charset='utf-8'><base href='{source.parent.as_uri()}/'>"
        f"<title>Softening write-up</title><style>{CSS}</style>{body}")

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    page = Path(tmp) / "writeup.html"
    page.write_text(html, encoding="utf-8")
    # Print to a fresh file first: Edge can fail to overwrite an open PDF without any error.
    fresh = Path(tmp) / "writeup.pdf"
    subprocess.run([str(EDGE), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--user-data-dir={Path(tmp) / 'profile'}", f"--print-to-pdf={fresh}",
                    page.as_uri()], check=True, timeout=120)
    if not fresh.exists():
        raise SystemExit("Edge did not produce a PDF")
    shutil.copyfile(fresh, target)  # raises an error if the target is locked
print(f"Wrote {target}")
