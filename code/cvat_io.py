"""Đọc / ghi file CVAT for video 1.1 (XML).

Cấu trúc trả về của load_tracks():
    {track_id: Track(id, label, shapes={frame: Shape})}
Shape: type ('box' | 'polyline' | 'polygon'), points [(x, y), ...] (box: [(xtl, ytl), (xbr, ybr)]),
       attrs {tên: giá trị}, occluded (bool), keyframe (bool).
Shape có outside="1" bị bỏ qua (vật không còn trong hình).
Frame đánh số từ 0 như trong CVAT: frame 0 = file _001.jpg.
"""
from dataclasses import dataclass, field
import xml.etree.ElementTree as ET

SHAPE_TAGS = ("box", "polyline", "polygon", "points")


@dataclass
class Shape:
    type: str
    points: list
    attrs: dict
    occluded: bool = False
    keyframe: bool = True


@dataclass
class Track:
    id: int
    label: str
    source: str = "manual"
    shapes: dict = field(default_factory=dict)  # frame -> Shape

    def frames(self):
        return sorted(self.shapes)


def _parse_points(s: str):
    return [tuple(float(v) for v in p.split(",")) for p in s.split(";") if p]


def load_tracks(path) -> dict:
    root = ET.parse(path).getroot()
    tracks = {}
    for t in root.iter("track"):
        tr = Track(id=int(t.get("id")), label=t.get("label"), source=t.get("source", "manual"))
        for el in t:
            if el.tag not in SHAPE_TAGS or el.get("outside") == "1":
                continue
            if el.tag == "box":
                pts = [(float(el.get("xtl")), float(el.get("ytl"))),
                       (float(el.get("xbr")), float(el.get("ybr")))]
            else:
                pts = _parse_points(el.get("points", ""))
            attrs = {a.get("name"): (a.text or "") for a in el.findall("attribute")}
            tr.shapes[int(el.get("frame"))] = Shape(
                type=el.tag, points=pts, attrs=attrs,
                occluded=el.get("occluded") == "1", keyframe=el.get("keyframe", "1") == "1")
        tracks[tr.id] = tr
    return tracks


def load_meta(path) -> dict:
    root = ET.parse(path).getroot()
    size = root.find(".//original_size")
    task = root.find(".//task")
    return {
        "width": int(size.findtext("width")) if size is not None else 1280,
        "height": int(size.findtext("height")) if size is not None else 720,
        "size": int(task.findtext("size")) if task is not None and task.findtext("size") else None,
        "name": task.findtext("name") if task is not None else "",
    }


def by_frame(tracks: dict) -> dict:
    """{frame: [(track_id, label, Shape), ...]}"""
    out = {}
    for tr in tracks.values():
        for f, sh in tr.shapes.items():
            out.setdefault(f, []).append((tr.id, tr.label, sh))
    return out


def save_tracks(tracks: dict, path, n_frames: int, width: int = 1280, height: int = 720,
                task_name: str = "", labels: list | None = None):
    """Ghi file CVAT for video 1.1 để import vào CVAT (Upload annotations).

    Mỗi track được đóng bằng một shape outside="1" ở frame ngay sau frame cuối (nếu còn frame).
    """
    root = ET.Element("annotations")
    ET.SubElement(root, "version").text = "1.1"
    meta = ET.SubElement(root, "meta")
    task = ET.SubElement(meta, "task")
    ET.SubElement(task, "name").text = task_name
    ET.SubElement(task, "size").text = str(n_frames)
    ET.SubElement(task, "mode").text = "interpolation"
    if labels:
        lbls = ET.SubElement(task, "labels")
        for lb in labels:
            le = ET.SubElement(lbls, "label")
            ET.SubElement(le, "name").text = lb["name"]
            ET.SubElement(le, "type").text = lb.get("type", "any")
            attrs = ET.SubElement(le, "attributes")
            for a in lb.get("attributes", []):
                ae = ET.SubElement(attrs, "attribute")
                ET.SubElement(ae, "name").text = a["name"]
                ET.SubElement(ae, "mutable").text = str(a.get("mutable", True))
                ET.SubElement(ae, "input_type").text = a.get("input_type", "select")
                ET.SubElement(ae, "default_value").text = a.get("default_value", "")
                ET.SubElement(ae, "values").text = "\n".join(a.get("values", []))
    osz = ET.SubElement(task, "original_size")
    ET.SubElement(osz, "width").text = str(width)
    ET.SubElement(osz, "height").text = str(height)

    for new_id, tr in enumerate(sorted(tracks.values(), key=lambda t: t.id)):
        te = ET.SubElement(root, "track", id=str(new_id), label=tr.label, source=tr.source)
        frames = tr.frames()
        for f in frames:
            _shape_el(te, f, tr.shapes[f], outside=False)
        if frames and frames[-1] + 1 < n_frames:
            _shape_el(te, frames[-1] + 1, tr.shapes[frames[-1]], outside=True)
    ET.indent(root)
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def _shape_el(parent, frame, sh: Shape, outside: bool):
    common = {"frame": str(frame), "outside": "1" if outside else "0",
              "occluded": "1" if sh.occluded else "0",
              "keyframe": "1" if (sh.keyframe or outside) else "0", "z_order": "0"}
    if sh.type == "box":
        (x1, y1), (x2, y2) = sh.points
        el = ET.SubElement(parent, "box", **common, xtl=f"{x1:.2f}", ytl=f"{y1:.2f}",
                           xbr=f"{x2:.2f}", ybr=f"{y2:.2f}")
    else:
        el = ET.SubElement(parent, sh.type, **common,
                           points=";".join(f"{x:.2f},{y:.2f}" for x, y in sh.points))
    for k, v in sh.attrs.items():
        ET.SubElement(el, "attribute", name=k).text = v
