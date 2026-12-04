"""Task 3 / Task 6: tìm lỗi track tự động trong file CVAT for video 1.1.

  QCV-22 flicker: thuộc tính đổi rồi đổi lại trong <= 2 frame
  QCV-23 hình giật: polyline/polygon (vạch, mép, vùng) dịch > 10 px giữa 2 frame liền nhau
         (cần người xem lại: có thể do xe di chuyển nhanh, không phải lỗi)
  QCV-24 vòng đời: track bị ngắt quãng (biến mất rồi xuất hiện lại), hoặc chỉ có 1 frame

Chạy:  python code/track_qc.py cvat_export/*.xml        -> in ra và ghi reports/track_qc.csv
"""
import csv
import sys
from pathlib import Path

from common import ROOT
from cvat_io import load_tracks
from metrics import count_flicker, polyline_distance

JUMP_PX = 10.0
BOX_LABELS = {"traffic_light", "traffic_sign", "road_text"}


def shape_shift(a, b) -> float:
    if a.type == "box":
        return max(abs(p - q) for pa, pb in zip(a.points, b.points) for p, q in zip(pa, pb))
    pa, pb = list(a.points), list(b.points)
    if a.type == "polygon":
        pa, pb = pa + pa[:1], pb + pb[:1]
    return polyline_distance(pa, pb)


def check_file(path: Path) -> list:
    issues = []
    for tr in load_tracks(path).values():
        frames = tr.frames()
        if not frames:
            continue
        if len(frames) == 1:
            issues.append((path.name, tr.id, tr.label, frames[0], "QCV-24", "track chỉ có 1 frame"))
        gaps = [(a, b) for a, b in zip(frames, frames[1:]) if b - a > 1]
        for a, b in gaps:
            issues.append((path.name, tr.id, tr.label, b, "QCV-24", f"track mất từ f{a + 2:02d} đến f{b:02d} rồi xuất hiện lại"))
        for k in {k for sh in tr.shapes.values() for k in sh.attrs}:
            vals = [tr.shapes[f].attrs.get(k) for f in frames]
            n = count_flicker(vals)
            if n:
                seq = "".join(f"{v[:1].upper()}" for v in vals)
                issues.append((path.name, tr.id, tr.label, frames[0], "QCV-22", f"{k}: {n} lần đổi qua lại ({seq})"))
        if tr.label in BOX_LABELS or tr.shapes[frames[0]].type == "box":
            continue   # QCV-23 chỉ áp cho đường vạch / vùng; box đèn, biển dịch theo xe là bình thường
        for a, b in zip(frames, frames[1:]):
            if b - a == 1:
                d = shape_shift(tr.shapes[a], tr.shapes[b])
                if d > JUMP_PX:
                    issues.append((path.name, tr.id, tr.label, b, "QCV-23", f"dịch {d:.1f}px so với frame trước (xem lại)"))
    return issues


def main(paths):
    all_issues = []
    for p in paths:
        all_issues += check_file(Path(p))
    out = ROOT / "reports" / "track_qc.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["file", "track_id", "label", "frame_f", "code", "detail"])
        for r in all_issues:
            w.writerow([r[0], r[1], r[2], f"f{r[3] + 1:02d}", r[4], r[5]])
    for r in all_issues:
        print(f"{r[4]} {r[0]} track {r[1]} ({r[2]}) f{r[3] + 1:02d}: {r[5]}")
    print(f"\n{len(all_issues)} vấn đề -> {out}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
