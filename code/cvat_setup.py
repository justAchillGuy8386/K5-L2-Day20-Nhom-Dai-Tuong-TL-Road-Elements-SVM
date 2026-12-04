"""Tạo project + task trên CVAT (REST API) và nạp pre-label.

Tài khoản lấy từ biến môi trường, KHÔNG ghi vào code:
    CVAT_URL  (mặc định http://localhost:8080)
    CVAT_USER, CVAT_PASS
Chạy:
    python code/cvat_setup.py                     # tạo project, 8 task clip riêng, task overlap cho 3 người + gold
    python code/cvat_setup.py --annotators 2      # nhóm 4 người (2 người gán)
    python code/cvat_setup.py --no-prelabel       # không nạp pre-label
Chạy lại an toàn: task đã có (cùng tên trong project) thì bỏ qua, không tạo trùng.
"""
import argparse
import json
import os
import time

import requests

from common import FRAMES_DIR, ROOT, TEAM, read_sources

PROJECT_NAME = f"Day20-{TEAM}-Road"


class Cvat:
    def __init__(self):
        self.base = os.environ.get("CVAT_URL", "http://localhost:8080").rstrip("/") + "/api"
        self.s = requests.Session()
        self.s.auth = (os.environ["CVAT_USER"], os.environ["CVAT_PASS"])

    def req(self, method, path, **kw):
        r = self.s.request(method, self.base + path, timeout=300, **kw)
        if not r.ok:
            raise RuntimeError(f"{method} {path} -> {r.status_code}: {r.text[:300]}")
        return r.json() if r.content else {}

    def wait(self, rq_id, what):
        for _ in range(600):
            st = self.req("GET", f"/requests/{rq_id}")
            if st["status"] == "finished":
                return
            if st["status"] == "failed":
                raise RuntimeError(f"{what} lỗi: {st.get('message')}")
            time.sleep(1)
        raise TimeoutError(what)

    def all(self, path, **params):
        out, page = [], 1
        while True:
            d = self.req("GET", path, params={**params, "page": page, "page_size": 100})
            out += d["results"]
            if not d.get("next"):
                return out
            page += 1


def project(cv: Cvat) -> int:
    for p in cv.all("/projects", name=PROJECT_NAME):
        if p["name"] == PROJECT_NAME:
            print(f"Project đã có: #{p['id']} {PROJECT_NAME}")
            return p["id"]
    labels = json.loads((ROOT / "guideline" / "cvat_labels.json").read_text(encoding="utf-8"))
    p = cv.req("POST", "/projects", json={"name": PROJECT_NAME, "labels": labels})
    print(f"Tạo project #{p['id']} {PROJECT_NAME} với {len(labels)} lớp")
    return p["id"]


def create_task(cv: Cvat, pid: int, name: str, clip: str, existing: dict) -> int:
    if name in existing:
        print(f"  = {name} (#{existing[name]}) đã có")
        return existing[name]
    files = sorted((FRAMES_DIR / clip).glob("*.jpg"))
    t = cv.req("POST", "/tasks", json={"name": name, "project_id": pid})
    handles = [("client_files[%d]" % i, (p.name, open(p, "rb"), "image/jpeg")) for i, p in enumerate(files)]
    try:
        d = cv.req("POST", f"/tasks/{t['id']}/data", files=handles,
                   data={"image_quality": 95, "sorting_method": "natural", "use_cache": "true"})
    finally:
        for _, (_, fh, _) in handles:
            fh.close()
    cv.wait(d["rq_id"], f"tải ảnh {name}")
    size = cv.req("GET", f"/tasks/{t['id']}")["size"]
    print(f"  + {name} (#{t['id']}) {size} frame")
    return t["id"]


def upload_annotations(cv: Cvat, tid: int, xml_path, name: str):
    with open(xml_path, "rb") as fh:
        d = cv.req("POST", f"/tasks/{tid}/annotations", params={"format": "CVAT 1.1"},
                   files={"annotation_file": (xml_path.name, fh, "application/xml")})
    cv.wait(d["rq_id"], f"nạp pre-label {name}")
    ann = cv.req("GET", f"/tasks/{tid}/annotations")
    print(f"    nạp pre-label: {len(ann['tracks'])} track, {len(ann['shapes'])} shape")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--annotators", type=int, default=3)
    ap.add_argument("--no-prelabel", action="store_true")
    a = ap.parse_args()
    cv = Cvat()
    pid = project(cv)
    existing = {t["name"]: t["id"] for t in cv.all("/tasks", project_id=pid)}
    created = []
    for row in read_sources():
        clip = row["clip_id"]
        if row["overlap"].strip().lower() == "yes":
            names = [f"{TEAM}_{clip}_ann{i}" for i in range(1, a.annotators + 1)] + [f"{TEAM}_{clip}_gold"]
        else:
            names = [f"{TEAM}_{clip}"]
        for name in names:
            is_new = name not in existing
            tid = create_task(cv, pid, name, clip, existing)
            pre = ROOT / "cvat_export" / "prelabel" / f"{TEAM}_{clip}_prelabel.xml"
            if is_new and not a.no_prelabel and pre.exists():
                upload_annotations(cv, tid, pre, name)
            created.append((name, tid))
    url = cv.base[:-4]
    print(f"\nXong: {len(created)} task trong project #{pid}: {url}/projects/{pid}")


if __name__ == "__main__":
    main()
