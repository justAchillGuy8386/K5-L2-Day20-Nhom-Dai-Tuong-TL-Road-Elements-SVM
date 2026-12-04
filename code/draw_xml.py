"""Vẽ nhãn từ file CVAT for video 1.1 lên 20 frame và ghép thành lưới 5 x 4 để xem nhanh.

Chạy:  python code/draw_xml.py cvat_export/prelabel/DaiTuongTL_c03_prelabel.xml c03
Kết quả: prelabel_vis/<tên file xml>.jpg  (thư mục này không đưa lên GitHub vì chứa ảnh)
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from common import FRAMES_DIR, ROOT
from cvat_io import load_tracks

COLORS = {lb["name"]: lb["color"] for lb in
          json.loads((ROOT / "guideline" / "cvat_labels.json").read_text(encoding="utf-8"))}


def font(size):
    try:
        return ImageFont.truetype("arial.ttf", size)
    except OSError:
        return ImageFont.load_default()


def main(xml_path, clip, cols=5, w=480):
    tracks = load_tracks(xml_path)
    files = sorted((FRAMES_DIR / clip).glob("*.jpg"))
    f_small, f_big = font(16), font(26)
    tiles = []
    for f, p in enumerate(files):
        im = Image.open(p).convert("RGB")
        d = ImageDraw.Draw(im)
        for tr in tracks.values():
            sh = tr.shapes.get(f)
            if not sh:
                continue
            col = COLORS.get(tr.label, "#ffffff")
            if sh.type == "box":
                d.rectangle([sh.points[0], sh.points[1]], outline=col, width=3)
            elif sh.type == "polygon":
                d.polygon([tuple(x) for x in sh.points], outline=col, width=3)
            else:
                d.line([tuple(x) for x in sh.points], fill=col, width=4)
            tag = f"#{tr.id} " + " ".join(v[:5] for v in sh.attrs.values()) + (" occ" if sh.occluded else "")
            x, y = sh.points[0]
            d.text((x, max(0, y - 18)), tag, fill=col, font=f_small, stroke_width=2, stroke_fill="black")
        d.text((10, 8), f"f{f + 1:02d}", fill="yellow", font=f_big, stroke_width=2, stroke_fill="black")
        tiles.append(im.resize((w, round(im.height * w / im.width))))
    h = max(t.height for t in tiles)
    sheet = Image.new("RGB", (cols * w, -(-len(tiles) // cols) * h))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % cols) * w, (i // cols) * h))
    out = ROOT / "prelabel_vis" / (Path(xml_path).stem + ".jpg")
    out.parent.mkdir(exist_ok=True)
    sheet.save(out, quality=85)
    print(out)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
