# Guideline v1 · Nhóm Đại Tướng TL · Road elements (Road v2.0)

> v1 = v0 cộng 4 thay đổi, mỗi thay đổi ghi mã form ở dạng **[CR-xx]**. Nhật ký: [../changelog.md](../changelog.md). Trạng thái từng form xem cột `status` trong changelog; form nào bị coach Reject thì giữ quy tắc v0 ở chỗ đó.

Dữ liệu: 10 clip × 20 frame (5 fps, 1280 px) · Overlap: **c03** (giao lộ có đèn) và **c08** (dưới cầu cạn, không vạch, xe máy che) · Ngày 2026-12-04 (v1) · Người giữ: Guideline owner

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
| `stop_line` | polyline | (chỉ cờ occluded) | c03 | phụ |
| `road_arrow` | polygon | `direction`: straight / left / right / straight_left / straight_right / u_turn / unknown | c07 | phụ |
| `road_text` | box | `content`: chữ hoặc số đọc được (bỏ giá trị `?`, xem quy tắc 6) **[CR-03]** | 0/10: chữ ở c02 f20 đã mờ, không đạt quy tắc 6 | phụ |

Không gán xe, người. Nếu xe hoặc người che phần tử đường thì bật cờ `occluded` của phần tử đó.
Cột "Có trong" được cập nhật theo nhãn Round 1 (chỉ là số liệu, không đổi quy tắc).

## 2. Quy tắc cho video

1. **Một vật = một ID suốt clip.** Mỗi vạch sơn hoặc mép đường là 1 track. Vạch đứt (dashed) vẫn là 1 track, không tách theo từng đoạn sơn. Không dùng lại ID đã kết thúc.
2. **Bị che.** Nếu ≥ 1/3 vật bị che thì bật `occluded`. `lane`, `road_curb`, `stop_line`, `drivable`, `crosswalk` vẽ xuyên qua chỗ bị che theo vị trí suy ra được; box và mũi tên chỉ vẽ phần nhìn thấy. Nếu bị che hoàn toàn **≤ 5 frame (1 s)** và hiện lại đúng chỗ thì giữ ID cũ, đặt `outside` ở các frame bị che. Nếu bị che > 5 frame hoặc không chắc là cùng vật thì mở track mới và ghi edge-case log.
3. **Kết thúc track** tại frame đầu tiên vật ra khỏi hình hoặc nhỏ hơn ngưỡng: box cao < 10 px; đoạn vạch hoặc mép đường nhìn thấy dài < 40 px; mũi tên dài < 20 px. Từ frame đó trở đi đặt `outside`.
4. **Mở track mới** tại frame đầu tiên vật đạt ngưỡng ở quy tắc 3. Không mở track cho vật nằm trong vùng không gán.
5. **Thuộc tính theo thời gian.** Chỉ đổi thuộc tính tại frame đầu tiên thấy rõ thay đổi thật (ví dụ đèn đổi màu). Frame nhoè hoặc chói thì giữ giá trị của frame trước. Keyframe ở f01, f06, f11, f16, f20 và tại frame có thay đổi; các frame còn lại để CVAT nội suy.
   - **Đèn tối ngắn [CR-01]:** `traffic_light` tối liên tiếp ≤ 3 frame (≤ 0,6 s), còn frame sáng ngay trước và ngay sau cùng một màu → gán màu đó cho các frame tối (camera bắt nhịp nhấp nháy của đèn LED). Tối ≤ 3 frame ở đầu hoặc cuối clip → lấy màu của frame sáng gần nhất. Chỉ gán `off` khi tối > 3 frame liên tiếp hoặc khi màu trước và sau khác nhau. Ví dụ: c06 f10–f12.
   - **Mép đường đổi loại [CR-04]:** giữ 1 track cho cả mép đường, không tách. `curb_type` lấy theo đoạn mép đường nằm ở nửa dưới ảnh (gần camera); đổi giá trị tại frame đầu tiên đoạn có loại mới chiếm hơn một nửa phần polyline ở nửa dưới ảnh. Ví dụ: c08, `kerb` ở đầu clip → `painted_kerb` ở cuối clip.
6. **Sơn mờ [CR-03].** Vạch sơn, mũi tên và chữ trên mặt đường chỉ gán khi, trong ít nhất 2 frame liên tiếp, đạt cả hai điều kiện: (a) đạt ngưỡng kích thước ở quy tắc 3; (b) xác định được thuộc tính bắt buộc (`lane`: `line_type` khác `unknown`; `road_arrow`: `direction`; `road_text`: đọc được ít nhất 1 ký tự). Không đạt (b) thì không gán, ghi clip + frame vào cột `note` của `sources.csv`. Ví dụ: c02 f18 (vạch ngang mờ), c02 f20 (chữ mờ): không gán.

## 3. Cách vẽ từng lớp

- `lane`: vẽ theo tâm vạch, từ điểm gần camera nhất đến điểm xa nhất còn nhìn thấy, ≥ 3 điểm. Chỉ gán vạch chia làn hoặc vạch mép; không gán sọc vạch qua đường, vạch dừng, mũi tên.
- `road_curb`: polyline theo chân mép đường (chỗ mặt đường gặp bó vỉa hoặc dải phân cách). `painted_kerb` là bó vỉa sơn đỏ-trắng (c08), `median_barrier` là dải phân cách bê tông (c03).
- `drivable`: 1 polygon cho mặt đường cùng chiều xe đang chạy. Bỏ dải phân cách, vỉa hè, chân trụ cầu. Không cắt polygon quanh xe máy.
- `crosswalk`: polygon ôm toàn bộ dải sọc kẻ. `stop_line`: polyline 2 điểm theo tâm vạch dừng, chỉ phần nằm trong chiều xe đang chạy.
- `road_arrow`: polygon ôm sát hình mũi tên, mỗi mũi tên 1 track. `road_text`: mỗi cụm chữ hoặc số trên mặt đường là 1 box.
- `traffic_light`: box ôm phần vỏ chứa các bóng đèn của cụm đèn **quay về phía camera**. Không gán đèn của hướng khác (chỉ thấy cạnh hoặc mặt sau). **Bảng đếm ngược** (bảng số LED cạnh đèn) không gán và không tính vào box đèn; nếu bảng dính liền vỏ đèn thì cạnh box dừng ở chỗ tiếp giáp **[CR-02]**. Ví dụ: c03 f01 (bảng "27" giữa đèn thứ 2 và đèn thứ 3).
- `traffic_sign`: mỗi tấm biển 1 box, kể cả các tấm trên giá long môn. Biển phụ là box riêng với `group=phu`. Không gán biển quảng cáo hay biển tên cửa hàng.

## 4. Vùng không gán

- Chữ và logo in trên hình: c04 (dòng "HANOI, VIETNAM" góc dưới trái, logo "DS NEVADA" góc trên phải), c05 (watermark mờ giữa hình).
- Nắp capo hoặc táp-lô ở mép dưới: c09, c10. Phản chiếu và vết bẩn trên kính chắn gió.
- Vật không phải phần tử đường: cổng vòm (c02), biển quảng cáo, trụ cầu cạn (c08).
- Bảng đếm ngược cạnh đèn giao thông (c03, c06) **[CR-02]**.
- Lỗi dữ liệu loại D: c06 f10–f12 đèn LED tối do camera (không bỏ frame, xử lý màu theo quy tắc 5 **[CR-01]**).

## 5. Ca còn chưa rõ (edge-case log)

| Ca v0 | Kết quả ở v1 |
|---|---|
| Bảng đếm ngược (c03) | Thành quy tắc ở mục 3 và mục 4 **[CR-02]** |
| Giá long môn nhiều tấm biển (c05, c09) | Giữ quy tắc v0 "mỗi tấm 1 box"; Round 1 gán nhất quán ở c05, c07, c09 nên không gửi form |
| c08 dưới cầu cạn, bóng tối và xe máy che | Giữ quy tắc 2 (vẽ xuyên chỗ bị che, bật `occluded`); thêm quy tắc `curb_type` **[CR-04]** |
| Vạch mờ (c01, c02) | Thành quy tắc 6 **[CR-03]** |
| `stop_line` dính liền vạch qua đường (c03) | Giữ v0: `stop_line` là track riêng, `crosswalk` là polygon riêng; Round 1 gán nhất quán |
