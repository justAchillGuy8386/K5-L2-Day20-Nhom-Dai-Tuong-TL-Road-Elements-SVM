"""Task 0: cắt 20 frame cho mỗi clip trong sources.csv và tạo contact sheet.

Chạy:  python code/extract_frames.py            # tất cả clip
       python code/extract_frames.py c03 c08    # chỉ vài clip
Kết quả:
  frames/cXX/<team>_cXX_001..020.jpg
  contact_sheets/cXX.jpg   (lưới 5 x 4, đủ 20 frame của 1 clip)
  contact_sheet.jpg        (mỗi hàng 1 clip, 10 frame cách đều: f01, f03, ..., f19)
"""
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

from common import (FPS, FRAME_WIDTH, FRAMES_DIR, FRAMES_PER_CLIP, RAW_DIR, ROOT, SCENES,
                    TEAM, ffmpeg_exe, frame_name, read_sources)


def extract(row: dict) -> list:
    clip = row["clip_id"]
    out_dir = FRAMES_DIR / clip
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("*.jpg"):
        old.unlink()
    cmd = [
        ffmpeg_exe(), "-hide_banner", "-loglevel", "error", "-y",
        "-ss", row["start_time"], "-i", str(RAW_DIR / row["video_file"]),
        "-vf", f"fps={FPS},scale={FRAME_WIDTH}:-2",
        "-frames:v", str(FRAMES_PER_CLIP), "-q:v", "2",
        str(out_dir / f"{TEAM}_{clip}_%03d.jpg"),
    ]
    subprocess.run(cmd, check=True)
    files = sorted(out_dir.glob("*.jpg"))
    status = "OK" if len(files) == FRAMES_PER_CLIP else "THIẾU FRAME"
    print(f"{clip}: {row['video_file']} từ {row['start_time']} -> {len(files)} frame  [{status}]")
    return files


def font(size: int):
    for name in ("arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def thumb(path, w: int) -> Image.Image:
    im = Image.open(path).convert("RGB")
    return im.resize((w, round(im.height * w / im.width)))


def clip_sheet(clip: str, files: list, out_path, cols: int = 5, w: int = 320):
    thumbs = [thumb(p, w) for p in files]
    h = max(t.height for t in thumbs)
    rows = -(-len(thumbs) // cols)
    sheet = Image.new("RGB", (cols * w, rows * h), "black")
    draw = ImageDraw.Draw(sheet)
    f = font(18)
    for i, t in enumerate(thumbs):
        x, y = (i % cols) * w, (i // cols) * h
        sheet.paste(t, (x, y))
        draw.rectangle([x, y, x + 52, y + 22], fill="black")
        draw.text((x + 4, y + 2), f"f{i + 1:02d}", fill="yellow", font=f)
    sheet.save(out_path, quality=88)


def overview_sheet(rows: list, all_files: dict, out_path, w: int = 192, step: int = 2):
    label_w = 230
    h = round(w * 9 / 16)
    cols = FRAMES_PER_CLIP // step
    sheet = Image.new("RGB", (label_w + cols * w, len(rows) * h), "black")
    draw = ImageDraw.Draw(sheet)
    f_big, f_small = font(22), font(15)
    for r, row in enumerate(rows):
        y = r * h
        files = all_files.get(row["clip_id"], [])
        draw.text((8, y + 8), row["clip_id"], fill="yellow", font=f_big)
        draw.text((8, y + 40), SCENES.get(row["scene"], row["scene"]), fill="white", font=f_small)
        draw.text((8, y + 60), row["conditions"], fill="white", font=f_small)
        if row["overlap"].strip().lower() == "yes":
            draw.text((8, y + 80), "OVERLAP", fill="orange", font=f_small)
        for c, p in enumerate(files[::step][:cols]):
            t = thumb(p, w).crop((0, 0, w, h))
            sheet.paste(t, (label_w + c * w, y))
    sheet.save(out_path, quality=85)


def main():
    rows = read_sources()
    only = set(sys.argv[1:])
    sheets_dir = ROOT / "contact_sheets"
    sheets_dir.mkdir(exist_ok=True)
    all_files = {}
    for row in rows:
        clip = row["clip_id"]
        if only and clip not in only:
            all_files[clip] = sorted((FRAMES_DIR / clip).glob("*.jpg"))
            continue
        files = extract(row)
        all_files[clip] = files
        if files:
            clip_sheet(clip, files, sheets_dir / f"{clip}.jpg")
    overview_sheet(rows, all_files, ROOT / "contact_sheet.jpg")
    print(f"Đã tạo contact_sheet.jpg và contact_sheets/ ({len(rows)} clip)")


if __name__ == "__main__":
    main()
