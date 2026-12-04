"""Task 2: đếm giữ / sửa / xoá / bỏ sót bằng cách so file pre-label với file đã sửa trong CVAT.

  giữ   : track pre-label còn nguyên (IoU >= 0.95 ở mọi frame, cùng thuộc tính, cùng số frame)
  sửa   : còn track tương ứng nhưng đổi hình, thuộc tính hoặc số frame
  xoá   : không còn track nào tương ứng
  bỏ sót: track trong file đã sửa không ứng với track pre-label nào (người vẽ thêm)
Track tương ứng: cùng lớp, IoU >= 0.5 ở ít nhất một nửa số frame của track pre-label.
ID switch trước khi sửa: một track đã sửa ứng với k track pre-label -> tính k - 1.

Chạy:  python code/prelabel_eval.py cvat_export/prelabel/DaiTuongTL_c06_prelabel.xml \
                                    cvat_export/DaiTuongTL_c06_ann1.xml [--first 10]
"""
import argparse
from collections import Counter, defaultdict

from cvat_io import load_meta, load_tracks
from metrics import IOU_THRESHOLD, shape_iou

KEEP_IOU = 0.95


def evaluate(pre: dict, fix: dict, size=(1280, 720), first: int | None = None) -> dict:
    pre_list = sorted(pre.values(), key=lambda t: (t.frames()[0] if t.frames() else 0, t.id))
    if first:
        pre_list = pre_list[:first]
    result, matched_fix = [], defaultdict(list)
    for p in pre_list:
        best, best_score = None, 0.0
        for q in fix.values():
            if q.label != p.label:
                continue
            common = [f for f in p.shapes if f in q.shapes]
            hits = sum(1 for f in common if shape_iou(p.shapes[f], q.shapes[f], size) >= IOU_THRESHOLD)
            score = hits / max(1, len(p.shapes))
            if score > best_score:
                best, best_score = q, score
        if best is None or best_score < 0.5:
            result.append((p.id, p.label, "xoá", "không còn track tương ứng"))
            continue
        matched_fix[best.id].append(p.id)
        # CVAT điền frame nội suy vào chỗ track pre-label bị khuyết -> chấp nhận frame thừa nằm trong [đầu, cuối]
        lo, hi = min(p.shapes), max(p.shapes)
        same_frames = set(p.shapes) <= set(best.shapes) and all(lo <= f <= hi for f in best.shapes)
        same_geo = all(shape_iou(p.shapes[f], best.shapes[f], size) >= KEEP_IOU
                       for f in p.shapes if f in best.shapes)
        same_attr = all(p.shapes[f].attrs == best.shapes[f].attrs for f in p.shapes if f in best.shapes)
        if same_frames and same_geo and same_attr:
            result.append((p.id, p.label, "giữ", f"-> track {best.id}"))
        else:
            why = [w for w, ok in (("số frame", same_frames), ("hình", same_geo), ("thuộc tính", same_attr)) if not ok]
            result.append((p.id, p.label, "sửa", f"-> track {best.id}, đổi {', '.join(why)}"))
    missed = [q for q in fix.values() if q.id not in matched_fix]
    id_switch = sum(len(v) - 1 for v in matched_fix.values())
    return {"rows": result, "missed": [(q.id, q.label, len(q.shapes)) for q in missed], "id_switch": id_switch}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prelabel")
    ap.add_argument("fixed")
    ap.add_argument("--first", type=int, default=None, help="chỉ xét N track đầu tiên (lab: 10)")
    a = ap.parse_args()
    meta = load_meta(a.fixed)
    r = evaluate(load_tracks(a.prelabel), load_tracks(a.fixed), (meta["width"], meta["height"]), a.first)
    cnt = Counter(x[2] for x in r["rows"])
    n = len(r["rows"])
    print("| Track pre-label | Lớp | Kết quả | Ghi chú |\n|---|---|---|---|")
    for tid, lb, kind, note in r["rows"]:
        print(f"| {tid} | {lb} | {kind} | {note} |")
    print(f"\nTổng {n} track pre-label: giữ {cnt['giữ']} ({cnt['giữ'] / max(n, 1):.0%}), "
          f"sửa {cnt['sửa']} ({cnt['sửa'] / max(n, 1):.0%}), xoá {cnt['xoá']} ({cnt['xoá'] / max(n, 1):.0%})")
    by_label = Counter(lb for _, lb, _ in r["missed"])
    print(f"Bỏ sót (người vẽ thêm): {len(r['missed'])} track {dict(by_label)}")
    print(f"ID switch trước khi sửa: {r['id_switch']}")


if __name__ == "__main__":
    main()
