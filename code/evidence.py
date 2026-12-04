"""Tạo ảnh bằng chứng cho form đề xuất sửa guideline (Task 5).

Ảnh đưa ra ngoài nhóm phải làm mờ biển số và mặt người: YOLO11n tìm người và xe
(COCO: person, bicycle, car, motorcycle, bus, truck), làm mờ mạnh cả vùng đó rồi mới cắt ảnh.
Có vẽ nhãn đã gán (màu tím) và ghi số frame. Ảnh ra: docs/img/CRxx_<clip>_blurred.jpg

Chạy (từ thư mục gốc):  python code/evidence.py
"""
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from common import FRAMES_DIR, ROOT, TEAM, frame_name
from cvat_io import load_tracks

BLUR_CLASSES = {0, 1, 2, 3, 5, 7}
OUT = ROOT / "docs" / "img"

# (mã form, clip, file nhãn, các frame 1-based, vùng cắt (x1, y1, x2, y2) hoặc None = cả frame, phóng to)
CASES = [
    ("CR01", "c06", "c06_ann", [9, 10, 11, 12, 13], (820, 180, 1040, 440), 2),
    ("CR02", "c03", "c03_ann1", [1, 5], (380, 180, 900, 300), 2),
    ("CR03", "c02", "c02_ann", [12, 14, 16, 18, 20], (0, 330, 1280, 720), 1),
    ("CR04", "c08", "c08_ann1", [1, 10, 18], (0, 300, 1280, 720), 1),
    # ảnh cho slide (present.pdf)
    ("SL1_c03", "c03", "c03_ann1", [5], None, 0.5),
    ("SL1_c07", "c07", "c07_ann", [10], None, 0.5),
    ("SL1_c08", "c08", "c08_ann1", [10], None, 0.5),
    ("SL1_c09", "c09", "c09_ann", [1], None, 0.5),
    ("SL4_c08", "c08", "c08_ann1", [1, 18], (0, 400, 760, 720), 1),
    ("SL4_c06", "c06", "c06_ann", [9, 10, 11, 13], (820, 180, 1040, 440), 1.4),
]

COLS = {"SL4_c08": 1}  # bố cục ảnh slide 4 (dọc cho vừa thẻ)


def blur_people_vehicles(model, im):
    res = model.predict(im, conf=0.15, verbose=False)[0]
    for (x1, y1, x2, y2), c in zip(res.boxes.xyxy.tolist(), res.boxes.cls.tolist()):
        if int(c) in BLUR_CLASSES:
            box = tuple(int(v) for v in (x1, y1, x2, y2))
            im.paste(im.crop(box).filter(ImageFilter.GaussianBlur(12)), box[:2])
    return im


def draw_labels(im, tracks, f):
    d = ImageDraw.Draw(im)
    for t in tracks.values():
        s = t.shapes.get(f - 1)
        if not s:
            continue
        txt = f"{t.label} {'/'.join(s.attrs.values())}"
        if s.type == "box":
            (x1, y1), (x2, y2) = s.points
            d.rectangle([x1, y1, x2, y2], outline=(255, 0, 255), width=2)
            d.text((x1, y2 + 2), txt, fill=(255, 0, 255))
        else:
            pts = [tuple(p) for p in s.points]
            d.line(pts + ([pts[0]] if s.type == "polygon" else []), fill=(255, 0, 255), width=2)
            d.text(pts[0], txt, fill=(255, 0, 255))


def main():
    from ultralytics import YOLO
    os.chdir(ROOT / ".models")
    model = YOLO("yolo11n.pt")
    OUT.mkdir(parents=True, exist_ok=True)
    for cr, clip, xml, frames, box, k in CASES:
        tracks = load_tracks(ROOT / "cvat_export" / f"{TEAM}_{xml}.xml")
        tiles = []
        for f in frames:
            im = Image.open(FRAMES_DIR / clip / frame_name(clip, f)).convert("RGB")
            im = blur_people_vehicles(model, im)
            if not cr.startswith("SL1"):
                draw_labels(im, tracks, f)
            c = im.crop(box) if box else im
            c = c.resize((round(c.width * k), round(c.height * k)))
            d = ImageDraw.Draw(c)
            d.rectangle([0, 0, 70, 22], fill=(0, 0, 0))
            d.text((6, 5), f"{clip} f{f:02d}", fill=(255, 255, 0))
            tiles.append(c)
        cols = COLS.get(cr) or (len(tiles) if tiles[0].width * len(tiles) <= 2600 else 2)
        rows = -(-len(tiles) // cols)
        w, h = tiles[0].size
        sheet = Image.new("RGB", (w * cols, h * rows), (0, 0, 0))
        for i, t in enumerate(tiles):
            sheet.paste(t, ((i % cols) * w, (i // cols) * h))
        path = OUT / (f"{cr}_blurred.jpg" if cr.startswith("SL") else f"{cr}_{clip}_blurred.jpg")
        sheet.save(path, quality=88)
        print(path.relative_to(ROOT))


if __name__ == "__main__":
    main()
