"""Kiểm code đo bằng ví dụ tính tay nhỏ (làm trước khi chạy trên dữ liệu thật).

Chạy:  python code/test_metrics.py
"""
import tempfile
from pathlib import Path

from cvat_io import Shape, Track, load_tracks, save_tracks
from metrics import (box_iou, cohen_kappa, count_flicker, count_flicker_vs_gold, count_id_switches,
                     greedy_match, polyline_distance, prf)


def close(a, b, eps=1e-6):
    return abs(a - b) < eps


def test_box_iou():
    # 2 hình vuông 10x10 lệch 5 px: giao 50, hợp 150 -> 1/3
    assert close(box_iou([(0, 0), (10, 10)], [(5, 0), (15, 10)]), 1 / 3)
    assert box_iou([(0, 0), (10, 10)], [(20, 20), (30, 30)]) == 0


def test_f1():
    # A gán 8 nhãn, B gán 10 nhãn, khớp 6: P = 6/8 = 0.75, R = 6/10 = 0.6, F1 = 2*0.45/1.35 = 0.6667
    p, r, f1 = prf(6, 8, 10)
    assert close(p, 0.75) and close(r, 0.6) and close(f1, 2 / 3)


def test_greedy_match():
    A = [[(0, 0), (10, 10)], [(100, 100), (110, 110)]]
    B = [[(1, 0), (11, 10)], [(300, 300), (310, 310)]]
    m = greedy_match(A, B, box_iou, 0.5)
    assert [(i, j) for i, j, _ in m] == [(0, 0)]


def test_kappa():
    # 10 cặp màu đèn, 8 cặp giống. A: 6 red 4 green; B: 6 red 4 green (lệch ở vị trí 6 và 10)
    a = ["red"] * 6 + ["green"] * 4
    b = ["red"] * 5 + ["green"] + ["green"] * 3 + ["red"]
    # po = 0.8 ; pe = 0.6*0.6 + 0.4*0.4 = 0.52 ; kappa = (0.8-0.52)/(1-0.52) = 0.5833
    assert close(cohen_kappa(a, b), 0.28 / 0.48)
    # A: 6 red 4 green; B: 5 red 5 green, chỉ lệch ở vị trí 6 -> po = 0.9
    # pe = 0.6*0.5 + 0.4*0.5 = 0.5 ; kappa = (0.9-0.5)/0.5 = 0.8
    b2 = ["red"] * 5 + ["green"] * 5
    assert close(cohen_kappa(a, b2), 0.8)
    assert cohen_kappa(["red"] * 5, ["red"] * 5) == 1.0


def test_flicker():
    assert count_flicker(list("RRGRR")) == 2        # đổi R->G rồi G->R ngay: 2 lần đổi là flicker
    assert count_flicker(list("RRGGRR")) == 2       # quay lại trong 2 frame: vẫn là flicker
    assert count_flicker(list("RRGGG")) == 0        # đèn đổi thật 1 lần
    assert count_flicker(list("RRRYYYGGG")) == 0    # chu kỳ đèn thật
    assert count_flicker(list("RGRGR")) == 4
    assert count_flicker_vs_gold(list("RRGRR"), list("RRRRR")) == 2
    assert count_flicker_vs_gold(list("RRGGG"), list("RRGGG")) == 0


def test_id_switch():
    assert count_id_switches([1, 1, None, 1, 2, 2, 1]) == 2
    assert count_id_switches([None, None]) == 0


def test_polyline_distance():
    # hai đường thẳng đứng song song cách nhau 4 px
    assert close(polyline_distance([(100, 700), (100, 400)], [(104, 700), (104, 400)]), 4.0, 1e-3)


def test_cvat_roundtrip():
    tr = Track(id=0, label="traffic_light")
    tr.shapes[0] = Shape("box", [(10, 10), (20, 40)], {"color": "red"})
    tr.shapes[1] = Shape("box", [(11, 10), (21, 40)], {"color": "red"}, occluded=True)
    ln = Track(id=1, label="lane")
    ln.shapes[0] = Shape("polyline", [(100, 700), (300, 400)], {"line_type": "dashed", "color": "white"})
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "t.xml"
        save_tracks({0: tr, 1: ln}, p, n_frames=20)
        back = load_tracks(p)
    assert sorted(back[0].shapes) == [0, 1]          # shape outside="1" ở frame 2 bị bỏ qua
    assert back[0].shapes[1].occluded and back[0].shapes[1].attrs == {"color": "red"}
    assert back[1].shapes[0].type == "polyline" and len(back[1].shapes[0].points) == 2


if __name__ == "__main__":
    n = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            n += 1
            print(f"OK  {name}")
    print(f"\n{n}/{n} test đạt")
