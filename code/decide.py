"""Task 6: áp quy tắc Release / Hold / Rework và viết decision.md (memo 5 dòng).

Đầu vào:
  qc2_sheet.csv   (reviewer đã điền cột severity: nang / chinh / nhe / ok)
  qcd_findings.csv (tuỳ chọn) lỗi dữ liệu: code, severity, detail   (QCD-25 thiếu thông tin -> Hold)
  edge_cases.csv  (ca có status 'chờ duyệt' / 'need info' -> Hold)
  reports/iaa_v0.json, reports/iaa_v1.json (để điền dòng đồng thuận)
  sources.csv
Quy tắc (xét theo thứ tự): mẫu < 60 -> kiểm thêm; >= 1 lỗi nặng -> Rework (QCD-25 thiếu thông tin -> Hold);
lỗi chính > 5% -> Rework; còn ca chờ coach duyệt -> Hold; còn lại -> Release.

Chạy:  python code/decide.py
"""
import csv
import json
from datetime import date

from common import ROOT, read_sources


def read_csv(p):
    if not p.exists():
        return []
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def iaa_line():
    from iaa import summary, fmt
    S = {}
    for v in ("v0", "v1"):
        p = ROOT / "reports" / f"iaa_{v}.json"
        if p.exists():
            S[v] = summary(json.loads(p.read_text(encoding="utf-8")))
    if not S:
        return "Đồng thuận (2 overlap clip): chưa đo"
    g = lambda k: " → ".join(fmt(S[v][k]) for v in S)
    return f"Đồng thuận (2 overlap clip): F1 {g('f1')}, kappa {g('kappa_mean')}, ID switch {g('id_switch')}"


def main():
    qc = read_csv(ROOT / "qc2_sheet.csv")
    qcd = read_csv(ROOT / "qcd_findings.csv")
    edges = read_csv(ROOT / "edge_cases.csv")
    src = read_sources()

    checked = [r for r in qc if r.get("severity", "").strip()]
    n = len(checked)
    sev = [r["severity"].strip().lower() for r in checked]
    heavy, major, minor = sev.count("nang"), sev.count("chinh"), sev.count("nhe")
    qcd_heavy = [r for r in qcd if r.get("severity", "").lower() == "nang"]
    qcd25_missing = [r for r in qcd_heavy if r.get("code") == "QCD-25" and "thiếu" in r.get("detail", "").lower()]
    pending = [e for e in edges if e.get("status", "").strip().lower() in ("chờ duyệt", "cho duyet", "need info", "pending")]
    major_rate = major / n if n else 0.0

    if n < 60:
        decision, why = "KIỂM THÊM", f"mẫu mới có {n} nhãn (< 60)"
    elif heavy or (len(qcd_heavy) > len(qcd25_missing)):
        decision, why = "Rework", f"{heavy + len(qcd_heavy) - len(qcd25_missing)} lỗi nặng"
    elif qcd25_missing:
        decision, why = "Hold", "QCD-25 thiếu thông tin nguồn, chờ bổ sung"
    elif major_rate > 0.05:
        decision, why = "Rework", f"lỗi chính {major_rate:.1%} > 5%"
    elif pending:
        decision, why = "Hold", f"còn {len(pending)} ca chờ coach duyệt ({', '.join(e['case_id'] for e in pending)})"
    else:
        decision, why = "Release", f"0 lỗi nặng, lỗi chính {major_rate:.1%} ≤ 5%, không còn ca chờ duyệt"

    n_frames = 20 * len(src)
    n_cc = sum(r["source_type"] == "creative_commons" for r in src)
    n_yt = sum(r["source_type"] == "youtube_coach_duyet" for r in src)
    memo = [
        f"Nhóm: Đại Tướng TL   Guideline: v1   Ngày: {date.today():%Y-%m-%d}   Dữ liệu: {len(src)} clip / {n_frames} frame "
        f"({n_cc} Creative Commons, {n_yt} YouTube coach duyệt)",
        f"Mẫu kiểm: {n} nhãn (≥ 60) · lỗi nặng: {heavy} · lỗi chính: {major_rate:.1%} · lỗi nhẹ: {minor} · "
        f"lỗi dữ liệu (QCD): {len(qcd)}",
        iaa_line(),
        f"Quyết định: {decision} — lý do: {why}",
        "Rủi ro còn lại: <nhóm điền: vd 8/10 clip dùng YouTube giấy phép chuẩn (coach duyệt, chỉ dùng trong lớp); "
        "c01 và c02 cùng video gốc; c08 khó (dưới cầu cạn)>",
    ]
    (ROOT / "decision.md").write_text("# Memo quyết định\n\n" + "  \n".join(memo) + "\n", encoding="utf-8")
    print("\n".join(memo))


if __name__ == "__main__":
    main()
