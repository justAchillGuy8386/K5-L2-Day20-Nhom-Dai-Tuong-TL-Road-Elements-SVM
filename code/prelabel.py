"""Task 2: chạy pre-label bằng YOLO (COCO) trên 20 frame của một clip và ghi file CVAT for video 1.1.

Model COCO chỉ biết 'traffic light' (lớp 9) và 'stop sign' (lớp 11):
  traffic light -> traffic_light, màu đèn đoán bằng màu điểm ảnh sáng trong box (đỏ / vàng / xanh / unknown)
  stop sign     -> traffic_sign, group=cam
Không có pre-label cho lane, drivable, crosswalk: người gán vẽ tay (keyframe + nội suy).

Chạy:  python code/prelabel.py c06                 # mặc định yolo11n.pt, nối track bằng IoU
       python code/prelabel.py c06 --model yolo11s.pt --conf 0.2
Kết quả: cvat_export/prelabel/<team>_<clip>_prelabel.xml  (CVAT: Actions > Upload annotations > CVAT 1.1)
"""
import argparse
import json

import numpy as np
from PIL import Image

from common import FRAMES_DIR, ROOT, TEAM
from cvat_io import Shape, Track, save_tracks
from metrics import box_iou

COCO_MAP = {9: ("traffic_light", None), 11: ("traffic_sign", {"group": "cam"})}
MIN_BOX_H = 10   # px, quy tắc 3 của guideline
LINK_IOU = 0.15  # IoU tối thiểu để nối box sang track của frame trước (5 fps nên box dịch khá xa)
CENTER_K = 1.5   # nối theo khoảng cách tâm khi IoU thấp
MAX_GAP = 2      # cho phép model bỏ lỡ tối đa 2 frame mà vẫn nối cùng track


def _pts(b):
    return [(b[0], b[1]), (b[2], b[3])]


def link_score(prev, cur) -> float:
    """Điểm nối box cur (frame này) vào track có box cuối là prev. 0 = không nối.
    Ưu tiên IoU; nếu IoU thấp (đèn nhỏ, xe tiến nhanh) thì cho nối khi tâm 2 box cách nhau
    không quá CENTER_K lần chiều cao box, với điểm nhỏ hơn mọi trường hợp IoU đạt."""
    iou = box_iou(_pts(prev), _pts(cur))
    if iou >= LINK_IOU:
        return iou
    h = max(prev[3] - prev[1], cur[3] - cur[1])
    d = ((prev[0] + prev[2] - cur[0] - cur[2]) ** 2 + (prev[1] + prev[3] - cur[1] - cur[3]) ** 2) ** 0.5 / 2
    return 0.1 * (1 - d / (CENTER_K * h)) if d < CENTER_K * h else 0.0


def light_color(img: Image.Image, box) -> str:
    x1, y1, x2, y2 = [int(round(v)) for v in box]
    crop = img.crop((x1, y1, max(x2, x1 + 1), max(y2, y1 + 1))).convert("HSV")
    h, s, v = [np.asarray(c, dtype=np.int32) for c in crop.split()]
    lit = (v > 170) & (s > 90)
    if lit.sum() < 4:
        return "unknown"
    hh = h[lit]
    votes = {
        "red": int(((hh < 14) | (hh > 235)).sum()),
        "yellow": int(((hh >= 14) & (hh < 45)).sum()),
        "green": int(((hh >= 60) & (hh < 140)).sum()),
    }
    best = max(votes, key=votes.get)
    return best if votes[best] >= 0.5 * lit.sum() else "unknown"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clip")
    ap.add_argument("--model", default="yolo11n.pt")
    ap.add_argument("--conf", type=float, default=0.25)
    a = ap.parse_args()

    from ultralytics import YOLO  # import muộn để các script khác không cần cài ultralytics
    model = YOLO(a.model)
    files = sorted((FRAMES_DIR / a.clip).glob("*.jpg"))
    if not files:
        raise SystemExit(f"Không có frame trong frames/{a.clip}")
    w, h = Image.open(files[0]).size

    # Phát hiện từng frame, rồi nối thành track bằng IoU (dễ giải thích hơn ByteTrack,
    # và không bỏ box chưa "xác nhận" như ByteTrack ở 5 fps).
    tracks, last = {}, {}   # last: track_id -> (frame cuối, box cuối)
    for f, path in enumerate(files):
        res = model.predict(str(path), conf=a.conf, classes=list(COCO_MAP), verbose=False)[0]
        img = Image.open(path).convert("RGB")
        dets = [(b, c) for b, c in zip(res.boxes.xyxy.tolist(), res.boxes.cls.int().tolist())
                if b[3] - b[1] >= MIN_BOX_H]
        cands = [tid for tid, (lf, _) in last.items() if f - lf <= MAX_GAP + 1]
        pairs = sorted(((link_score(last[t][1], b), t, i)
                        for t in cands for i, (b, c) in enumerate(dets)
                        if tracks[t].label == COCO_MAP[c][0]), reverse=True)
        used_t, assign = set(), {}
        for s, t, i in pairs:
            if s > 0 and t not in used_t and i not in assign:
                used_t.add(t)
                assign[i] = t
        for i, (box, cls) in enumerate(dets):
            label, fixed = COCO_MAP[cls]
            tid = assign.get(i)
            if tid is None:
                tid = len(tracks)
                tracks[tid] = Track(id=tid, label=label, source="auto")
            attrs = dict(fixed) if fixed else {"color": light_color(img, box), "shape": "circle"}
            tracks[tid].shapes[f] = Shape("box", _pts(box), attrs, keyframe=True)
            last[tid] = (f, box)

    labels = json.loads((ROOT / "guideline" / "cvat_labels.json").read_text(encoding="utf-8"))
    out_dir = ROOT / "cvat_export" / "prelabel"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{TEAM}_{a.clip}_prelabel.xml"
    save_tracks(tracks, out, n_frames=len(files), width=w, height=h,
                task_name=f"{TEAM}_{a.clip}", labels=labels)
    n_shapes = sum(len(t.shapes) for t in tracks.values())
    by_label = {}
    for t in tracks.values():
        by_label[t.label] = by_label.get(t.label, 0) + 1
    print(f"{a.clip}: {len(tracks)} track, {n_shapes} box ({by_label}) -> {out}")


if __name__ == "__main__":
    main()
