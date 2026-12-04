"""Task 7: xuất PDF bằng Chrome/Edge headless (không cần cài thêm gì ngoài gói markdown).

    guideline/guideline_v0.md                 -> guideline_v0.pdf (A4)
    guideline/guideline_v1.md + changelog.md  -> guideline_v1.pdf (A4, nhật ký thay đổi ở cuối)
    slides/present.html                       -> present.pdf (5 slide 16:9; tên thành viên lấy từ slides/team.json)

Chạy:  python code/export_pdf.py              # cả 3 file
       python code/export_pdf.py present      # chỉ slide
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown

from common import ROOT

BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "google-chrome", "chromium", "msedge",
]

DOC_CSS = """
@page { size: A4; margin: 12mm 13mm; }
body { font-family: "Segoe UI", Arial, sans-serif; font-size: 9.6pt; line-height: 1.38; color: #1d2530; }
h1 { font-size: 15pt; margin: 0 0 4px; color: #12355b; }
h2 { font-size: 11.5pt; margin: 10px 0 3px; color: #12355b; border-bottom: 1px solid #c9d3de; padding-bottom: 2px; }
p, li { margin: 2px 0; }
ul, ol { margin: 2px 0 2px 18px; padding: 0; }
table { border-collapse: collapse; width: 100%; margin: 4px 0; font-size: 8.8pt; }
th, td { border: 1px solid #c9d3de; padding: 2px 5px; text-align: left; vertical-align: top; }
th { background: #eef2f6; }
code { font-family: Consolas, monospace; font-size: 8.8pt; background: #f2f4f7; padding: 0 2px; border-radius: 2px; }
blockquote { margin: 4px 0; padding: 3px 8px; border-left: 3px solid #4a7bb7; background: #f5f8fc; }
"""


def browser():
    for b in BROWSERS:
        if Path(b).exists() or shutil.which(b):
            return b
    raise SystemExit("Không tìm thấy Chrome / Edge để in PDF")


def html_to_pdf(html_path: Path, pdf_path: Path):
    with tempfile.TemporaryDirectory() as prof:
        subprocess.run([browser(), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--user-data-dir={prof}", f"--print-to-pdf={pdf_path}", html_path.as_uri()],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    print(pdf_path.relative_to(ROOT))


# v0 phải vừa 1 trang A4 (tiêu chí chấm): chữ nhỏ hơn, lề hẹp hơn, mục 4 và 5 chia 2 cột; nội dung giữ nguyên
ONE_PAGE_CSS = """
@page { size: A4; margin: 8mm 10mm; }
body { font-size: 8.9pt; line-height: 1.3; }
h1 { font-size: 13pt; margin-bottom: 2px; }
h2 { font-size: 10pt; margin: 6px 0 2px; }
table { font-size: 8.3pt; margin: 2px 0; }
th, td { padding: 1px 4px; }
code { font-size: 8.2pt; }
p, li { margin: 1px 0; }
"""


def md_doc(md_files, title, pdf_name, extra_css=""):
    body = "\n\n".join(markdown.markdown(Path(f).read_text(encoding="utf-8"), extensions=["tables"])
                       for f in md_files)
    html = f"<!DOCTYPE html><html lang='vi'><head><meta charset='utf-8'><title>{title}</title>" \
           f"<style>{DOC_CSS}{extra_css}</style></head><body>{body}</body></html>"
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as fh:
        fh.write(html)
    try:
        html_to_pdf(Path(fh.name), ROOT / pdf_name)
    finally:
        os.unlink(fh.name)


def present():
    """Tên thành viên để trong slides/team.json (không đưa lên git), ghép vào {{...}} lúc xuất."""
    src = ROOT / "slides" / "present.html"
    html = src.read_text(encoding="utf-8")
    team_file = ROOT / "slides" / "team.json"
    team = json.loads(team_file.read_text(encoding="utf-8")) if team_file.exists() else {}
    for k, v in team.items():
        if isinstance(v, list):  # bảng: mỗi phần tử là một hàng
            v = "\n".join("        <tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in v)
        html = html.replace("{{" + k + "}}", v)
    html = re.sub(r"\{\{\w+\}\}", "‹tên›", html)
    tmp = src.with_name("_present_build.html")
    tmp.write_text(html, encoding="utf-8")
    try:
        html_to_pdf(tmp, ROOT / "present.pdf")
    finally:
        tmp.unlink()


def main(which):
    if not which or "v0" in which:
        md_doc([ROOT / "guideline" / "guideline_v0.md"], "Guideline v0", "guideline_v0.pdf", ONE_PAGE_CSS)
    if not which or "v1" in which:
        md_doc([ROOT / "guideline" / "guideline_v1.md", ROOT / "changelog.md"], "Guideline v1", "guideline_v1.pdf")
    if not which or "present" in which:
        present()


if __name__ == "__main__":
    main(set(sys.argv[1:]))
