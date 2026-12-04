"""Cấu hình và hàm dùng chung cho các script của nhóm."""
import csv
import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "raw"
FRAMES_DIR = ROOT / "frames"
SOURCES_CSV = ROOT / "sources.csv"

# Tên nhóm dùng trong tên file frame / task CVAT. Đổi bằng biến môi trường TEAM.
TEAM = os.environ.get("TEAM", "DaiTuongTL")  # nhóm Đại Tướng TL

FRAMES_PER_CLIP = 20
FPS = 5
FRAME_WIDTH = 1280

SCENES = {
    "giao_lo_den": "Giao lộ có đèn",
    "vach_ro": "Đường có vạch rõ",
    "hem_vach_mo": "Hẻm / vạch mờ / không vạch",
    "nhieu_bien": "Đoạn nhiều biển báo",
}
SOURCE_TYPES = {"tu_quay", "dashcam_nguoi_than", "creative_commons", "youtube_coach_duyet"}
REQUIRED_COLUMNS = [
    "clip_id", "video_file", "source_type", "url_or_owner", "licence_or_consent",
    "recorded_date", "location", "start_time", "scene", "conditions", "overlap", "note",
]


def ffmpeg_exe() -> str:
    """ffmpeg trên PATH, nếu không có thì dùng bản đóng gói của imageio-ffmpeg."""
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError as e:
        raise SystemExit("Không tìm thấy ffmpeg. Cài ffmpeg hoặc: pip install imageio-ffmpeg") from e


def read_sources(path: Path = SOURCES_CSV) -> list[dict]:
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def frame_name(clip_id: str, idx: int) -> str:
    """idx bắt đầu từ 1 -> teamA_c01_001.jpg"""
    return f"{TEAM}_{clip_id}_{idx:03d}.jpg"
