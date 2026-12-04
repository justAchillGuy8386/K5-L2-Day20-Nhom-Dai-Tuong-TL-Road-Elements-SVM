"""Tải nhãn từ CVAT về cvat_export/ theo định dạng CVAT for video 1.1 (dùng sau Task 3 và Task 6).

Tên file: task overlap (DaiTuongTL_c03_ann1) -> DaiTuongTL_c03_ann1.xml
          task clip riêng (DaiTuongTL_c04)   -> DaiTuongTL_c04_<người được giao task hoặc 'ann'>.xml
Tài khoản lấy từ biến môi trường CVAT_URL, CVAT_USER, CVAT_PASS (như cvat_setup.py).

Chạy:  python code/cvat_pull.py                 # mọi task trong project
       python code/cvat_pull.py c03 c08         # chỉ các clip này
"""
import io
import re
import sys
import zipfile

from common import ROOT, TEAM
from cvat_setup import PROJECT_NAME, Cvat

FORMAT = "CVAT for video 1.1"


def export_xml(cv: Cvat, tid: int) -> bytes:
    d = cv.req("POST", f"/tasks/{tid}/dataset/export", params={"format": FORMAT, "save_images": "false"})
    cv.wait(d["rq_id"], f"export task {tid}")
    url = cv.req("GET", f"/requests/{d['rq_id']}")["result_url"]
    r = cv.s.get(url, timeout=300)
    r.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        xml = z.read("annotations.xml")
    # repo public: bỏ email chủ task / người được giao (thông tin cá nhân) khỏi file export
    return re.sub(rb"<email>[^<]*</email>", b"<email></email>", xml)


def main(only):
    cv = Cvat()
    proj = [p for p in cv.all("/projects", name=PROJECT_NAME) if p["name"] == PROJECT_NAME]
    if not proj:
        raise SystemExit(f"Không thấy project {PROJECT_NAME}; chạy code/cvat_setup.py trước")
    out_dir = ROOT / "cvat_export"
    out_dir.mkdir(exist_ok=True)
    for t in sorted(cv.all("/tasks", project_id=proj[0]["id"]), key=lambda t: t["name"]):
        m = re.match(rf"^{re.escape(TEAM)}_(c\d+)(?:_([A-Za-z0-9]+))?$", t["name"])
        if not m or (only and m.group(1) not in only):
            continue
        who = m.group(2) or ((t.get("assignee") or {}).get("username") or "ann")
        who = re.sub(r"[^A-Za-z0-9]", "", who)
        path = out_dir / f"{TEAM}_{m.group(1)}_{who}.xml"
        path.write_bytes(export_xml(cv, t["id"]))
        print(f"{t['name']} (#{t['id']}) -> {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main(set(sys.argv[1:]))
