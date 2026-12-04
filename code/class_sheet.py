"""Tạo bảng tổng hợp kiểu "Sheet lớp" cho nhóm: bang_lop_DaiTuongTL.xlsx

Tab:
  Bảng đồng thuận     mỗi nhóm một dòng (v0 -> v1, F1 so với team-gold, điểm)
  Form đề xuất        các cột của Google Form lớp (cr_id … coach_note), lấy từ guideline/forms_task5.md
  Edge Case Registry  ca được coach duyệt (mã ca, mã form, mô tả, quyết định, ví dụ, loại cảnh, người duyệt, ngày)
  Phiếu QC 2          tổng số lỗi theo vòng và quyết định Release / Hold / Rework (công thức)

Số liệu lấy từ reports/iaa_v0.json, reports/iaa_v1.json, qc2_sheet.csv, edge_cases.csv.
Tên người đề xuất lấy từ slides/team.json (không đưa lên git); file xlsx cũng không đưa lên git.
Chạy:  python code/class_sheet.py   (cần openpyxl)
"""
import csv
import json
import re
from pathlib import Path

from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "bang_lop_DaiTuongTL.xlsx"
TEAM_NAME = "Đại Tướng TL"
DATE = "2026-12-04"

FONT = "Arial"
HEAD_FILL = PatternFill("solid", fgColor="12355B")
INPUT_FILL = PatternFill("solid", fgColor="FFF3B0")
NOTE_FILL = PatternFill("solid", fgColor="EEF2F6")
THIN = Side(style="thin", color="C9D3DE")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
BLUE = "0000FF"   # số nhập tay
BLACK = "000000"  # công thức


def style_header(ws, row, ncol):
    for c in range(1, ncol + 1):
        cell = ws.cell(row=row, column=c)
        cell.font = Font(name=FONT, bold=True, color="FFFFFF", size=10)
        cell.fill = HEAD_FILL
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        cell.border = BORDER
    ws.row_dimensions[row].height = 32


def put(ws, row, col, value, color=BLACK, fmt=None, bold=False, fill=None, wrap=True):
    cell = ws.cell(row=row, column=col, value=value)
    cell.font = Font(name=FONT, size=10, color=color, bold=bold)
    cell.alignment = Alignment(wrap_text=wrap, vertical="top")
    cell.border = BORDER
    if fmt:
        cell.number_format = fmt
    if fill:
        cell.fill = fill
    return cell


def legend(ws, row, lines):
    for i, text in enumerate(lines):
        c = ws.cell(row=row + i, column=1, value=text)
        c.font = Font(name=FONT, size=9, italic=True, color="5D6B7A")


def summary(version):
    """Số tổng giống iaa_report.md (dùng lại iaa.summary)."""
    from iaa import summary as iaa_summary
    r = iaa_summary(json.loads((ROOT / "reports" / f"iaa_{version}.json").read_text(encoding="utf-8")))
    rnd = lambda x, d=2: None if x is None else round(x, d)
    return dict(f1=rnd(r["f1"]), kappa=rnd(r["kappa_mean"]), dev=rnd(r["lane_dev"], 1), ids=r["id_switch"],
                flicker=r["flicker"], gold=rnd(r["gold_f1"]) if version == "v1" else None)


def sheet_iaa(wb):
    ws = wb.active
    ws.title = "Bảng đồng thuận"
    heads = ["Nhóm", "Overlap clip 1", "Loại cảnh 1", "Overlap clip 2", "Loại cảnh 2",
             "F1 v0", "F1 v1", "Δ F1", "Kappa v0", "Kappa v1", "Δ Kappa",
             "Lệch vạch v0 (px)", "Lệch vạch v1 (px)", "ID switch v0", "ID switch v1",
             "Flicker v0", "Flicker v1", "F1 so với team-gold (v1)", "Điểm F1-gold (/13)", "Quyết định", "Ghi chú"]
    for c, h in enumerate(heads, 1):
        ws.cell(row=1, column=c, value=h)
    style_header(ws, 1, len(heads))
    v0, v1 = summary("v0"), summary("v1")
    r = 2
    put(ws, r, 1, TEAM_NAME, BLUE, bold=True)
    put(ws, r, 2, "c03", BLUE)
    put(ws, r, 3, "Giao lộ có đèn, ngày", BLUE)
    put(ws, r, 4, "c08", BLUE)
    put(ws, r, 5, "Dưới cầu cạn, không vạch, xe máy che, ngày", BLUE)
    put(ws, r, 6, v0["f1"], BLUE, "0.00")
    put(ws, r, 7, v1["f1"], BLUE, "0.00")
    put(ws, r, 8, f"=G{r}-F{r}", BLACK, "+0.00;-0.00;0.00")
    put(ws, r, 9, v0["kappa"], BLUE, "0.00")
    put(ws, r, 10, v1["kappa"], BLUE, "0.00")
    put(ws, r, 11, f"=J{r}-I{r}", BLACK, "+0.00;-0.00;0.00")
    put(ws, r, 12, v0["dev"], BLUE, "0.0")
    put(ws, r, 13, v1["dev"], BLUE, "0.0")
    put(ws, r, 14, v0["ids"], BLUE, "0")
    put(ws, r, 15, v1["ids"], BLUE, "0")
    put(ws, r, 16, v0["flicker"], BLUE, "0")
    put(ws, r, 17, v1["flicker"], BLUE, "0")
    put(ws, r, 18, v1["gold"], BLUE, "0.00")
    put(ws, r, 19, f'=IF(R{r}="","",ROUND(MAX(0,MIN(1,(R{r}-0.5)/0.35))*13,1))', BLACK, "0.0")
    put(ws, r, 20, "='Phiếu QC 2'!C9", "008000")
    put(ws, r, 21, "3 bản ann của c03 và c08 giống hệt nhau ở cả 2 vòng nên F1 và kappa = 1,00; "
                   "không có chỗ bất đồng thật. Nguồn: iaa_report.md, reports/iaa_v0.json, iaa_v1.json", BLUE)
    ws.cell(row=r, column=19).comment = Comment(
        "Điểm phần F1 so với team-gold: F1 ≤ 0,50 → 0 điểm, F1 ≥ 0,85 → 13 điểm, ở giữa tuyến tính "
        "(cùng công thức với code/iaa.py quality_points).", "Nhóm")
    # các dòng trống cho nhóm khác
    for rr in range(3, 9):
        for c in range(1, len(heads) + 1):
            put(ws, rr, c, None, fill=INPUT_FILL if c not in (8, 11, 19) else None)
        put(ws, rr, 8, f'=IF(OR(F{rr}="",G{rr}=""),"",G{rr}-F{rr})', BLACK, "+0.00;-0.00;0.00")
        put(ws, rr, 11, f'=IF(OR(I{rr}="",J{rr}=""),"",J{rr}-I{rr})', BLACK, "+0.00;-0.00;0.00")
        put(ws, rr, 19, f'=IF(R{rr}="","",ROUND(MAX(0,MIN(1,(R{rr}-0.5)/0.35))*13,1))', BLACK, "0.0")
    widths = [16, 9, 20, 9, 24, 7, 7, 7, 8, 8, 8, 9, 9, 9, 9, 8, 8, 12, 10, 11, 60]
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[ws.cell(row=1, column=i).column_letter].width = w
    ws.freeze_panes = "B2"
    legend(ws, 10, [
        "Cách dùng: mỗi nhóm một dòng. Ô nền vàng là ô nhập (chữ xanh = số nhập tay), ô chữ đen là công thức (Δ, điểm).",
        "Dòng 2 là số liệu thật của nhóm Đại Tướng TL, lấy từ reports/iaa_v0.json và reports/iaa_v1.json (tạo bằng code/iaa.py).",
        "F1: ghép cặp IoU ≥ 0,5 trong từng frame (polyline vẽ thành dải 12 px). Kappa: trung bình các thuộc tính. ID switch đếm hai chiều.",
    ])


def parse_forms():
    text = (ROOT / "guideline" / "forms_task5.md").read_text(encoding="utf-8")
    forms = []
    for block in re.split(r"\n## ", text)[1:]:
        title = block.splitlines()[0].strip()
        m = re.match(r"(CR-[A-Za-z]+-\d+)\s*·\s*(.*)", title)
        if not m:
            continue
        cols = {}
        for line in block.splitlines():
            mm = re.match(r"\|\s*([a-z_ /]+?)\s*\|\s*(.*?)\s*\|\s*$", line)
            if mm and mm.group(1) not in ("Cột",):
                cols[mm.group(1)] = re.sub(r"\*\*|`", "", mm.group(2))
        forms.append((m.group(1), m.group(2), cols))
    return forms


def sheet_forms(wb, proposer):
    ws = wb.create_sheet("Form đề xuất")
    heads = ["cr_id", "Tiêu đề", "team", "proposer", "evidence", "current_rule", "problem",
             "proposed_rule", "impact", "status", "coach_note"]
    for c, h in enumerate(heads, 1):
        ws.cell(row=1, column=c, value=h)
    style_header(ws, 1, len(heads))
    dv = DataValidation(type="list", formula1='"Approve,Reject,Need info"', allow_blank=True)
    ws.add_data_validation(dv)
    for i, (cr, title, cols) in enumerate(parse_forms(), 2):
        status = cols.get("status / coach_note", "")
        st = "Approve" if "Approve" in status else ""
        vals = [cr, title, cols.get("team", TEAM_NAME), proposer, cols.get("evidence"), cols.get("current_rule"),
                cols.get("problem"), cols.get("proposed_rule"), cols.get("impact"), st,
                f"Coach duyệt ngày {DATE}" if st else ""]
        for c, v in enumerate(vals, 1):
            put(ws, i, c, v, BLUE)
        dv.add(ws.cell(row=i, column=10))
        ws.row_dimensions[i].height = 150
    for col, w in zip("ABCDEFGHIJK", [17, 26, 12, 16, 40, 34, 44, 44, 40, 10, 18]):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "C2"
    legend(ws, ws.max_row + 2, [
        "Các cột theo Google Form của lớp (lab mục 7). Nội dung lấy từ guideline/forms_task5.md; ảnh bằng chứng ở docs/img/CR0x_*_blurred.jpg (đã làm mờ).",
        "status: Approve / Reject / Need info (chọn từ danh sách). Coach không ghi nhận xét riêng nên coach_note chỉ ghi ngày duyệt.",
    ])


def sheet_registry(wb):
    ws = wb.create_sheet("Edge Case Registry")
    heads = ["Mã ca", "Mã form gốc", "Mô tả", "Quyết định cuối cùng", "Ví dụ (nhóm + clip + frame)",
             "Loại cảnh", "Người duyệt", "Ngày"]
    for c, h in enumerate(heads, 1):
        ws.cell(row=1, column=c, value=h)
    style_header(ws, 1, len(heads))
    rows = [
        ("EC10", "CR-DaiTuongTL-01", "Đèn LED tối 2–3 frame do camera bắt nhịp nhấp nháy, rồi sáng lại cùng màu",
         "Đèn tối ≤ 3 frame giữa hai frame cùng màu → giữ màu đó; chỉ gán off khi tối > 3 frame; đầu/cuối clip lấy màu frame sáng gần nhất",
         "Đại Tướng TL · c06 · f10–f12", "Giao lộ có đèn"),
        ("EC01, EC11", "CR-DaiTuongTL-02", "Bảng đếm ngược (bảng số LED) gắn cạnh đèn giao thông",
         "Không gán, không tính vào box traffic_light; box đèn chỉ ôm vỏ chứa bóng đèn; đưa vào vùng không gán",
         "Đại Tướng TL · c03 · f01–f09", "Giao lộ có đèn"),
        ("EC04, EC13", "CR-DaiTuongTL-03", "Vạch và chữ trên mặt đường đã mờ, vẫn đạt ngưỡng kích thước",
         "Chỉ gán khi xác định được thuộc tính bắt buộc trong ≥ 2 frame liên tiếp; bỏ road_text content='?'",
         "Đại Tướng TL · c02 · f16–f20", "Hẻm, vạch mờ"),
        ("EC12", "CR-DaiTuongTL-04", "Mép đường đổi loại dọc clip (bó vỉa bê tông → sơn đỏ-trắng)",
         "Giữ 1 track; curb_type theo đoạn mép ở nửa dưới ảnh; đổi khi loại mới chiếm quá nửa",
         "Đại Tướng TL · c08 · f01, f18", "Dưới cầu cạn, xe máy che"),
    ]
    for i, row in enumerate(rows, 2):
        for c, v in enumerate(list(row) + ["Coach", DATE], 1):
            put(ws, i, c, v, BLUE)
        ws.row_dimensions[i].height = 48
    for col, w in zip("ABCDEFGH", [11, 18, 40, 55, 26, 20, 10, 11]):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "B2"
    legend(ws, len(rows) + 3, ["Chỉ ghi ca đã được coach Approve. Nguồn: edge_cases.csv, changelog.md."])


def sheet_qc(wb):
    ws = wb.create_sheet("Phiếu QC 2")
    rows = list(csv.DictReader(open(ROOT / "qc2_sheet.csv", encoding="utf-8-sig")))
    n = len(rows)
    first = sum(1 for r in rows if r["note"].startswith("Vòng 1: chinh"))
    for c, h in enumerate(["Chỉ số", "Vòng 1", "Sau Rework"], 1):
        ws.cell(row=1, column=c, value=h)
    style_header(ws, 1, 3)
    data = [("Số nhãn đã kiểm", n, n), ("Lỗi nặng", 0, 0), ("Lỗi chính", first, 0), ("Lỗi nhẹ", 0, 0),
            ("Lỗi dữ liệu QCD nặng", 0, 0), ("Ca chờ coach duyệt", 0, 0)]
    for i, (k, a, b) in enumerate(data, 2):
        put(ws, i, 1, k)
        put(ws, i, 2, a, BLUE, "0")
        put(ws, i, 3, b, BLUE, "0")
    put(ws, 8, 1, "Tỉ lệ lỗi chính", bold=True)
    for col in "BC":
        put(ws, 8, "ABC".index(col) + 1, f"=IF({col}2=0,0,{col}4/{col}2)", BLACK, "0.0%")
    put(ws, 9, 1, "Quyết định", bold=True)
    for col in "BC":
        put(ws, 9, "ABC".index(col) + 1,
            f'=IF({col}2<60,"Kiểm thêm",IF(OR({col}3>0,{col}6>0),"Rework",IF({col}8>0.05,"Rework",IF({col}7>0,"Hold","Release"))))',
            BLACK, bold=True)
    for col, w in zip("ABC", [26, 14, 14]):
        ws.column_dimensions[col].width = w
    legend(ws, 11, [
        "Quy tắc (lab mục 7, theo thứ tự): mẫu < 60 → kiểm thêm; ≥ 1 lỗi nặng → Rework; lỗi chính > 5% → Rework; còn ca chờ duyệt → Hold; còn lại → Release.",
        "Nguồn: qc2_sheet.csv (64 nhãn, cột note giữ lỗi vòng 1), decision.md. Vòng 1: 2 shape mũi tên (c09), 1 group biển (c06), 1 màu đèn tối (c06), 1 occluded (c04).",
    ])


def main():
    team_file = ROOT / "slides" / "team.json"
    proposer = "Guideline owner"
    if team_file.exists():
        for name, role, _ in json.loads(team_file.read_text(encoding="utf-8")).get("team_rows", []):
            if role.startswith("Guideline owner"):
                proposer = f"{name} (Guideline owner)"
    wb = Workbook()
    sheet_iaa(wb)
    sheet_forms(wb, proposer)
    sheet_registry(wb)
    sheet_qc(wb)
    wb.calculation.fullCalcOnLoad = True
    wb.save(OUT)
    print(OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
