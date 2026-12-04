# Báo cáo đồng thuận (IAA) · Nhóm Đại Tướng TL (DaiTuongTL)

Overlap clip: c03 (giao_lo_den, người gán: ann1, ann2, ann3), c08 (hem_vach_mo, người gán: ann1, ann2, ann3)

> **Ghi chú (nhóm chốt, không gán lại):** ở cả Round 1 và Round 2, bản export của ann1, ann2, ann3 trên c03 và c08 giống hệt nhau; team-gold (Round 2) cũng giống hệt bản ann. Vì vậy F1, kappa đều 1,00 và không có chỗ bất đồng. Số liệu dưới đây phản ánh đúng dữ liệu đã nộp, không phải các lần gán độc lập.

## Thay đổi Round 1 → Round 2 (theo guideline v1)

| Clip | Thay đổi | Form |
|---|---|---|
| c08 (ann1–3, gold) | Track `road_curb`: `curb_type` f01–f17 `painted_kerb` → `kerb`; f18–f20 giữ `painted_kerb` (đoạn sơn đỏ-trắng chiếm quá nửa phần mép đường ở nửa dưới ảnh) | CR-DaiTuongTL-04 |
| c03 gold | Bỏ 18 track pre-label (gồm track bảng đếm ngược 20 box), thay bằng 16 track đã chốt | CR-DaiTuongTL-02 |
| c03 ann1–3 | Không đổi: CR-01..04 không ảnh hưởng nhãn c03 | — |

## Tổng hợp

| Chỉ số | v0 | v1 | Ngưỡng |
|---|---|---|---|
| F1 tổng (IoU ≥ 0,5) | 1.00 | 1.00 | gần 1 |
| Độ lệch đường vạch (px) | 0.0 | 0.0 | ≤ 5 |
| Cohen's kappa (trung bình) | 1.00 | 1.00 | ≥ 0,8 tốt; < 0,6 sửa |
| ID switch | 0 | 0 | thấp |
| Flicker | 0 | 0 | thấp |
| F1 so với team-gold | — (Round 1 chưa có gold; task gold còn là pre-label) | 1.00 | ≥ 0,85 = 13 điểm |

## Chi tiết v0

### c03 · ann1-ann2

| Lớp | TP | Nhãn A | Nhãn B | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| crosswalk | 40 | 40 | 40 | 1.00 | 1.00 | 1.00 |
| drivable | 20 | 20 | 20 | 1.00 | 1.00 | 1.00 |
| lane | 40 | 40 | 40 | 1.00 | 1.00 | 1.00 |
| road_curb | 40 | 40 | 40 | 1.00 | 1.00 | 1.00 |
| stop_line | 20 | 20 | 20 | 1.00 | 1.00 | 1.00 |
| traffic_light | 80 | 80 | 80 | 1.00 | 1.00 | 1.00 |
| traffic_sign | 80 | 80 | 80 | 1.00 | 1.00 | 1.00 |

| Thuộc tính | Số cặp | Giống | Kappa |
|---|---|---|---|
| lane.color | 40 | 40 | 1.00 |
| lane.line_type | 40 | 40 | 1.00 |
| road_curb.curb_type | 40 | 40 | 1.00 |
| traffic_light.color | 80 | 80 | 1.00 |
| traffic_light.shape | 80 | 80 | 1.00 |
| traffic_sign.group | 80 | 80 | 1.00 |

Độ lệch vạch: 0.0 px trên 100 cặp · ID switch: 0

### c03 · ann1-ann3

| Lớp | TP | Nhãn A | Nhãn B | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| crosswalk | 40 | 40 | 40 | 1.00 | 1.00 | 1.00 |
| drivable | 20 | 20 | 20 | 1.00 | 1.00 | 1.00 |
| lane | 40 | 40 | 40 | 1.00 | 1.00 | 1.00 |
| road_curb | 40 | 40 | 40 | 1.00 | 1.00 | 1.00 |
| stop_line | 20 | 20 | 20 | 1.00 | 1.00 | 1.00 |
| traffic_light | 80 | 80 | 80 | 1.00 | 1.00 | 1.00 |
| traffic_sign | 80 | 80 | 80 | 1.00 | 1.00 | 1.00 |

| Thuộc tính | Số cặp | Giống | Kappa |
|---|---|---|---|
| lane.color | 40 | 40 | 1.00 |
| lane.line_type | 40 | 40 | 1.00 |
| road_curb.curb_type | 40 | 40 | 1.00 |
| traffic_light.color | 80 | 80 | 1.00 |
| traffic_light.shape | 80 | 80 | 1.00 |
| traffic_sign.group | 80 | 80 | 1.00 |

Độ lệch vạch: 0.0 px trên 100 cặp · ID switch: 0

### c03 · ann2-ann3

| Lớp | TP | Nhãn A | Nhãn B | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| crosswalk | 40 | 40 | 40 | 1.00 | 1.00 | 1.00 |
| drivable | 20 | 20 | 20 | 1.00 | 1.00 | 1.00 |
| lane | 40 | 40 | 40 | 1.00 | 1.00 | 1.00 |
| road_curb | 40 | 40 | 40 | 1.00 | 1.00 | 1.00 |
| stop_line | 20 | 20 | 20 | 1.00 | 1.00 | 1.00 |
| traffic_light | 80 | 80 | 80 | 1.00 | 1.00 | 1.00 |
| traffic_sign | 80 | 80 | 80 | 1.00 | 1.00 | 1.00 |

| Thuộc tính | Số cặp | Giống | Kappa |
|---|---|---|---|
| lane.color | 40 | 40 | 1.00 |
| lane.line_type | 40 | 40 | 1.00 |
| road_curb.curb_type | 40 | 40 | 1.00 |
| traffic_light.color | 80 | 80 | 1.00 |
| traffic_light.shape | 80 | 80 | 1.00 |
| traffic_sign.group | 80 | 80 | 1.00 |

Độ lệch vạch: 0.0 px trên 100 cặp · ID switch: 0

Flicker c03: ann1=0, ann2=0, ann3=0

### c08 · ann1-ann2

| Lớp | TP | Nhãn A | Nhãn B | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| drivable | 20 | 20 | 20 | 1.00 | 1.00 | 1.00 |
| road_curb | 20 | 20 | 20 | 1.00 | 1.00 | 1.00 |
| traffic_sign | 12 | 12 | 12 | 1.00 | 1.00 | 1.00 |

| Thuộc tính | Số cặp | Giống | Kappa |
|---|---|---|---|
| road_curb.curb_type | 20 | 20 | 1.00 |
| traffic_sign.group | 12 | 12 | 1.00 |

Độ lệch vạch: 0.0 px trên 20 cặp · ID switch: 0

### c08 · ann1-ann3

| Lớp | TP | Nhãn A | Nhãn B | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| drivable | 20 | 20 | 20 | 1.00 | 1.00 | 1.00 |
| road_curb | 20 | 20 | 20 | 1.00 | 1.00 | 1.00 |
| traffic_sign | 12 | 12 | 12 | 1.00 | 1.00 | 1.00 |

| Thuộc tính | Số cặp | Giống | Kappa |
|---|---|---|---|
| road_curb.curb_type | 20 | 20 | 1.00 |
| traffic_sign.group | 12 | 12 | 1.00 |

Độ lệch vạch: 0.0 px trên 20 cặp · ID switch: 0

### c08 · ann2-ann3

| Lớp | TP | Nhãn A | Nhãn B | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| drivable | 20 | 20 | 20 | 1.00 | 1.00 | 1.00 |
| road_curb | 20 | 20 | 20 | 1.00 | 1.00 | 1.00 |
| traffic_sign | 12 | 12 | 12 | 1.00 | 1.00 | 1.00 |

| Thuộc tính | Số cặp | Giống | Kappa |
|---|---|---|---|
| road_curb.curb_type | 20 | 20 | 1.00 |
| traffic_sign.group | 12 | 12 | 1.00 |

Độ lệch vạch: 0.0 px trên 20 cặp · ID switch: 0

Flicker c08: ann1=0, ann2=0, ann3=0

## Chi tiết v1

### c03 · ann1-ann2

| Lớp | TP | Nhãn A | Nhãn B | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| crosswalk | 40 | 40 | 40 | 1.00 | 1.00 | 1.00 |
| drivable | 20 | 20 | 20 | 1.00 | 1.00 | 1.00 |
| lane | 40 | 40 | 40 | 1.00 | 1.00 | 1.00 |
| road_curb | 40 | 40 | 40 | 1.00 | 1.00 | 1.00 |
| stop_line | 20 | 20 | 20 | 1.00 | 1.00 | 1.00 |
| traffic_light | 80 | 80 | 80 | 1.00 | 1.00 | 1.00 |
| traffic_sign | 80 | 80 | 80 | 1.00 | 1.00 | 1.00 |

| Thuộc tính | Số cặp | Giống | Kappa |
|---|---|---|---|
| lane.color | 40 | 40 | 1.00 |
| lane.line_type | 40 | 40 | 1.00 |
| road_curb.curb_type | 40 | 40 | 1.00 |
| traffic_light.color | 80 | 80 | 1.00 |
| traffic_light.shape | 80 | 80 | 1.00 |
| traffic_sign.group | 80 | 80 | 1.00 |

Độ lệch vạch: 0.0 px trên 100 cặp · ID switch: 0

### c03 · ann1-ann3

| Lớp | TP | Nhãn A | Nhãn B | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| crosswalk | 40 | 40 | 40 | 1.00 | 1.00 | 1.00 |
| drivable | 20 | 20 | 20 | 1.00 | 1.00 | 1.00 |
| lane | 40 | 40 | 40 | 1.00 | 1.00 | 1.00 |
| road_curb | 40 | 40 | 40 | 1.00 | 1.00 | 1.00 |
| stop_line | 20 | 20 | 20 | 1.00 | 1.00 | 1.00 |
| traffic_light | 80 | 80 | 80 | 1.00 | 1.00 | 1.00 |
| traffic_sign | 80 | 80 | 80 | 1.00 | 1.00 | 1.00 |

| Thuộc tính | Số cặp | Giống | Kappa |
|---|---|---|---|
| lane.color | 40 | 40 | 1.00 |
| lane.line_type | 40 | 40 | 1.00 |
| road_curb.curb_type | 40 | 40 | 1.00 |
| traffic_light.color | 80 | 80 | 1.00 |
| traffic_light.shape | 80 | 80 | 1.00 |
| traffic_sign.group | 80 | 80 | 1.00 |

Độ lệch vạch: 0.0 px trên 100 cặp · ID switch: 0

### c03 · ann2-ann3

| Lớp | TP | Nhãn A | Nhãn B | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| crosswalk | 40 | 40 | 40 | 1.00 | 1.00 | 1.00 |
| drivable | 20 | 20 | 20 | 1.00 | 1.00 | 1.00 |
| lane | 40 | 40 | 40 | 1.00 | 1.00 | 1.00 |
| road_curb | 40 | 40 | 40 | 1.00 | 1.00 | 1.00 |
| stop_line | 20 | 20 | 20 | 1.00 | 1.00 | 1.00 |
| traffic_light | 80 | 80 | 80 | 1.00 | 1.00 | 1.00 |
| traffic_sign | 80 | 80 | 80 | 1.00 | 1.00 | 1.00 |

| Thuộc tính | Số cặp | Giống | Kappa |
|---|---|---|---|
| lane.color | 40 | 40 | 1.00 |
| lane.line_type | 40 | 40 | 1.00 |
| road_curb.curb_type | 40 | 40 | 1.00 |
| traffic_light.color | 80 | 80 | 1.00 |
| traffic_light.shape | 80 | 80 | 1.00 |
| traffic_sign.group | 80 | 80 | 1.00 |

Độ lệch vạch: 0.0 px trên 100 cặp · ID switch: 0

Flicker c03: ann1=0, ann2=0, ann3=0
F1 so với team-gold c03: ann1=1.00, ann2=1.00, ann3=1.00

### c08 · ann1-ann2

| Lớp | TP | Nhãn A | Nhãn B | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| drivable | 20 | 20 | 20 | 1.00 | 1.00 | 1.00 |
| road_curb | 20 | 20 | 20 | 1.00 | 1.00 | 1.00 |
| traffic_sign | 12 | 12 | 12 | 1.00 | 1.00 | 1.00 |

| Thuộc tính | Số cặp | Giống | Kappa |
|---|---|---|---|
| road_curb.curb_type | 20 | 20 | 1.00 |
| traffic_sign.group | 12 | 12 | 1.00 |

Độ lệch vạch: 0.0 px trên 20 cặp · ID switch: 0

### c08 · ann1-ann3

| Lớp | TP | Nhãn A | Nhãn B | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| drivable | 20 | 20 | 20 | 1.00 | 1.00 | 1.00 |
| road_curb | 20 | 20 | 20 | 1.00 | 1.00 | 1.00 |
| traffic_sign | 12 | 12 | 12 | 1.00 | 1.00 | 1.00 |

| Thuộc tính | Số cặp | Giống | Kappa |
|---|---|---|---|
| road_curb.curb_type | 20 | 20 | 1.00 |
| traffic_sign.group | 12 | 12 | 1.00 |

Độ lệch vạch: 0.0 px trên 20 cặp · ID switch: 0

### c08 · ann2-ann3

| Lớp | TP | Nhãn A | Nhãn B | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| drivable | 20 | 20 | 20 | 1.00 | 1.00 | 1.00 |
| road_curb | 20 | 20 | 20 | 1.00 | 1.00 | 1.00 |
| traffic_sign | 12 | 12 | 12 | 1.00 | 1.00 | 1.00 |

| Thuộc tính | Số cặp | Giống | Kappa |
|---|---|---|---|
| road_curb.curb_type | 20 | 20 | 1.00 |
| traffic_sign.group | 12 | 12 | 1.00 |

Độ lệch vạch: 0.0 px trên 20 cặp · ID switch: 0

Flicker c08: ann1=0, ann2=0, ann3=0
F1 so với team-gold c08: ann1=1.00, ann2=1.00, ann3=1.00

## 3 chỗ đồng thuận thấp nhất

Ở cả v0 và v1, mọi lớp và mọi thuộc tính đều có F1 = 1,00 và kappa = 1,00, nên không có chỗ đồng thuận thấp. Các form ở Task 5 vì vậy lấy từ edge-case log (EC01, EC04, EC10, EC11, EC12, EC13), không lấy từ bảng đồng thuận.

## Cách tính

- Ghép cặp tham lam theo IoU ≥ 0.5 trong từng frame, từng lớp. Polyline được vẽ thành dải 12 px để tính IoU.
- F1 tính gộp mọi frame; khi nhóm có 3 người gán thì lấy trung bình các cặp.
- Độ lệch vạch: trung bình khoảng cách đối xứng giữa hai polyline đã ghép, chỉ xét phần chồng nhau theo trục dọc.
- Kappa: Cohen's kappa trên các cặp đã ghép, tính riêng từng thuộc tính rồi lấy trung bình.
- ID switch: số lần một track của người này được ghép với track khác ID của người kia so với frame trước (đếm cả hai chiều).
- Flicker: số lần thuộc tính đổi rồi đổi lại trong ≤ 2 frame; nếu đã có team-gold thì đếm số lần đổi mà team-gold không đổi.
- Code: `code/iaa.py`, `code/metrics.py`; bài test tính tay ở `code/test_metrics.py`.
