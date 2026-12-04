# Form đề xuất sửa guideline · Nhóm Đại Tướng TL (Task 5)

Nội dung để dán vào Google Form của lớp, mỗi mục một form. Ảnh bằng chứng nằm trong `docs/img/`. Ảnh đã được làm mờ toàn bộ người và xe (YOLO11n tìm vùng người và xe, sau đó làm mờ Gaussian) để che biển số và mặt người. Code tạo ảnh: `code/evidence.py`.
Trường `proposer` để trống cho người gửi tự điền. `status` và `coach_note` do coach điền; sau khi có kết quả thì chép lại vào cột `status` của `edge_cases.csv` và của `changelog.md`.

---

## CR-DaiTuongTL-01 · Đèn tối 2–3 frame do camera chụp đèn LED (EC10)

| Cột | Nội dung |
|---|---|
| team | Đại Tướng TL |
| proposer | |
| evidence | **c06 f10–f12**, ảnh `docs/img/CR01_c06_blurred.jpg`. Ở f09, đèn đỏ và mũi tên xanh cùng sáng. Ở f10–f11, cả hai đèn tối. Ở f12, đèn đỏ sáng lại nhưng mũi tên vẫn tối. Đến f13, cả hai cùng sáng, màu giống f09. |
| current_rule | Quy tắc 5: "Chỉ đổi thuộc tính tại frame đầu tiên thấy rõ thay đổi thật. Frame nhoè hoặc chói thì giữ giá trị của frame trước." `traffic_light.color` có giá trị `off`. |
| problem | Quy tắc chỉ nói đến frame nhoè hoặc chói, không nói đến frame đèn tối, nên có hai cách đọc. **Cách 1:** gán đúng cái thấy trên hình là `color=off`. Người gán c06 đã làm như vậy, và `track_qc` báo QCV-22 (flicker) ở chuỗi màu `…RRRROORRRR…` của track đèn đỏ. **Cách 2:** coi đây là lỗi ghi hình, vì camera chụp trúng nhịp nhấp nháy của đèn LED, còn ngoài đời đèn không tắt 0,4 s rồi sáng lại đúng màu cũ; khi đó giữ màu trước. Theo v0, cả hai cách đều không sai. |
| proposed_rule | `traffic_light.color`: nếu đèn tối **liên tiếp ≤ 3 frame (≤ 0,6 s)** và frame sáng ngay trước và ngay sau có **cùng một màu**, thì gán màu đó cho các frame tối. Nếu đèn tối ≤ 3 frame ở đầu hoặc cuối clip, lấy màu của frame sáng gần nhất. Chỉ gán `off` khi đèn tối > 3 frame liên tiếp, hoặc khi màu trước và sau khác nhau. Kiểm được bằng script: đếm các chuỗi `off` dài ≤ 3 nằm giữa hai màu giống nhau. |
| impact | Lớp `traffic_light`, thuộc tính `color`. **c06: 2 track.** Track đèn đỏ có `off` ở f01, f10, f11 → `red` (3 frame). Track mũi tên có `off` ở f10–f12, f20 → `green` (4 frame). QCV-22 của c06 giảm từ 1 xuống 0. **Overlap c03, c08: 0 track** (các đèn c03 sáng đủ 20 frame, c08 không có đèn). c04, c07, c09: 0 track, vì không có frame nào gán `off`. |
| status / coach_note | **Approve** (2026-12-04) |

---

## CR-DaiTuongTL-02 · Bảng đếm ngược cạnh đèn (EC01, EC11)

| Cột | Nội dung |
|---|---|
| team | Đại Tướng TL |
| proposer | |
| evidence | **c03 f01–f09**, ảnh `docs/img/CR02_c03_blurred.jpg`. Trên giá ngang, giữa đèn thứ 2 và đèn thứ 3 có bảng số LED đỏ, hiện "27" ở f01 và "26" ở f05. **c06**: ca EC11. |
| current_rule | Mục 3: `traffic_light` là "box ôm cả **cụm đèn** quay về phía camera". Riêng bảng đếm ngược chỉ được nhắc ở mục 5 ("Ca còn chưa rõ"), với ghi chú "ở v0 không gán". |
| problem | Bảng đếm ngược gắn sát vỏ đèn và sáng cùng màu đỏ, nên có hai cách đọc. **Cách 1:** bảng là một phần của "cụm đèn", nên nới box đèn ra để bao luôn bảng, hoặc gán bảng thành một `traffic_light` riêng. Pre-label YOLO làm như vậy: trong team-gold c03 có một track 20 frame nằm đúng vị trí bảng số. Một người gán c06 cũng làm như vậy (EC11). **Cách 2:** bảng số không phải đèn, nên không gán. Vì quy tắc "không gán" đang nằm ở mục "ca chưa rõ", người gán không chắc đó là quy tắc chính thức. |
| proposed_rule | Bảng đếm ngược, tức bảng số LED đặt cạnh đèn, **không gán lớp nào và không tính vào box `traffic_light`**. Box `traffic_light` chỉ ôm phần vỏ chứa các bóng đèn. Nếu bảng số dính liền vỏ đèn thì cạnh box dừng ở chỗ hai phần tiếp giáp. Bảng đếm ngược được chuyển từ mục 5 sang mục 4 (Vùng không gán). Kiểm được: không box `traffic_light` nào chứa chữ số LED. |
| impact | Lớp `traffic_light`. **c03 ann1–ann3: 0 track** phải sửa (bảng số chưa được gán, box đèn giữa không ôm bảng). **c03 team-gold (task #62, hiện là pre-label): xoá 1 track** (20 box ở vị trí bảng đếm ngược). **c06 bản chốt: 0 track** (track bảng đếm ngược đã xoá khi sửa pre-label, xem EC11). c04, c07, c09: reviewer kiểm lại ở Round 2, ước lượng 0 track. |
| status / coach_note | **Approve** (2026-12-04) |

---

## CR-DaiTuongTL-03 · Vạch và chữ trên mặt đường đã mờ (EC04, EC13)

| Cột | Nội dung |
|---|---|
| team | Đại Tướng TL |
| proposer | |
| evidence | **c02 f16–f20**, ảnh `docs/img/CR03_c02_blurred.jpg`. Sau vạch qua đường có một vạch ngang đã mờ (f18) và cụm chữ trên mặt đường đã mờ ở góc dưới bên phải (f20). Cả hai đều không được gán. Thêm **c01 f01–f20**: mặt đường gần như không còn vạch chia làn (EC04). |
| current_rule | Quy tắc 3 chỉ có ngưỡng **kích thước**: box ≥ 10 px, vạch ≥ 40 px, mũi tên ≥ 20 px. Với `road_text`, guideline ghi: "không đọc được ghi `?`". Guideline không có ngưỡng nào về **độ rõ**. |
| problem | Xét theo kích thước, vạch ngang ở f18 dài hơn 40 px và cụm chữ ở f20 cao hơn 10 px, nên phải gán (riêng chữ thì gán `content="?"`). Xét theo mắt, sơn đã mờ gần hết, nên không gán. Nhóm đang không gán nhưng guideline không ghi lý do, nên người khác có thể gán. Đây cũng là lý do lớp `road_text` có 0 track trên cả 10 clip. |
| proposed_rule | Vạch sơn, mũi tên và chữ trên mặt đường chỉ được gán khi đạt cả hai điều kiện, trong **ít nhất 2 frame liên tiếp**: (a) đạt ngưỡng kích thước ở quy tắc 3; (b) **xác định được thuộc tính bắt buộc**. Cụ thể: `lane` phải xác định được `line_type` khác `unknown`; `road_arrow` phải xác định được `direction`; `road_text` phải đọc được ít nhất 1 ký tự. Nếu không đạt (b) thì không gán, và ghi clip + frame vào cột `note` của `sources.csv`. Bỏ giá trị `content="?"` của `road_text`. |
| impact | Các lớp `lane`, `road_arrow`, `road_text`. **c02: 0 track phải sửa.** Hai vật mờ ở f18 và f20 được xác nhận là không gán. **c01, c03, c08: 0 track.** Hiện không có track `lane` nào có `line_type=unknown` và không có `road_text` nào, nên quy tắc mới không làm mất nhãn đã gán. Lợi ích: lý do `road_text` bằng 0 có thể kiểm tra được. |
| status / coach_note | **Approve** (2026-12-04) |

---

## CR-DaiTuongTL-04 · Mép đường đổi loại dọc theo clip (EC12)

| Cột | Nội dung |
|---|---|
| team | Đại Tướng TL |
| proposer | |
| evidence | **c08 f01, f10, f18**, ảnh `docs/img/CR04_c08_blurred.jpg`. Đây là cùng một mép đường bên trái, dưới cầu cạn. Ở f01, đoạn gần camera là bó vỉa bê tông không sơn, đoạn sơn đỏ-trắng chỉ thấy ở xa. Ở f18, đoạn gần camera đã là bó vỉa sơn đỏ-trắng. Người gán để `curb_type=painted_kerb` cho cả 20 frame. |
| current_rule | Quy tắc 1: mỗi mép đường là 1 track. Quy tắc 5: chỉ đổi thuộc tính khi có thay đổi thật. Mục 3: "`painted_kerb` là bó vỉa sơn đỏ-trắng (c08)". |
| problem | Loại bó vỉa thay đổi dọc theo chiều dài mép đường, nên có ba cách đọc. **Cách 1:** dùng một giá trị cho cả track, theo đoạn nổi bật nhất (người gán c08 đã làm như vậy). **Cách 2:** tách thành 2 track tại chỗ đổi loại. **Cách 3:** giữ 1 track nhưng đổi `curb_type` theo frame. Ba cách cho số track và kappa `curb_type` khác nhau. |
| proposed_rule | Giữ **1 track** cho cả mép đường (quy tắc 1), không tách track. `curb_type` lấy theo **đoạn mép đường nằm ở nửa dưới ảnh**, tức đoạn gần camera. Đổi giá trị tại frame đầu tiên mà đoạn có loại mới chiếm hơn một nửa phần polyline nằm ở nửa dưới ảnh. Kiểm được bằng cách xem ảnh tại frame đổi giá trị. |
| impact | Lớp `road_curb`, thuộc tính `curb_type`. **c08: 1 track** trong mỗi bản (ann1–ann3 và team-gold). Các frame đầu đổi từ `painted_kerb` sang `kerb`, ước lượng f01–f15; reviewer chốt frame đổi ở Round 2. **c03: 2 track** cần kiểm lại (`median_barrier`, `kerb`), ước lượng 0 đổi. Các clip riêng còn 8 track `road_curb`, chưa thấy đổi loại; reviewer kiểm lại khi làm Phiếu QC 2. |
| status / coach_note | **Approve** (2026-12-04) |
