"""Kiểm quy cách dữ liệu (Task 0 và Task 6): QCD-25 (nguồn) và QCD-27 (quy cách).

Chạy:  python code/check_data.py
Mã thoát 0 nếu không có lỗi, 1 nếu có lỗi.
"""
import hashlib
import re
import sys
from collections import Counter

import numpy as np
from PIL import Image

from common import (FRAME_WIDTH, FRAMES_DIR, FRAMES_PER_CLIP, RAW_DIR, REQUIRED_COLUMNS, SCENES,
                    SOURCE_TYPES, SOURCES_CSV, TEAM, frame_name, read_sources)

# Hai frame liền nhau có độ lệch điểm ảnh trung bình dưới ngưỡng này coi như trùng (video gốc giật).
NEAR_DUP_THRESHOLD = 1.0

errors, warnings = [], []


def err(code, msg):
    errors.append(f"[{code}] {msg}")


def warn(code, msg):
    warnings.append(f"[{code}] {msg}")


def check_sources(rows):
    with open(SOURCES_CSV, encoding="utf-8-sig") as f:
        header = f.readline().strip().split(",")
    missing_cols = [c for c in REQUIRED_COLUMNS if c not in header]
    if missing_cols:
        err("QCD-25", f"sources.csv thiếu cột: {missing_cols}")

    for row in rows:
        clip = row.get("clip_id", "?")
        for col in ("video_file", "source_type", "url_or_owner", "licence_or_consent", "start_time"):
            val = (row.get(col) or "").strip()
            if not val or val.upper().startswith("TODO"):
                err("QCD-25", f"{clip}: cột {col} chưa có thông tin hợp lệ ({val or 'trống'}) -> Hold")
        if row.get("source_type") not in SOURCE_TYPES:
            err("QCD-25", f"{clip}: source_type '{row.get('source_type')}' không thuộc {sorted(SOURCE_TYPES)}")
        if not (RAW_DIR / row.get("video_file", "")).is_file():
            err("QCD-25", f"{clip}: không thấy file raw/{row.get('video_file')}")
        if not re.fullmatch(r"\d{2}:\d{2}:\d{2}(\.\d+)?", row.get("start_time", "")):
            err("QCD-27", f"{clip}: start_time '{row.get('start_time')}' không đúng dạng hh:mm:ss")
        if row.get("scene") not in SCENES:
            err("QCD-27", f"{clip}: scene '{row.get('scene')}' không thuộc {list(SCENES)}")

    ids = [r["clip_id"] for r in rows]
    dup_ids = [k for k, v in Counter(ids).items() if v > 1]
    if dup_ids:
        err("QCD-27", f"clip_id bị trùng: {dup_ids}")
    vids = [r["video_file"] for r in rows]
    dup_vids = [k for k, v in Counter(vids).items() if v > 1]
    if dup_vids:
        err("QCD-27", f"một video dùng cho nhiều clip: {dup_vids}")
    by_url = {}
    for r in rows:
        if r["url_or_owner"].startswith("http"):
            by_url.setdefault(r["url_or_owner"].split(" ")[0], []).append(r)
    for url, rs in by_url.items():
        if len(rs) > 1:
            clips = [r["clip_id"] for r in rs]
            if all("coach xác nhận" in r["note"].lower() for r in rs):
                warn("QCD-25", f"{clips} cùng video gốc {url} - đã có coach xác nhận (ghi trong note)")
            else:
                err("QCD-25", f"{clips} cùng video gốc {url} - lab yêu cầu 10 video khác nhau")

    # Yêu cầu loại cảnh và overlap
    scene_count = Counter(r["scene"] for r in rows)
    for key, name in SCENES.items():
        if scene_count[key] < 2:
            err("DATA", f"Loại cảnh '{name}' chỉ có {scene_count[key]} clip (cần >= 2)")
    if not any(r["conditions"] in ("dem", "mua") for r in rows):
        warn("DATA", "Chưa có clip ban đêm hoặc trời mưa (khuyến nghị >= 1)")
    overlap = [r["clip_id"] for r in rows if r["overlap"].strip().lower() == "yes"]
    if len(overlap) != 2:
        err("DATA", f"Cần đúng 2 overlap clip, đang có {len(overlap)}: {overlap}")
    elif not any(r["scene"] == "giao_lo_den" for r in rows if r["clip_id"] in overlap):
        warn("DATA", "Overlap clip nên có ít nhất 1 giao lộ có đèn")
    return scene_count, overlap


def check_frames(rows):
    all_hashes = {}
    for row in rows:
        clip = row["clip_id"]
        d = FRAMES_DIR / clip
        files = sorted(d.glob("*")) if d.is_dir() else []
        if len(files) != FRAMES_PER_CLIP:
            err("QCD-27", f"{clip}: có {len(files)} file (cần {FRAMES_PER_CLIP})")
        expected = [frame_name(clip, i) for i in range(1, FRAMES_PER_CLIP + 1)]
        names = [p.name for p in files]
        wrong = sorted(set(names) - set(expected))
        if wrong:
            err("QCD-27", f"{clip}: tên file sai mẫu {TEAM}_{clip}_NNN.jpg: {wrong[:3]}")
        missing = [n for n in expected if n not in names]
        if missing and files:
            err("QCD-27", f"{clip}: thiếu {missing[:3]}")

        prev = None
        for p in files:
            data = p.read_bytes()
            h = hashlib.md5(data).hexdigest()
            if h in all_hashes:
                err("QCD-27", f"frame trùng hoàn toàn: {p.name} = {all_hashes[h]}")
            all_hashes[h] = p.name
            with Image.open(p) as im:
                if im.width != FRAME_WIDTH:
                    err("QCD-27", f"{p.name}: rộng {im.width}px (cần {FRAME_WIDTH})")
                arr = np.asarray(im.convert("L").resize((160, 90)), dtype=np.float32)
            if prev is not None:
                diff = float(np.abs(arr - prev).mean())
                if diff < NEAR_DUP_THRESHOLD:
                    warn("QCD-27", f"{p.name}: gần như trùng frame trước (lệch {diff:.2f}) - video gốc giật?")
            prev = arr


def main():
    rows = read_sources()
    scene_count, overlap = check_sources(rows)
    check_frames(rows)

    print(f"Nhóm: {TEAM} | {len(rows)} clip | overlap: {', '.join(overlap)}")
    print("Loại cảnh: " + " · ".join(f"{SCENES[k]}={scene_count[k]}" for k in SCENES))
    print(f"\nLỖI ({len(errors)}):")
    print("\n".join("  " + e for e in errors) or "  không có")
    print(f"\nCẢNH BÁO ({len(warnings)}):")
    print("\n".join("  " + w for w in warnings) or "  không có")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
