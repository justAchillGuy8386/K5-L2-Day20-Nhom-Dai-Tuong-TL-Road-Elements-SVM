# Nhật ký thay đổi guideline

Mỗi thay đổi phải có mã form đã được coach duyệt (CR-DaiTuongTL-xx). Không sửa guideline bằng lời nói.

| Phiên bản | Ngày | Mục | Thay đổi | Mã form | Trạng thái form | Ảnh hưởng nhãn đã gán |
|---|---|---|---|---|---|---|
| v0 | 2026-12-04 | toàn bộ | Bản đầu: đủ 9 lớp Road v2.0 (5 chính + 4 phụ), 5 quy tắc video, vùng không gán | — | — | — |
| v1 | 2026-12-04 | Quy tắc 5 (thuộc tính theo thời gian) | Thêm: đèn tối ≤ 3 frame giữa hai frame cùng màu thì giữ màu đó; chỉ gán `off` khi tối > 3 frame | CR-DaiTuongTL-01 | Approve (2026-12-04) | c06: 2 track `traffic_light`, 7 frame đổi `off` → màu; c03, c08: 0 |
| v1 | 2026-12-04 | Mục 3 `traffic_light`, mục 4 vùng không gán | Bảng đếm ngược không gán, không tính vào box đèn (chuyển từ "ca chưa rõ" thành quy tắc) | CR-DaiTuongTL-02 | Approve (2026-12-04) | c03 team-gold: xoá 1 track (20 box); c03 ann1–3, c06: 0 |
| v1 | 2026-12-04 | Quy tắc 6 mới, lớp `road_text` | Sơn mờ: chỉ gán khi xác định được thuộc tính bắt buộc trong ≥ 2 frame liên tiếp; bỏ `content="?"` | CR-DaiTuongTL-03 | Approve (2026-12-04) | 0 track phải sửa; c02 f18, f20 xác nhận không gán |
| v1 | 2026-12-04 | Quy tắc 5, lớp `road_curb` | Mép đường đổi loại: giữ 1 track, `curb_type` theo đoạn ở nửa dưới ảnh | CR-DaiTuongTL-04 | Approve (2026-12-04) | c08: 1 track mỗi bản (ann1–3, gold), ước lượng f01–f15 `painted_kerb` → `kerb` |
| v1 | 2026-12-04 | Mục 1, cột "Có trong" | Cập nhật số liệu theo nhãn Round 1 (`stop_line` chỉ c03, `road_arrow` chỉ c07, `road_text` 0/10); không đổi quy tắc | — | — | không |
