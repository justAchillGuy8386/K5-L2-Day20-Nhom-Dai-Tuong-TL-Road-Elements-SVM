"""Task 6: lấy mẫu >= 60 nhãn từ các clip riêng để kiểm bằng Phiếu QC 2 -> qc2_sheet.csv

Một "nhãn" = một shape của một track tại một frame. Lấy đều theo clip, cố định seed để lấy lại được.
Cột auto_flag điền sẵn các lỗi QCV mà track_qc.py tìm được ở đúng track đó (để reviewer xem trước).
Cột attrs, occluded: thuộc tính của nhãn tại frame đó. Ảnh từng mẫu (nhãn được kiểm tô vàng, nhãn khác tím):
prelabel_vis/qc2/Sxxx.jpg (không đưa lên git).
Reviewer điền: error_codes (vd "QCV-22;QC1-03"), severity (nang / chinh / nhe / ok), note.

Chạy:  python code/qc_sample.py --n 60
"""
import argparse
import csv
import random
import re
from collections import defaultdict

from PIL import Image, ImageDraw

from common import FRAMES_DIR, ROOT, TEAM, frame_name, read_sources
from cvat_io import load_tracks
from track_qc import check_file


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=60)
    ap.add_argument("--seed", type=int, default=20)
    a = ap.parse_args()
    rows = read_sources()
    private = [r["clip_id"] for r in rows if r["overlap"].strip().lower() != "yes"]
    pat = re.compile(rf"^{re.escape(TEAM)}_(c\d+)_([A-Za-z0-9]+)\.xml$")
    pool, flags, tracks = defaultdict(list), defaultdict(list), {}
    for p in sorted((ROOT / "cvat_export").glob("*.xml")):
        m = pat.match(p.name)
        if not m or m.group(1) not in private:
            continue
        for iss in check_file(p):
            flags[(p.name, iss[1])].append(f"{iss[4]} f{iss[3] + 1:02d}")
        tracks[p.name] = load_tracks(p)
        for tr in tracks[p.name].values():
            for f in tr.frames():
                pool[m.group(1)].append((p.name, m.group(1), f, tr.id, tr.label))
    if not pool:
        raise SystemExit("Chưa có file export của clip riêng trong cvat_export/")
    rnd = random.Random(a.seed)
    clips = sorted(pool)
    per_clip = -(-a.n // len(clips))
    sample = []
    for c in clips:
        items = pool[c][:]
        rnd.shuffle(items)
        sample += items[:per_clip]
    sample = sample[:max(a.n, len(sample))]
    out = ROOT / "qc2_sheet.csv"
    with open(out, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["sample_id", "file", "clip", "frame_f", "track_id", "label", "attrs", "occluded", "auto_flag",
                    "error_codes", "severity", "note"])
        for i, (fn, c, f, tid, lb) in enumerate(sorted(sample, key=lambda x: (x[1], x[2], x[3])), 1):
            sid = f"S{i:03d}"
            sh = tracks[fn][tid].shapes[f]
            attrs = ";".join(f"{k}={v}" for k, v in sh.attrs.items())
            w.writerow([sid, fn, c, f"f{f + 1:02d}", tid, lb, attrs, int(sh.occluded),
                        "; ".join(flags.get((fn, tid), [])), "", "", ""])
            draw_sample(sid, c, f, tid, tracks[fn])
    print(f"{len(sample)} nhãn từ {len(clips)} clip riêng -> {out}")


def draw_sample(sid, clip, f, tid, tracks):
    out = ROOT / "prelabel_vis" / "qc2"
    out.mkdir(parents=True, exist_ok=True)
    im = Image.open(FRAMES_DIR / clip / frame_name(clip, f + 1)).convert("RGB")
    d = ImageDraw.Draw(im)
    for t in sorted(tracks.values(), key=lambda t: t.id == tid):
        s = t.shapes.get(f)
        if not s:
            continue
        col, wd = ((255, 230, 0), 4) if t.id == tid else ((200, 0, 200), 1)
        pts = [tuple(p) for p in s.points]
        if s.type == "box":
            d.rectangle([pts[0], pts[1]], outline=col, width=wd)
        else:
            d.line(pts + ([pts[0]] if s.type == "polygon" else []), fill=col, width=wd)
        if t.id == tid:
            txt = f"{sid} {t.label} " + " ".join(f"{k}={v}" for k, v in s.attrs.items())
            d.rectangle([0, 0, 9 * len(txt), 22], fill=(0, 0, 0))
            d.text((6, 5), f"{clip} f{f + 1:02d} · " + txt, fill=(255, 230, 0))
    im.save(out / f"{sid}.jpg", quality=85)


if __name__ == "__main__":
    main()
