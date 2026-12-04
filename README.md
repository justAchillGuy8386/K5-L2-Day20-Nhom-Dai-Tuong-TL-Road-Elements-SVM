# Lab Day 20 · Xưởng nhãn video Road/SVM · Nhóm Đại Tướng TL

AI20K K5 · L2 · Ngày 20. Nhóm thu thập 10 clip giao thông Việt Nam (10 × 20 frame = 200 frame), gán nhãn 9 lớp phần tử đường theo Road v2.0 trên CVAT, đo đồng thuận, sửa guideline và ra quyết định Release / Hold / Rework.

> **Repo này chỉ chứa code, guideline, báo cáo và file nhãn (XML).** Video, frame và contact sheet **không** đưa lên đây: lab yêu cầu dữ liệu chỉ lưu trong Drive của lớp (có biển số, mặt người; 8/10 video là YouTube giấy phép chuẩn, coach cho phép dùng trong lớp). Xem `.gitignore`.

## Dữ liệu

| Clip | Nguồn | Đoạn cắt (trong file raw) | Loại cảnh | Điều kiện | Overlap |
|---|---|---|---|---|---|
| c01 | YouTube CC BY · Vietnam Silent Routes | 00:00:08 | vạch mờ | ngày | |
| c02 | YouTube CC BY · Vietnam Silent Routes (cùng video với c01, coach xác nhận) | 00:00:02 | vạch mờ | ngày | |
| c03 | YouTube · Nam Sầu Riêng | 00:00:07 | giao lộ có đèn | ngày | ✅ |
| c04 | YouTube · DS NEVADA | 00:00:04 | giao lộ có đèn | ngày | |
| c05 | YouTube · NightDriverRelax | 00:00:04 | nhiều biển | đêm | |
| c06 | YouTube · Raw Hanoi Sounds | 00:00:03 | giao lộ có đèn | ngày | |
| c07 | YouTube · Daily Drive VN | 00:00:07 | vạch rõ | ngày | |
| c08 | YouTube · TRẠM TV | 00:00:07 | không vạch, xe máy che | ngày | ✅ |
| c09 | YouTube · Long Vietnam POV 4K | 00:00:04 | nhiều biển | chiều tối | |
| c10 | YouTube · TRẠM TV | 00:00:08 | vạch rõ | chiều tối | |

Chi tiết nguồn, giấy phép và ghi chú: [sources.csv](sources.csv).

## Cài đặt

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt      # Windows (Linux/macOS: .venv/bin/python)
```
Không cần cài ffmpeg riêng: script dùng `ffmpeg` trên PATH nếu có, nếu không thì dùng bản đóng gói của `imageio-ffmpeg`.
Tên nhóm trong tên file mặc định là `DaiTuongTL` (đổi bằng biến môi trường `TEAM`).

## Quy trình và lệnh

| Task | Việc | Lệnh |
|---|---|---|
| 0 | Cắt 20 frame mỗi clip + contact sheet | `python code/extract_frames.py` |
| 0, 6 | Kiểm dữ liệu (QCD-25, QCD-27, đủ loại cảnh) | `python code/check_data.py` |
| 1 | Guideline v0 + label CVAT | [guideline/guideline_v0.md](guideline/guideline_v0.md), [guideline/cvat_labels.json](guideline/cvat_labels.json) (dán vào CVAT → Project → Labels → Raw) |
| 2 | Pre-label YOLO → XML import vào CVAT | `python code/prelabel.py c06` → `cvat_export/prelabel/` |
| 0–2 | Tạo project + task trên CVAT, nạp frame và pre-label | `CVAT_USER=… CVAT_PASS=… python code/cvat_setup.py --annotators 3` |
| 3, 6 | Tải nhãn từ CVAT về `cvat_export/` (CVAT for video 1.1) | `CVAT_USER=… CVAT_PASS=… python code/cvat_pull.py` |
| 2 | Đếm giữ / sửa / xoá / bỏ sót | `python code/prelabel_eval.py <prelabel.xml> <đã_sửa.xml> --first 10` |
| 3 | Kiểm lỗi track (QCV-22/23/24) | `python code/track_qc.py cvat_export/*.xml` |
| 4 | Đồng thuận v0 | `python code/iaa.py --version v0` → `iaa_report.md` |
| 6 | Đồng thuận v1 + F1 so với team-gold | `python code/iaa.py --version v1` (cần file `_gold.xml`) |
| 6 | Lấy mẫu ≥ 60 nhãn cho Phiếu QC 2 | `python code/qc_sample.py --n 60` → `qc2_sheet.csv` |
| 6 | Áp quy tắc Release / Hold / Rework | `python code/decide.py` → `decision.md` |
| 5 | Ảnh bằng chứng cho form (đã làm mờ người, xe) | `python code/evidence.py` → `docs/img/` (chỉ để gửi form, không đưa lên GitHub) |
| 7 | Xuất `guideline_v0.pdf`, `guideline_v1.pdf` (kèm changelog) và `present.pdf` (5 slide từ `slides/present.html`) | `python code/export_pdf.py` (cần Chrome hoặc Edge) |
| — | Vẽ nhãn từ XML để xem | `python code/draw_xml.py <file.xml> <clip>` |
| — | Test tính tay các chỉ số | `python code/test_metrics.py` |

**Quy ước tên file export CVAT** (định dạng *CVAT for video 1.1*): `DaiTuongTL_<clip>_<người>.xml`, ví dụ `DaiTuongTL_c03_ann1.xml`, `DaiTuongTL_c03_ann2.xml`, `DaiTuongTL_c03_gold.xml`, đặt trong `cvat_export/`.

## Sản phẩm nộp

| Sản phẩm | File | Trạng thái |
|---|---|---|
| Nguồn dữ liệu | [sources.csv](sources.csv) | ✅ |
| 200 frame + contact sheet | `frames/`, `contact_sheet.jpg` (Drive lớp) | ✅ trên máy / Drive |
| Guideline v0 / v1 + nhật ký | [guideline/](guideline/), [changelog.md](changelog.md), [guideline_v0.pdf](guideline_v0.pdf), [guideline_v1.pdf](guideline_v1.pdf) | v0 ✅ · v1 ✅ (4/4 form Approve) |
| Export CVAT | [cvat_export/](cvat_export/) | pre-label 10/10 clip ✅ · project CVAT `Day20-DaiTuongTL-Road` (16 task) ✅ · nhãn Round 1 ✅ |
| Báo cáo pre-label | [prelabel_report.md](prelabel_report.md) | ✅ |
| Báo cáo đồng thuận | [iaa_report.md](iaa_report.md) | v0 ✅ · v1 ✅ |
| Edge case + form | [edge_cases.csv](edge_cases.csv), [guideline/forms_task5.md](guideline/forms_task5.md) | 13 ca · 4 form CR-DaiTuongTL-01…04 |
| Phiếu QC 2 + memo | [qc2_sheet.csv](qc2_sheet.csv), [decision.md](decision.md) | ✅ 64 nhãn · Rework → sửa 4 track → **Release** |
| Slide | `present.pdf` (Drive lớp, không đưa lên repo vì có ảnh cắt từ video), nguồn [slides/present.html](slides/present.html) | ✅ |
| Code | [code/](code/) | ✅ |
