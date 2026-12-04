"""Các phép đo dùng chung: IoU, ghép cặp, F1, Cohen's kappa, độ lệch đường vạch, ID switch, flicker.

Định nghĩa (ghi vào iaa_report.md để coach đối chiếu):
- Ghép cặp: trong mỗi frame, mỗi lớp, ghép tham lam từ điểm giống cao xuống thấp.
    box, polygon: IoU >= 0.5.
    polyline (lane): biến đường vạch thành dải rộng LANE_WIDTH px rồi tính IoU >= 0.5
    (polyline không có diện tích nên không tính IoU trực tiếp được).
- F1 theo lớp: P = TP / số nhãn của A, R = TP / số nhãn của B, F1 = 2PR / (P + R).
- Độ lệch đường vạch: trung bình khoảng cách đối xứng (px) giữa hai polyline đã ghép. Đạt khi <= 5 px.
- Cohen's kappa: trên các cặp đã ghép, từng thuộc tính. kappa = (po - pe) / (1 - pe).
- ID switch: với mỗi track của A, xét chuỗi track của B được ghép với nó qua các frame;
  mỗi lần track B đổi sang ID khác thì tính 1 (tính theo cả hai chiều A->B và B->A).
- Flicker: số lần thuộc tính đổi giữa 2 frame liền nhau rồi đổi lại trong <= FLICKER_WINDOW frame
  (mẫu A A B A A: tính 2 lần đổi). Nếu có team-gold: số lần đổi mà team-gold không đổi tại frame đó.
"""
from collections import Counter

import numpy as np
from PIL import Image, ImageDraw

IOU_THRESHOLD = 0.5
LANE_WIDTH = 12          # px, độ rộng dải dùng để tính IoU cho polyline
LANE_DEV_PASS = 5.0      # px, quy ước Day 11
FLICKER_WINDOW = 2       # frame


# ---------- hình học ----------
def box_iou(a, b) -> float:
    (ax1, ay1), (ax2, ay2) = a
    (bx1, by1), (bx2, by2) = b
    iw = max(0.0, min(ax2, bx2) - max(ax1, bx1))
    ih = max(0.0, min(ay2, by2) - max(ay1, by1))
    inter = iw * ih
    union = (ax2 - ax1) * (ay2 - ay1) + (bx2 - bx1) * (by2 - by1) - inter
    return inter / union if union > 0 else 0.0


def _mask(shape_type, points, size, lane_width=LANE_WIDTH):
    im = Image.new("1", size, 0)
    d = ImageDraw.Draw(im)
    pts = [tuple(p) for p in points]
    if shape_type == "polygon" and len(pts) >= 3:
        d.polygon(pts, fill=1)
    elif shape_type == "polyline" and len(pts) >= 2:
        d.line(pts, fill=1, width=lane_width)
    elif shape_type == "box":
        d.rectangle([pts[0], pts[1]], fill=1)
    return np.asarray(im, dtype=bool)


def mask_iou(type_a, pts_a, type_b, pts_b, size=(1280, 720)) -> float:
    ma, mb = _mask(type_a, pts_a, size), _mask(type_b, pts_b, size)
    union = np.logical_or(ma, mb).sum()
    return float(np.logical_and(ma, mb).sum() / union) if union else 0.0


def shape_iou(sa, sb, size=(1280, 720)) -> float:
    if sa.type == "box" and sb.type == "box":
        return box_iou(sa.points, sb.points)
    return mask_iou(sa.type, sa.points, sb.type, sb.points, size)


def _densify(pts, step=2.0):
    pts = np.asarray(pts, dtype=float)
    out = [pts[0]]
    for p, q in zip(pts[:-1], pts[1:]):
        n = max(1, int(np.linalg.norm(q - p) / step))
        out.extend(p + (q - p) * (i / n) for i in range(1, n + 1))
    return np.asarray(out)


def _point_seg_dist(P, A, B):
    """Khoảng cách nhỏ nhất từ các điểm P (n,2) đến các đoạn A->B (m,2)."""
    AB = B - A
    L2 = np.maximum((AB ** 2).sum(1), 1e-9)
    t = np.clip(((P[:, None, :] - A[None]) * AB[None]).sum(2) / L2[None], 0, 1)
    proj = A[None] + t[..., None] * AB[None]
    return np.sqrt(((P[:, None, :] - proj) ** 2).sum(2)).min(1)


def polyline_distance(pa, pb) -> float:
    """Trung bình khoảng cách đối xứng (px) giữa hai polyline. Chỉ xét phần chồng nhau theo trục y
    để một người vẽ dài hơn người kia không bị phạt như lệch vị trí."""
    A, B = np.asarray(pa, float), np.asarray(pb, float)
    if len(A) < 2 or len(B) < 2:
        return float("inf")
    ylo = max(A[:, 1].min(), B[:, 1].min())
    yhi = min(A[:, 1].max(), B[:, 1].max())
    dA, dB = _densify(A), _densify(B)
    if yhi > ylo:
        dA = dA[(dA[:, 1] >= ylo) & (dA[:, 1] <= yhi)]
        dB = dB[(dB[:, 1] >= ylo) & (dB[:, 1] <= yhi)]
    if len(dA) == 0 or len(dB) == 0:
        return float("inf")
    d1 = _point_seg_dist(dA, B[:-1], B[1:]).mean()
    d2 = _point_seg_dist(dB, A[:-1], A[1:]).mean()
    return float((d1 + d2) / 2)


# ---------- ghép cặp ----------
def greedy_match(items_a, items_b, sim, threshold=IOU_THRESHOLD):
    """items_*: list; sim(a, b) -> điểm giống. Trả về [(i, j, score)] ghép tham lam từ cao xuống."""
    cand = []
    for i, a in enumerate(items_a):
        for j, b in enumerate(items_b):
            s = sim(a, b)
            if s >= threshold:
                cand.append((s, i, j))
    cand.sort(reverse=True)
    used_a, used_b, out = set(), set(), []
    for s, i, j in cand:
        if i not in used_a and j not in used_b:
            used_a.add(i)
            used_b.add(j)
            out.append((i, j, s))
    return out


def prf(tp: int, n_a: int, n_b: int):
    p = tp / n_a if n_a else (1.0 if n_b == 0 else 0.0)
    r = tp / n_b if n_b else (1.0 if n_a == 0 else 0.0)
    f1 = 2 * p * r / (p + r) if (p + r) else 0.0
    return p, r, f1


# ---------- thuộc tính ----------
def cohen_kappa(a: list, b: list):
    """Cohen's kappa cho hai danh sách nhãn cùng độ dài. Trả None nếu rỗng."""
    n = len(a)
    if n == 0:
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    if pe == 1.0:
        return 1.0 if po == 1.0 else 0.0
    return (po - pe) / (1 - pe)


def count_flicker(values: list, window: int = FLICKER_WINDOW) -> int:
    """values: giá trị thuộc tính theo frame liên tiếp (None = không có shape).
    Đếm số lần đổi thuộc về một lần 'đổi rồi đổi lại' trong <= window frame.
    Ví dụ: R R G R R -> 2 ; R R G G R R (window=2) -> 2 ; R R G G G -> 0."""
    v = [x for x in values if x is not None]
    changes = [i for i in range(1, len(v)) if v[i] != v[i - 1]]
    flick = set()
    for i in changes:
        # tìm lần đổi về lại giá trị trước khi đổi trong vòng `window` frame
        for k in range(i + 1, min(len(v), i + window + 1)):
            if v[k] == v[i - 1] and all(v[m] != v[i - 1] for m in range(i, k)):
                flick.update({i, k})
                break
    return len(flick)


def count_flicker_vs_gold(values: list, gold: list) -> int:
    """Số lần thuộc tính đổi giữa hai frame liền nhau mà team-gold không đổi."""
    n = 0
    for i in range(1, min(len(values), len(gold))):
        if None in (values[i], values[i - 1], gold[i], gold[i - 1]):
            continue
        if values[i] != values[i - 1] and gold[i] == gold[i - 1]:
            n += 1
    return n


def count_id_switches(seq: list) -> int:
    """seq: ID track đối phương được ghép theo từng frame (None = không ghép). Đếm số lần đổi ID."""
    ids = [x for x in seq if x is not None]
    return sum(1 for i in range(1, len(ids)) if ids[i] != ids[i - 1])
