# Báo cáo pre-label · Nhóm Đại Tướng TL

## Model đã dùng

| Lớp | Model | Cách dùng |
|---|---|---|
| `traffic_light` | YOLO11n (Ultralytics, học trên COCO lớp 9 "traffic light"), conf ≥ 0,25, chạy CPU | Box từ model; `color` đoán bằng màu điểm ảnh sáng trong box (đỏ / vàng / xanh / unknown); nối track giữa các frame bằng IoU ≥ 0,15, nếu IoU thấp thì theo khoảng cách tâm ≤ 1,5 × chiều cao box, cho phép mất tối đa 2 frame |
| `traffic_sign` | YOLO11n, COCO lớp 11 "stop sign" | Chỉ nhận biển STOP → `group=cam` |
| `lane`, `road_curb`, `drivable`, `crosswalk`, `stop_line`, `road_arrow`, `road_text` | không có | Vẽ tay: keyframe ở f01, f06, f11, f16, f20 rồi để CVAT nội suy |

Code: `code/prelabel.py` (chạy model, xuất CVAT for video 1.1), `code/prelabel_eval.py` (đếm giữ / sửa / xoá / bỏ sót), `code/draw_xml.py` (vẽ để xem).

## Kết quả thô (trước khi người sửa)

| Clip | Loại cảnh | Track | Box | Frame có phát hiện | Track 1 frame | Màu đèn đoán được |
|---|---|---|---|---|---|---|
| c03 (overlap) | giao lộ có đèn | 18 | 83 | 20/20 | 8 | red 71 · unknown 12 |
| c04 | giao lộ có đèn | 7 | 34 | 17/20 | 3 | green 25 · unknown 9 |
| **c06 (clip thử)** | giao lộ có đèn | 7 | 22 | 15/20 | 5 | red 6 · green 4 · unknown 12 |
| c07 | vạch rõ | 4 | 4 | 1/20 | 4 | unknown 4 |
| c09 | nhiều biển, chiều tối | 10 | 21 | 13/20 | 3 | red 8 · green 3 · yellow 2 · unknown 8 |

Model **không trả về biển báo nào** trên cả 10 clip: biển Việt Nam không có biển STOP kiểu COCO.

## Đánh giá trên c06 (sau khi người sửa trong CVAT)

Lệnh: `python code/prelabel_eval.py cvat_export/prelabel/DaiTuongTL_c06_prelabel.xml cvat_export/DaiTuongTL_c06_ann.xml --first 10` (c06 chỉ có 7 track pre-label nên xét cả 7).

| Giữ | Sửa | Xoá | Bỏ sót (người vẽ thêm) | ID switch trước khi sửa |
|---|---|---|---|---|
| 1/7 (14%) | 4/7 (57%) | 2/7 (29%) | 3 track: 2 `traffic_sign`, 1 `drivable` | 1 |

| Track pre-label | Kết quả | Chi tiết |
|---|---|---|
| 0 (đèn chính, 15 frame) | sửa | nối thành track 20 frame (f01–f20), sửa box, sửa màu: 10 frame `unknown` → `red` |
| 1 (f06, 1 frame) | xoá | box thừa |
| 2 (f12, 1 frame) | sửa | gộp vào track bảng đếm ngược (track 4 bản sửa) |
| 3 (f13, 1 frame) | giữ | box ở mép phải; cần kiểm lại (QCV-24: track chỉ 1 frame) |
| 4, 5 (f15, f18–f19) | sửa | 2 mảnh của **cùng đèn mũi tên xanh** → gộp 1 track f01–f20, `shape=arrow` → đây là 1 ID switch của model |
| 6 (f19, 1 frame) | xoá | box thừa |

Nhận xét: model chỉ bắt được khoảng 1/2 số frame của cùng một đèn nên **vỡ track**, phần lớn công sửa là nối track và điền màu. Tỉ lệ sửa 57% cho thấy người gán đã xem từng track, không giữ nguyên pre-label.

## 3 chỗ model bỏ sót / sai trên cảnh Việt Nam (đã đưa vào edge-case log)

1. **c06, f01–f02:** biển hiệu lệnh xanh (cấm rẽ trái / chỉ hướng) và các biển chỉ dẫn xanh **không được phát hiện**, vì COCO chỉ có biển STOP. Toàn bộ `traffic_sign` phải vẽ tay.
2. **c03, f01–f20:** **bảng đếm ngược** màu đỏ giữa các đèn bị nhận thành `traffic_light` (cùng ca EC01). Ở f17 có một box sai ôm lấy biển tròn bên trái.
3. **c06, f01–f20:** đèn đỏ chỉ phát hiện được ở khoảng 1/2 số frame; đèn mũi tên xanh bên dưới chỉ bắt được ở f18–f19. 12/22 box có màu `unknown` vì video đã chỉnh màu đậm. Track bị vỡ: 5/7 track chỉ dài 1 frame → nhiều ID switch.

## Quyết định cho Round 1

Dùng pre-label YOLO cho `traffic_light` (sửa màu và nối track bằng tay); xoá box của bảng đếm ngược; mọi lớp còn lại vẽ tay.
Lý do: model chỉ có ích cho đèn (bắt được đèn ở 15–20/20 frame trên c03, c06), còn biển báo và phần tử mặt đường thì model không có lớp tương ứng.
