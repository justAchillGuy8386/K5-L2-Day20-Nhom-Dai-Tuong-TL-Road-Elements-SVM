# Guideline v0 · Nhóm Đại Tướng TL · Road elements (Road v2.0)

Dữ liệu: 10 clip × 20 frame (5 fps, 1280 px) · Overlap: **c03** (giao lộ có đèn) và **c08** (dưới cầu cạn, không vạch, xe máy che) · Ngày 2026-12-04 · Người giữ: Guideline owner

## 1. Lớp gán và lý do

Nhóm gán **đủ 9 lớp** của Road v2.0, không chỉ 4–5 lớp. Lý do: 10 clip có đủ loại phần tử; muốn biết model pre-label bỏ sót gì trên cảnh Việt Nam thì phải gán cả các lớp nhỏ. Thứ tự ưu tiên khi thiếu thời gian: 5 lớp **chính** trước, 4 lớp **phụ** sau.

| Lớp | Hình | Thuộc tính bắt buộc | Có trong | Mức |
|---|---|---|---|---|
| `lane` | polyline | `line_type`: solid / dashed / double_solid / solid_dashed / unknown · `color`: white / yellow | 8/10 | chính |
| `drivable` | polygon | (chỉ cờ occluded) | 10/10 | chính |
| `traffic_light` | box | `color`: red / yellow / green / off / unknown · `shape`: circle / arrow | 5/10 (c03, c04, c06, c07, c09) | chính |
| `traffic_sign` | box | `group` (QCVN 41): cam / nguy_hiem / hieu_lenh / chi_dan / phu / unknown | 7/10 | chính |
| `crosswalk` | polygon | (chỉ cờ occluded) | 4/10 (c02, c03, c04, c07) | chính |
| `road_curb` | polyline | `curb_type`: kerb / painted_kerb / median_barrier / unknown | 7/10 (c01, c02, c03, c06, c08…) | phụ |
| `stop_line` | polyline | (chỉ cờ occluded) | c03, c09 | phụ |
| `road_arrow` | polygon | `direction`: straight / left / right / straight_left / straight_right / u_turn / unknown | c05, c07 | phụ |
| `road_text` | box | `content`: chữ hoặc số đọc được, không đọc được ghi `?` | chưa thấy rõ; gán nếu có | phụ |

Không gán xe, người. Nếu xe hoặc người che phần tử đường thì bật cờ `occluded` của phần tử đó.

## 2. Năm quy tắc cho video

1. **Một vật = một ID suốt clip.** Mỗi vạch sơn hoặc mép đường là 1 track. Vạch đứt (dashed) vẫn là 1 track, không tách theo từng đoạn sơn. Không dùng lại ID đã kết thúc.
2. **Bị che.** Nếu ≥ 1/3 vật bị che thì bật `occluded`. `lane`, `road_curb`, `stop_line`, `drivable`, `crosswalk` vẽ xuyên qua chỗ bị che theo vị trí suy ra được; box và mũi tên chỉ vẽ phần nhìn thấy. Nếu bị che hoàn toàn **≤ 5 frame (1 s)** và hiện lại đúng chỗ thì giữ ID cũ, đặt `outside` ở các frame bị che. Nếu bị che > 5 frame hoặc không chắc là cùng vật thì mở track mới và ghi edge-case log.
3. **Kết thúc track** tại frame đầu tiên vật ra khỏi hình hoặc nhỏ hơn ngưỡng: box cao < 10 px; đoạn vạch hoặc mép đường nhìn thấy dài < 40 px; mũi tên dài < 20 px. Từ frame đó trở đi đặt `outside`.
4. **Mở track mới** tại frame đầu tiên vật đạt ngưỡng ở quy tắc 3. Không mở track cho vật nằm trong vùng không gán.
5. **Thuộc tính theo thời gian.** Chỉ đổi thuộc tính tại frame đầu tiên thấy rõ thay đổi thật (ví dụ đèn đổi màu). Frame nhoè hoặc chói thì giữ giá trị của frame trước. Keyframe ở f01, f06, f11, f16, f20 và tại frame có thay đổi; các frame còn lại để CVAT nội suy.

## 3. Cách vẽ từng lớp

- `lane`: vẽ theo tâm vạch, từ điểm gần camera nhất đến điểm xa nhất còn nhìn thấy, ≥ 3 điểm. Chỉ gán vạch chia làn hoặc vạch mép; không gán sọc vạch qua đường, vạch dừng, mũi tên.
- `road_curb`: polyline theo chân mép đường (chỗ mặt đường gặp bó vỉa hoặc dải phân cách). `painted_kerb` là bó vỉa sơn đỏ-trắng (c08), `median_barrier` là dải phân cách bê tông (c03).
- `drivable`: 1 polygon cho mặt đường cùng chiều xe đang chạy. Bỏ dải phân cách, vỉa hè, chân trụ cầu. Không cắt polygon quanh xe máy.
- `crosswalk`: polygon ôm toàn bộ dải sọc kẻ. `stop_line`: polyline 2 điểm theo tâm vạch dừng, chỉ phần nằm trong chiều xe đang chạy.
- `road_arrow`: polygon ôm sát hình mũi tên, mỗi mũi tên 1 track. `road_text`: mỗi cụm chữ hoặc số trên mặt đường là 1 box.
- `traffic_light`: box ôm cả cụm đèn **quay về phía camera**. Không gán đèn của hướng khác (chỉ thấy cạnh hoặc mặt sau).
- `traffic_sign`: mỗi tấm biển 1 box, kể cả các tấm trên giá long môn. Biển phụ là box riêng với `group=phu`. Không gán biển quảng cáo hay biển tên cửa hàng.

## 4. Vùng không gán

- Chữ và logo in trên hình: c04 (dòng "HANOI, VIETNAM" góc dưới trái, logo "DS NEVADA" góc trên phải), c05 (watermark mờ giữa hình).
- Nắp capo hoặc táp-lô ở mép dưới: c09, c10. Phản chiếu và vết bẩn trên kính chắn gió.
- Vật không phải phần tử đường: cổng vòm (c02), biển quảng cáo, trụ cầu cạn (c08).

## 5. Ca còn chưa rõ (đưa vào edge-case log)

1. Bảng đếm ngược bên cạnh đèn (c03): ở v0 **không gán**, cũng không tính vào box đèn.
2. Giá long môn nhiều tấm biển dính nhau (c05, c09): một box hay nhiều box?
3. c08 dưới cầu cạn: mép `drivable` và `road_curb` khi bóng tối và xe máy che kín.
4. Vạch mờ (c01, c02): còn nhìn thấy bao nhiêu thì vẫn gán `lane`?
5. Vạch dừng (`stop_line`) dính liền với vạch qua đường (c03): tách thành 2 track hay chỉ gán `crosswalk`?
