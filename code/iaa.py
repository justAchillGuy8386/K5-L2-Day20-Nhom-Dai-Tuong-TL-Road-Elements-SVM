"""Task 4 / Task 6: đo đồng thuận trên overlap clip.

Đặt file export vào cvat_export/ theo tên <team>_<clip>_<người>.xml, ví dụ:
    DaiTuongTL_c03_ann1.xml, DaiTuongTL_c03_ann2.xml, DaiTuongTL_c03_gold.xml
Chạy:
    python code/iaa.py --version v0                 # sau Round 1
    python code/iaa.py --version v1                 # sau Round 2 (thêm file _gold để tính F1 so với team-gold)
Kết quả: reports/iaa_<version>.json và iaa_report.md (tự gộp v0 và v1 nếu có cả hai).
"""
import argparse
import itertools
import json
import re
from collections import defaultdict
from pathlib import Path

from common import ROOT, TEAM, read_sources
from cvat_io import by_frame, load_meta, load_tracks
from metrics import (IOU_THRESHOLD, LANE_DEV_PASS, LANE_WIDTH, cohen_kappa, count_flicker,
                     count_flicker_vs_gold, count_id_switches, greedy_match, polyline_distance, prf,
                     shape_iou)

REPORTS = ROOT / "reports"


def compare(ta: dict, tb: dict, n_frames: int, size=(1280, 720)) -> dict:
    """So hai bộ nhãn (A, B) của cùng một clip."""
    fa, fb = by_frame(ta), by_frame(tb)
    counts = defaultdict(lambda: [0, 0, 0])          # label -> [tp, n_a, n_b]
    lane_dev = []
    attr_pairs = defaultdict(lambda: ([], []))       # "label.attr" -> (values_a, values_b)
    seq_a2b = defaultdict(lambda: [None] * n_frames)  # track A -> id B theo frame
    seq_b2a = defaultdict(lambda: [None] * n_frames)
    frame_label_f1 = []

    for f in range(n_frames):
        items_a, items_b = fa.get(f, []), fb.get(f, [])
        labels = {x[1] for x in items_a} | {x[1] for x in items_b}
        for lb in labels:
            A = [x for x in items_a if x[1] == lb]
            B = [x for x in items_b if x[1] == lb]
            m = greedy_match(A, B, lambda a, b: shape_iou(a[2], b[2], size), IOU_THRESHOLD)
            c = counts[lb]
            c[0] += len(m); c[1] += len(A); c[2] += len(B)
            frame_label_f1.append((f, lb, prf(len(m), len(A), len(B))[2], len(A), len(B)))
            for i, j, _ in m:
                ida, _, sa = A[i]
                idb, _, sb = B[j]
                seq_a2b[ida][f] = idb
                seq_b2a[idb][f] = ida
                if sa.type == "polyline" and sb.type == "polyline":
                    lane_dev.append(polyline_distance(sa.points, sb.points))
                for k in set(sa.attrs) & set(sb.attrs):
                    va, vb = attr_pairs[f"{lb}.{k}"]
                    va.append(sa.attrs[k]); vb.append(sb.attrs[k])

    per_label = {}
    for lb, (tp, na, nb) in sorted(counts.items()):
        p, r, f1 = prf(tp, na, nb)
        per_label[lb] = {"tp": tp, "n_a": na, "n_b": nb, "precision": p, "recall": r, "f1": f1}
    tp = sum(c[0] for c in counts.values()); na = sum(c[1] for c in counts.values())
    nb = sum(c[2] for c in counts.values())
    kappa = {k: {"kappa": cohen_kappa(va, vb), "n": len(va),
                 "agree": sum(x == y for x, y in zip(va, vb))}
             for k, (va, vb) in sorted(attr_pairs.items())}
    idsw = sum(count_id_switches(s) for s in seq_a2b.values()) + \
           sum(count_id_switches(s) for s in seq_b2a.values())
    return {
        "per_label": per_label,
        "overall": dict(zip(("precision", "recall", "f1"), prf(tp, na, nb)), tp=tp, n_a=na, n_b=nb),
        "lane_dev_px": (sum(lane_dev) / len(lane_dev)) if lane_dev else None,
        "lane_pairs": len(lane_dev),
        "kappa": kappa,
        "id_switch": idsw,
        "worst_frames": sorted(frame_label_f1, key=lambda x: x[2])[:5],
    }


def flicker_of(tracks: dict, n_frames: int, gold: dict | None = None, size=(1280, 720)) -> int:
    """Tổng flicker của một người gán trên một clip."""
    total = 0
    gold_seq = {}
    if gold:   # ghép mỗi track với track gold có nhiều frame IoU>=0.5 nhất
        for tr in tracks.values():
            best, best_n = None, 0
            for g in gold.values():
                if g.label != tr.label:
                    continue
                n = sum(1 for f in tr.shapes if f in g.shapes and shape_iou(tr.shapes[f], g.shapes[f], size) >= IOU_THRESHOLD)
                if n > best_n:
                    best, best_n = g, n
            gold_seq[tr.id] = best
    for tr in tracks.values():
        attrs = {k for sh in tr.shapes.values() for k in sh.attrs}
        for k in attrs:
            vals = [tr.shapes[f].attrs.get(k) if f in tr.shapes else None for f in range(n_frames)]
            g = gold_seq.get(tr.id)
            if g is not None:
                gvals = [g.shapes[f].attrs.get(k) if f in g.shapes else None for f in range(n_frames)]
                total += count_flicker_vs_gold(vals, gvals)
            else:
                total += count_flicker(vals)
    return total


def discover(export_dir: Path, clips: list) -> dict:
    """{clip: {người: path}} cho các file <team>_<clip>_<người>.xml"""
    out = defaultdict(dict)
    pat = re.compile(rf"^{re.escape(TEAM)}_(c\d+)_([A-Za-z0-9]+)\.xml$")
    for p in sorted(export_dir.glob("*.xml")):
        m = pat.match(p.name)
        if m and m.group(1) in clips:
            out[m.group(1)][m.group(2)] = p
    return out


def run(version: str, export_dir: Path) -> dict:
    rows = read_sources()
    overlap = [r["clip_id"] for r in rows if r["overlap"].strip().lower() == "yes"]
    scene = {r["clip_id"]: r["scene"] for r in rows}
    files = discover(export_dir, overlap)
    result = {"version": version, "team": TEAM, "clips": {}}
    for clip in overlap:
        people = files.get(clip, {})
        gold_path = people.pop("gold", None)
        anns = sorted(people)
        if len(anns) < 2:
            print(f"[!] {clip}: cần >= 2 file người gán, đang có {anns}")
            continue
        meta = load_meta(people[anns[0]])
        n = meta["size"] or 20
        size = (meta["width"], meta["height"])
        T = {a: load_tracks(people[a]) for a in anns}
        gold = load_tracks(gold_path) if gold_path else None
        pairs = {f"{a}-{b}": compare(T[a], T[b], n, size) for a, b in itertools.combinations(anns, 2)}
        vs_gold = {a: compare(T[a], gold, n, size) for a in anns} if gold else {}
        result["clips"][clip] = {
            "scene": scene.get(clip), "annotators": anns, "pairs": pairs,
            "flicker": {a: flicker_of(T[a], n, gold, size) for a in anns},
            "vs_gold": vs_gold,
        }
    REPORTS.mkdir(exist_ok=True)
    out = REPORTS / f"iaa_{version}.json"
    out.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Đã ghi {out}")
    return result


# ---------- tổng hợp số ----------
def _avg(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def summary(res: dict) -> dict:
    """Số tổng của một version: trung bình theo cặp người gán, trên cả 2 overlap clip."""
    s = {"f1": [], "label_f1": defaultdict(list), "lane_dev": [], "kappa": defaultdict(list),
         "id_switch": 0, "flicker": 0, "gold_f1": []}
    for clip, c in res["clips"].items():
        for pr in c["pairs"].values():
            s["f1"].append(pr["overall"]["f1"])
            for lb, v in pr["per_label"].items():
                s["label_f1"][f"{clip}:{lb}"].append(v["f1"])
            if pr["lane_dev_px"] is not None:
                s["lane_dev"].append(pr["lane_dev_px"])
            for k, v in pr["kappa"].items():
                if v["kappa"] is not None:
                    s["kappa"][f"{clip}:{k}"].append(v["kappa"])
            s["id_switch"] += pr["id_switch"]
        s["flicker"] += sum(c["flicker"].values())
        s["gold_f1"] += [v["overall"]["f1"] for v in c["vs_gold"].values()]
    return {
        "f1": _avg(s["f1"]),
        "label_f1": {k: _avg(v) for k, v in s["label_f1"].items()},
        "lane_dev": _avg(s["lane_dev"]),
        "kappa_mean": _avg([_avg(v) for v in s["kappa"].values()]),
        "kappa": {k: _avg(v) for k, v in s["kappa"].items()},
        "id_switch": s["id_switch"], "flicker": s["flicker"],
        "gold_f1": _avg(s["gold_f1"]),
    }


def fmt(x, d=2):
    return "—" if x is None else (f"{x:.{d}f}" if isinstance(x, float) else str(x))


def quality_points(f1):
    """Điểm 'Chất lượng nhãn' phần F1 so với team-gold: <=0.50 -> 0, >=0.85 -> 13, ở giữa tuyến tính."""
    if f1 is None:
        return None
    return round(max(0.0, min(1.0, (f1 - 0.50) / 0.35)) * 13, 1)


def write_report():
    versions = {v: json.loads((REPORTS / f"iaa_{v}.json").read_text(encoding="utf-8"))
                for v in ("v0", "v1") if (REPORTS / f"iaa_{v}.json").exists()}
    S = {v: summary(r) for v, r in versions.items()}
    L = [f"# Báo cáo đồng thuận (IAA) · Nhóm Đại Tướng TL ({TEAM})", ""]
    any_res = next(iter(versions.values()))
    L.append("Overlap clip: " + ", ".join(f"{c} ({d['scene']}, người gán: {', '.join(d['annotators'])})"
                                          for c, d in any_res["clips"].items()))
    L += ["", "## Tổng hợp", "", "| Chỉ số | " + " | ".join(S) + " | Ngưỡng |",
          "|---|" + "---|" * len(S) + "---|"]
    L.append("| F1 tổng (IoU ≥ 0,5) | " + " | ".join(fmt(S[v]["f1"]) for v in S) + " | gần 1 |")
    L.append("| Độ lệch đường vạch (px) | " + " | ".join(fmt(S[v]["lane_dev"], 1) for v in S) + f" | ≤ {LANE_DEV_PASS:g} |")
    L.append("| Cohen's kappa (trung bình) | " + " | ".join(fmt(S[v]["kappa_mean"]) for v in S) + " | ≥ 0,8 tốt; < 0,6 sửa |")
    L.append("| ID switch | " + " | ".join(fmt(S[v]["id_switch"]) for v in S) + " | thấp |")
    L.append("| Flicker | " + " | ".join(fmt(S[v]["flicker"]) for v in S) + " | thấp |")
    if any(S[v]["gold_f1"] is not None for v in S):
        L.append("| F1 so với team-gold | " + " | ".join(fmt(S[v]["gold_f1"]) for v in S) + " | ≥ 0,85 = 13 điểm |")

    for v, res in versions.items():
        L += ["", f"## Chi tiết {v}"]
        for clip, c in res["clips"].items():
            for pair, pr in c["pairs"].items():
                L += ["", f"### {clip} · {pair}", "", "| Lớp | TP | Nhãn A | Nhãn B | Precision | Recall | F1 |",
                      "|---|---|---|---|---|---|---|"]
                for lb, x in pr["per_label"].items():
                    L.append(f"| {lb} | {x['tp']} | {x['n_a']} | {x['n_b']} | {fmt(x['precision'])} | {fmt(x['recall'])} | {fmt(x['f1'])} |")
                if pr["kappa"]:
                    L += ["", "| Thuộc tính | Số cặp | Giống | Kappa |", "|---|---|---|---|"]
                    for k, x in pr["kappa"].items():
                        L.append(f"| {k} | {x['n']} | {x['agree']} | {fmt(x['kappa'])} |")
                L.append(f"\nĐộ lệch vạch: {fmt(pr['lane_dev_px'], 1)} px trên {pr['lane_pairs']} cặp · ID switch: {pr['id_switch']}")
            L.append(f"\nFlicker {clip}: " + ", ".join(f"{a}={n}" for a, n in c["flicker"].items()))
            if c["vs_gold"]:
                L.append(f"F1 so với team-gold {clip}: " + ", ".join(
                    f"{a}={fmt(x['overall']['f1'])}" for a, x in c["vs_gold"].items()))

    last = list(S)[-1]
    cand = [(f, f"F1 {k}") for k, f in S[last]["label_f1"].items() if f is not None] + \
           [(kp, f"kappa {k}") for k, kp in S[last]["kappa"].items() if kp is not None]
    L += ["", f"## 3 chỗ đồng thuận thấp nhất ({last}) → xử lý ở Task 5", ""]
    for val, name in sorted(cand)[:3]:
        L.append(f"- {name} = {val:.2f}")
    L += ["", "## Cách tính", "",
          f"- Ghép cặp tham lam theo IoU ≥ {IOU_THRESHOLD} trong từng frame, từng lớp. Polyline được vẽ thành dải {LANE_WIDTH} px để tính IoU.",
          "- F1 tính gộp mọi frame; khi nhóm có 3 người gán thì lấy trung bình các cặp.",
          "- Độ lệch vạch: trung bình khoảng cách đối xứng giữa hai polyline đã ghép, chỉ xét phần chồng nhau theo trục dọc.",
          "- Kappa: Cohen's kappa trên các cặp đã ghép, tính riêng từng thuộc tính rồi lấy trung bình.",
          "- ID switch: số lần một track của người này được ghép với track khác ID của người kia so với frame trước (đếm cả hai chiều).",
          "- Flicker: số lần thuộc tính đổi rồi đổi lại trong ≤ 2 frame; nếu đã có team-gold thì đếm số lần đổi mà team-gold không đổi.",
          "- Code: `code/iaa.py`, `code/metrics.py`; bài test tính tay ở `code/test_metrics.py`."]
    (ROOT / "iaa_report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("Đã ghi iaa_report.md")
    for v in S:
        print(f"{v}: F1={fmt(S[v]['f1'])} lane_dev={fmt(S[v]['lane_dev'], 1)}px kappa={fmt(S[v]['kappa_mean'])} "
              f"IDsw={S[v]['id_switch']} flicker={S[v]['flicker']} goldF1={fmt(S[v]['gold_f1'])} "
              f"-> điểm F1-gold={quality_points(S[v]['gold_f1'])}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default="v0", choices=["v0", "v1"])
    ap.add_argument("--dir", default=str(ROOT / "cvat_export"))
    a = ap.parse_args()
    run(a.version, Path(a.dir))
    write_report()
