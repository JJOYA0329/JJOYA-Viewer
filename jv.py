from __future__ import annotations

import io
import json
import math
import os
import re
import sys
import time
import traceback
import unicodedata
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, cast

try:
    import fitz  # PyMuPDF
    HAS_FITZ = True
except Exception:
    fitz = None
    HAS_FITZ = False

try:
    from PIL import Image, ImageOps, ImageDraw, ExifTags
    HAS_PIL = True
except Exception:
    Image = None
    ImageOps = None
    ImageDraw = None
    ExifTags = None
    HAS_PIL = False

try:
    from pillow_heif import register_heif_opener
    register_heif_opener()
    HAS_HEIF = True
except Exception:
    HAS_HEIF = False

Fitz = cast(Any, fitz)
PILImage = cast(Any, Image)
PILImageOps = cast(Any, ImageOps)
PILExifTags = cast(Any, ExifTags)

try:
    from PySide6.QtCore import QDateTime, QEasingCurve, QEvent, QObject, QPoint, QRunnable, QThreadPool, Qt, QLocale, QTimer, QSize, Signal, Slot, QVariantAnimation, QUrl
    from PySide6.QtGui import (
        QAction,
        QActionGroup,
        QColor,
        QDesktopServices,
        QImage,
        QKeySequence,
        QPainter,
        QPixmap,
        QShortcut,
        QIcon,
        QTransform,
    )
    from PySide6.QtWidgets import (
        QApplication,
        QAbstractItemView,
        QDialog,
        QFileDialog,
        QFrame,
        QGraphicsPixmapItem,
        QGraphicsScene,
        QGraphicsTextItem,
        QGraphicsView,
        QGridLayout,
        QHBoxLayout,
        QLabel,
        QListWidget,
        QListWidgetItem,
        QMainWindow,
        QMenu,
        QMessageBox,
        QPushButton,
        QScrollArea,
        QSplitter,
        QStatusBar,
        QTextEdit,
        QVBoxLayout,
        QWidget,
    )
except ModuleNotFoundError as e:
    if e.name == "PySide6":
        print(
            "PySide6가 설치되어 있지 않습니다. "
            "가상환경을 활성화한 뒤 `pip install PySide6 pillow PyMuPDF pillow-heif`를 실행하세요.",
            file=sys.stderr,
        )
    raise


APP_NAME = "JJOYA Viewer"
APP_VERSION = "4.1"
APP_DIR_NAME = "JJOYA_Viewer_v4"

LANGUAGES = {
    "ko": "한국어",
    "en": "English",
}

TEXT = {
    "ko": {
        "ready": "준비됨",
        "open_file": "파일 열기",
        "open_folder": "폴더 열기",
        "previous_page": "이전 페이지",
        "next_page": "다음 페이지",
        "fit_window": "창에 맞춤",
        "fit_width": "너비에 맞춤",
        "fit_height": "높이에 맞춤",
        "actual_size": "100%",
        "zoom_in": "확대",
        "zoom_out": "축소",
        "thumbnails": "썸네일",
        "touch_mode": "터치 모드",
        "slide_transition": "슬라이드 전환",
        "double_page": "두 쪽 보기",
        "rotate_right": "오른쪽으로 회전",
        "rotate_left": "왼쪽으로 회전",
        "slideshow": "슬라이드쇼",
        "slideshow_interval": "슬라이드쇼 간격",
        "recent": "최근 파일",
        "image_info": "이미지 정보 / EXIF",
        "shortcuts": "단축키",
        "license_info": "저작권 / 라이선스",
        "reset_settings": "설정 초기화",
        "worship_timer": "시계 / 타이머",
        "timer_start": "시작",
        "timer_stop": "정지",
        "timer_reset": "리셋",
        "tools_menu": "도구(&T)",
        "fullscreen": "전체 화면",
        "navigation_bar": "내비게이션 바",
        "file_menu": "파일(&F)",
        "view_menu": "보기(&V)",
        "zoom_menu": "확대 / 맞춤",
        "layout_menu": "레이아웃",
        "playback_menu": "재생(&P)",
        "overlay_menu": "오버레이",
        "language_menu": "언어(&L)",
        "help_menu": "도움말(&H)",
        "close_document": "문서 닫기",
        "exit": "종료",
        "go_to": "이동",
        "go_to_page": "{page}페이지로 이동",
        "first_page": "첫 페이지",
        "last_page": "마지막 페이지",
        "copy": "복사",
        "copy_page_name": "페이지 이름",
        "copy_source_path": "원본 경로",
        "copy_page_number": "페이지 번호",
        "page_name_copied": "페이지 이름을 복사했습니다",
        "source_path_copied": "원본 경로를 복사했습니다",
        "page_number_copied": "페이지 번호를 복사했습니다",
        "open_containing_folder": "포함된 폴더 열기",
        "no_document_loaded": "열린 문서가 없습니다",
        "no_recent_files": "최근 파일 없음",
        "open": "열기",
        "pin": "고정",
        "unpin": "고정 해제",
        "remove_from_list": "목록에서 제거",
        "clear_recent": "최근 파일 비우기",
        "seconds": "{seconds}초",
        "slideshow_started": "슬라이드쇼 시작",
        "slideshow_stopped": "슬라이드쇼 정지",
        "loading": "불러오는 중...",
        "open_failed": "열기 실패",
        "open_failed_title": "열기 실패",
        "document_pages": "{title} | {count}페이지",
        "no_open_image": "열려 있는 이미지가 없습니다.",
        "open_map": "지도 열기",
        "close": "닫기",
        "touch_on": "터치 모드 켜짐",
        "touch_off": "터치 모드 꺼짐",
        "slide_on": "슬라이드 전환 켜짐",
        "slide_off": "슬라이드 전환 꺼짐",
        "reset_prompt": "창 위치, 최근 목록, 보기 설정, 마지막 페이지 기록을 기본값으로 되돌릴까요?",
        "empty_canvas": "파일을 열거나 이 창으로 드래그하세요",
        "view_state_window": "창맞춤",
        "view_state_width": "너비맞춤",
        "view_state_height": "높이맞춤",
        "view_state_double": "두 쪽",
        "view_state_rotation": "회전 {degrees}도",
        "view_state_slideshow": "슬라이드쇼 {seconds}초",
        "zoom_in_status": "확대",
        "zoom_out_status": "축소",
        "fit_window_status": "창에 맞춤",
        "fit_width_status": "너비에 맞춤",
        "fit_height_status": "높이에 맞춤",
        "nav_doc_empty": "문서 없음",
        "nav_open": "열기",
        "nav_folder": "폴더",
        "nav_pin": "고정",
        "nav_auto": "자동",
        "nav_list": "목록",
        "nav_fit": "맞춤",
        "nav_fullscreen": "전체",
        "nav_window": "창모드",
    },
    "en": {
        "ready": "Ready",
        "open_file": "Open File",
        "open_folder": "Open Folder",
        "previous_page": "Previous Page",
        "next_page": "Next Page",
        "fit_window": "Fit to Window",
        "fit_width": "Fit Width",
        "fit_height": "Fit Height",
        "actual_size": "100%",
        "zoom_in": "Zoom In",
        "zoom_out": "Zoom Out",
        "thumbnails": "Thumbnails",
        "touch_mode": "Touch Mode",
        "slide_transition": "Slide Transition",
        "double_page": "Two Page View",
        "rotate_right": "Rotate Right",
        "rotate_left": "Rotate Left",
        "slideshow": "Slideshow",
        "slideshow_interval": "Slideshow Interval",
        "recent": "Recent",
        "image_info": "Image Info / EXIF",
        "shortcuts": "Shortcuts",
        "license_info": "Copyright / Licenses",
        "reset_settings": "Reset Settings",
        "worship_timer": "Clock / Timer",
        "timer_start": "Start",
        "timer_stop": "Stop",
        "timer_reset": "Reset",
        "tools_menu": "Tools(&T)",
        "fullscreen": "Fullscreen",
        "navigation_bar": "Navigation Bar",
        "file_menu": "File(&F)",
        "view_menu": "View(&V)",
        "zoom_menu": "Zoom / Fit",
        "layout_menu": "Layout",
        "playback_menu": "Playback",
        "overlay_menu": "Overlays",
        "language_menu": "Language",
        "help_menu": "Help(&H)",
        "close_document": "Close Document",
        "exit": "Exit",
        "go_to": "Go To",
        "go_to_page": "Go to Page {page}",
        "first_page": "First Page",
        "last_page": "Last Page",
        "copy": "Copy",
        "copy_page_name": "Page Name",
        "copy_source_path": "Source Path",
        "copy_page_number": "Page Number",
        "page_name_copied": "Page name copied",
        "source_path_copied": "Source path copied",
        "page_number_copied": "Page number copied",
        "open_containing_folder": "Open Containing Folder",
        "no_document_loaded": "No document loaded",
        "no_recent_files": "No Recent Files",
        "open": "Open",
        "pin": "Pin",
        "unpin": "Unpin",
        "remove_from_list": "Remove from List",
        "clear_recent": "Clear Recent",
        "seconds": "{seconds} seconds",
        "slideshow_started": "Slideshow started",
        "slideshow_stopped": "Slideshow stopped",
        "loading": "Loading...",
        "open_failed": "Open failed",
        "open_failed_title": "Open Failed",
        "document_pages": "{title} | {count} pages",
        "no_open_image": "No image is open.",
        "open_map": "Open Map",
        "close": "Close",
        "touch_on": "Touch mode on",
        "touch_off": "Touch mode off",
        "slide_on": "Slide transition on",
        "slide_off": "Slide transition off",
        "reset_prompt": "Reset window position, recent list, view settings, and last page history to defaults?",
        "empty_canvas": "Open a file or drag one into this window",
        "view_state_window": "Fit Window",
        "view_state_width": "Fit Width",
        "view_state_height": "Fit Height",
        "view_state_double": "Two Page",
        "view_state_rotation": "Rotation {degrees} deg",
        "view_state_slideshow": "Slideshow {seconds}s",
        "zoom_in_status": "Zoom In",
        "zoom_out_status": "Zoom Out",
        "fit_window_status": "Fit Window",
        "fit_width_status": "Fit Width",
        "fit_height_status": "Fit Height",
        "nav_doc_empty": "No Doc",
        "nav_open": "Open",
        "nav_folder": "Folder",
        "nav_pin": "Pin",
        "nav_auto": "Auto",
        "nav_list": "List",
        "nav_fit": "Fit",
        "nav_fullscreen": "Full",
        "nav_window": "Window",
    },
}

IMAGE_EXTS = {
    ".jpg", ".jpeg", ".png", ".bmp", ".gif", ".webp",
    ".heic", ".heif", ".tif", ".tiff", ".avif",
}
PDF_EXTS = {".pdf"}
ZIP_EXTS = {".zip", ".cbz"}
SUPPORTED_EXTS = IMAGE_EXTS | PDF_EXTS | ZIP_EXTS

THUMB_SIZE = QSize(132, 176)
THUMB_CACHE_LIMIT = 600
RENDER_CACHE_LIMIT_BYTES = 256 * 1024 * 1024
MAX_DISPLAY_PIXELS = 48_000_000
PDF_DISPLAY_SCALE = 2.0
PDF_THUMB_MAX_EDGE = 360


def app_data_dir() -> Path:
    base = os.environ.get("LOCALAPPDATA") or str(Path.home())
    path = Path(base) / APP_DIR_NAME
    try:
        path.mkdir(parents=True, exist_ok=True)
    except Exception:
        path = Path.home() / "Documents" / APP_DIR_NAME
        path.mkdir(parents=True, exist_ok=True)
    return path


def app_resource_path(name: str) -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent / name
    return Path(__file__).resolve().parent / name


CONFIG_PATH = app_data_dir() / "config.json"
CRASH_LOG_PATH = app_data_dir() / "crash.log"


def write_crash_log(message: str) -> None:
    try:
        with CRASH_LOG_PATH.open("a", encoding="utf-8") as f:
            f.write(message.rstrip() + "\n\n")
    except Exception:
        pass


def global_exception_hook(exctype, value, tb):
    msg = "".join(traceback.format_exception(exctype, value, tb))
    write_crash_log(msg)
    try:
        QMessageBox.critical(None, "치명적 오류", f"예기치 않은 오류가 발생했습니다.\n\n{value}\n\n로그: {CRASH_LOG_PATH}")
    except Exception:
        pass


sys.excepthook = global_exception_hook


def default_language() -> str:
    try:
        system_locale = QLocale.system().name().lower()
        if system_locale.startswith("ko"):
            return "ko"
    except Exception:
        pass
    return "en"


def default_config() -> Dict:
    return {
        "last_dir": str(Path.home()),
        "show_thumbnails": True,
        "geometry": "",
        "splitter": [],
        "bookmarks": {},
        "touch_mode": False,
        "slide_transition": True,
        "worship_timer_visible": True,
        "double_page_view": False,
        "rotation_degrees": 0,
        "recent_paths": [],
        "recent_pinned": [],
        "slideshow_interval_ms": 5000,
        "language": default_language(),
    }


def load_config() -> Dict:
    default = default_config()
    try:
        if CONFIG_PATH.exists():
            with CONFIG_PATH.open("r", encoding="utf-8") as f:
                loaded = json.load(f)
            if isinstance(loaded, dict):
                default.update(loaded)
    except Exception as e:
        write_crash_log(f"Config load failed: {e}")
    return default


def save_config(config: Dict) -> None:
    try:
        with CONFIG_PATH.open("w", encoding="utf-8") as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
    except Exception as e:
        write_crash_log(f"Config save failed: {e}")


def natural_sort_key(value: str):
    value = unicodedata.normalize("NFC", value)
    return [int(x) if x.isdigit() else x.lower() for x in re.split(r"(\d+)", value.replace("\\", "/"))]


def normalized_name(value: str) -> str:
    return unicodedata.normalize("NFC", value)


def is_image_path(path: str) -> bool:
    return Path(path).suffix.lower() in IMAGE_EXTS


def is_pdf_path(path: str) -> bool:
    return Path(path).suffix.lower() in PDF_EXTS


def is_zip_path(path: str) -> bool:
    return Path(path).suffix.lower() in ZIP_EXTS


def sniff_supported_kind(data: bytes) -> Optional[str]:
    head = data[:64]
    if head.startswith(b"%PDF"):
        return "pdf"
    if head.startswith(b"\xff\xd8\xff"):
        return "image"
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image"
    if head[:6] in (b"GIF87a", b"GIF89a"):
        return "image"
    if head.startswith(b"BM"):
        return "image"
    if head.startswith((b"II*\x00", b"MM\x00*")):
        return "image"
    if head.startswith(b"RIFF") and head[8:12] == b"WEBP":
        return "image"
    if len(head) >= 12 and head[4:8] == b"ftyp":
        brand_data = head[8:64]
        for brand in (b"heic", b"heix", b"hevc", b"hevx", b"mif1", b"msf1", b"avif", b"avis"):
            if brand in brand_data:
                return "image"
    return None


def kind_from_extension_or_bytes(name: str, data: Optional[bytes] = None) -> Optional[str]:
    ext = Path(name).suffix.lower()
    if ext in IMAGE_EXTS:
        return "image"
    if ext in PDF_EXTS:
        return "pdf"
    if data:
        return sniff_supported_kind(data)
    return None


def sniff_file_kind(path: str) -> Optional[str]:
    try:
        with open(path, "rb") as f:
            return sniff_supported_kind(f.read(64))
    except Exception as e:
        write_crash_log(f"File sniff failed: {path}\n{e}")
        return None


def sniff_zip_entry_kind(zf: zipfile.ZipFile, info: zipfile.ZipInfo) -> Optional[str]:
    try:
        with zf.open(info, "r") as f:
            return sniff_supported_kind(f.read(64))
    except Exception as e:
        write_crash_log(f"ZIP entry sniff failed: {info.filename}\n{e}")
        return None


def safe_display_name(name: str, page_index: Optional[int] = None) -> str:
    base = normalized_name(name.replace("\\", "/").split("/")[-1])
    if page_index is not None:
        return f"{base} [{page_index + 1}]"
    return base


def open_safe_zip(zip_path: str) -> zipfile.ZipFile:
    zf = zipfile.ZipFile(zip_path, "r")
    new_name_to_info = {}
    for zinfo in zf.filelist:
        try:
            if zinfo.flag_bits & 0x800 == 0:
                zinfo.filename = zinfo.filename.encode("cp437").decode("cp949")
        except Exception:
            pass
        new_name_to_info[zinfo.filename] = zinfo
    zf.NameToInfo = new_name_to_info
    return zf


def qimage_formats():
    rgb = getattr(QImage, "Format_RGB888", None)
    rgba = getattr(QImage, "Format_RGBA8888", None)
    if rgb is None:
        rgb = QImage.Format.Format_RGB888
    if rgba is None:
        rgba = QImage.Format.Format_RGBA8888
    return rgb, rgba


def pil_to_qimage(img) -> QImage:
    if img.mode not in ("RGB", "RGBA"):
        if "A" in img.getbands():
            img = img.convert("RGBA")
        else:
            img = img.convert("RGB")

    fmt_rgb, fmt_rgba = qimage_formats()
    if img.mode == "RGBA":
        data = img.tobytes("raw", "RGBA")
        qimg = QImage(data, img.width, img.height, img.width * 4, fmt_rgba)
    else:
        data = img.tobytes("raw", "RGB")
        qimg = QImage(data, img.width, img.height, img.width * 3, fmt_rgb)
    return qimg.copy()


def fitz_pixmap_to_qimage(pix) -> QImage:
    fmt_rgb, fmt_rgba = qimage_formats()
    if pix.alpha:
        fmt = fmt_rgba
        stride = pix.width * 4
    else:
        fmt = fmt_rgb
        stride = pix.width * 3
    return QImage(pix.samples, pix.width, pix.height, stride, fmt).copy()


def pil_lanczos_filter():
    resampling = getattr(PILImage, "Resampling", None)
    return getattr(resampling, "LANCZOS", getattr(PILImage, "LANCZOS", 1))


def limit_pil_image_size(img, max_pixels: int = MAX_DISPLAY_PIXELS):
    pixels = img.width * img.height
    if pixels <= max_pixels:
        return img
    ratio = math.sqrt(max_pixels / max(1, pixels))
    new_size = (max(1, int(img.width * ratio)), max(1, int(img.height * ratio)))
    img = img.copy()
    img.thumbnail(new_size, pil_lanczos_filter())
    return img


def make_error_qimage(text: str, size: QSize = QSize(900, 700)) -> QImage:
    qimg = QImage(size, QImage.Format.Format_RGB32)
    qimg.fill(QColor("#202020"))
    painter = QPainter(qimg)
    painter.setPen(QColor("#ff6b6b"))
    painter.drawText(qimg.rect().adjusted(24, 24, -24, -24), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop, text)
    painter.end()
    return qimg


def _metadata_value_to_text(value) -> str:
    if isinstance(value, bytes):
        try:
            decoded = value.decode("utf-8", errors="replace").strip("\x00")
            if decoded:
                return decoded
        except Exception:
            pass
        return value.hex(" ", 1)
    if isinstance(value, tuple):
        return ", ".join(_metadata_value_to_text(v) for v in value)
    return str(value)


def _ratio_to_float(value: Any) -> Optional[float]:
    try:
        if hasattr(value, "numerator") and hasattr(value, "denominator"):
            if value.denominator == 0:
                return None
            return float(value.numerator) / float(value.denominator)
        if isinstance(value, tuple) and len(value) == 2:
            if value[1] == 0:
                return None
            return float(value[0]) / float(value[1])
        return float(cast(Any, value))
    except Exception:
        return None


def _gps_coord_to_decimal(values: Any, ref: Any) -> Optional[float]:
    try:
        degrees = _ratio_to_float(values[0])
        minutes = _ratio_to_float(values[1])
        seconds = _ratio_to_float(values[2])
        if degrees is None or minutes is None or seconds is None:
            return None
        decimal = degrees + minutes / 60.0 + seconds / 3600.0
        if str(ref).upper() in ("S", "W"):
            decimal = -decimal
        return decimal
    except Exception:
        return None


def _format_file_size(size: int) -> str:
    value = float(max(0, size))
    for unit in ("B", "KB", "MB", "GB"):
        if value < 1024.0 or unit == "GB":
            if unit == "B":
                return f"{int(value)}B"
            return f"{value:.1f}{unit}"
        value /= 1024.0
    return f"{value:.1f}GB"


def _format_decimal_degrees(value: float, positive: str, negative: str) -> str:
    direction = positive if value >= 0 else negative
    value = abs(value)
    degrees = int(value)
    minutes_float = (value - degrees) * 60.0
    minutes = int(minutes_float)
    seconds = (minutes_float - minutes) * 60.0
    return f"{direction} {degrees}도 {minutes}'{seconds:.2f}\""


def _exif_get(exif, *names):
    for tag_id, value in exif.items():
        tag_name = PILExifTags.TAGS.get(tag_id, str(tag_id))
        if tag_name in names:
            return value
    return None


def _format_exif_number(value, suffix: str = "", decimals: int = 1) -> str:
    number = _ratio_to_float(value)
    if number is None:
        return ""
    return f"{number:.{decimals}f}{suffix}"


def _format_shutter(value) -> str:
    seconds = _ratio_to_float(value)
    if seconds is None:
        return ""
    if 0 < seconds < 1:
        return f"1/{round(1 / seconds)}"
    return f"{seconds:.2f}s"


def _format_aperture(value) -> str:
    number = _ratio_to_float(value)
    if number is None:
        return ""
    return f"f/{number:.2f}".rstrip("0").rstrip(".")


def extract_image_metadata(model: DocumentModel, index: int) -> Tuple[str, Optional[Tuple[float, float]]]:
    if not HAS_PIL or ExifTags is None:
        return "Pillow EXIF support is not available.", None
    item = model.page(index)
    if item.kind != "image":
        return "현재 페이지는 이미지가 아니어서 EXIF 정보를 표시할 수 없습니다.", None

    try:
        if item.source_type == "zip":
            img = PILImage.open(io.BytesIO(model.read_bytes(item)))
        else:
            img = PILImage.open(item.path)
    except Exception as e:
        return f"이미지 메타데이터를 읽을 수 없습니다.\n\n{e}", None

    gps_decimal = None
    try:
        exif = img.getexif()
        path_for_stat = Path(item.path) if item.source_type == "file" else None
        modified = ""
        if path_for_stat is not None:
            try:
                modified = QDateTime.fromSecsSinceEpoch(int(path_for_stat.stat().st_mtime)).toString("yyyy/MM/dd HH:mm:ss")
            except Exception:
                modified = ""

        info = getattr(img, "info", {}) or {}
        profile_bits = []
        if "mp" in info or "mpoffset" in info:
            profile_bits.append("MPO")
        profile_bits.append(getattr(img, "mode", "") or "Unknown")
        if "icc_profile" in info:
            profile_bits.append("ICC profile")

        lines = [
            f"파일 이름: {item.display_name} [{index + 1}/{len(model)}]",
            f"파일 크기: {_format_file_size(item.file_size)}" if item.file_size else "파일 크기: 알 수 없음",
        ]
        if modified:
            lines.append(f"수정한 날짜: {modified}")
        lines.append(f"이미지 정보: {getattr(img, 'width', 0)}x{getattr(img, 'height', 0)} ({', '.join(profile_bits)})")

        if exif:
            make = _metadata_value_to_text(_exif_get(exif, "Make") or "").strip()
            model_name = _metadata_value_to_text(_exif_get(exif, "Model") or "").strip()
            software = _metadata_value_to_text(_exif_get(exif, "Software") or "").strip()
            taken = _metadata_value_to_text(_exif_get(exif, "DateTimeOriginal", "DateTimeDigitized", "DateTime") or "").strip()
            focal = _format_exif_number(_exif_get(exif, "FocalLength"), "mm")
            focal35 = _exif_get(exif, "FocalLengthIn35mmFilm")
            exposure = _format_shutter(_exif_get(exif, "ExposureTime"))
            aperture = _format_aperture(_exif_get(exif, "FNumber"))
            iso = _metadata_value_to_text(_exif_get(exif, "ISOSpeedRatings", "PhotographicSensitivity") or "").strip()
            metering = _metadata_value_to_text(_exif_get(exif, "MeteringMode") or "").strip()
            flash = _metadata_value_to_text(_exif_get(exif, "Flash") or "").strip()

            if make or model_name or software or taken or focal or exposure or aperture or iso or metering or flash:
                lines.append("")
            if make or model_name:
                lines.append(f"제조사 / 모델: {' '.join(x for x in (make, model_name) if x)}")
            if software:
                lines.append(f"소프트웨어: {software}")
            if taken:
                lines.append(f"촬영 시간: {taken.replace(':', '/', 2)}")
            if focal:
                if focal35:
                    lines.append(f"초점 거리: {focal} (35mm 환산: {focal35}mm)")
                else:
                    lines.append(f"초점 거리: {focal}")
            if exposure:
                lines.append(f"노출 시간: {exposure}")
            if aperture:
                lines.append(f"조리개 값: {aperture}")
            if iso:
                lines.append(f"ISO 감도: {iso}")
            if metering:
                lines.append(f"측광 방식: {metering}")
            if flash:
                lines.append(f"플래시: {flash}")

            gps_ifd = {}
            try:
                gps_ifd = exif.get_ifd(34853)
            except Exception:
                gps_raw = exif.get(34853)
                if isinstance(gps_raw, dict):
                    gps_ifd = gps_raw

            if gps_ifd:
                gps_named = {}
                for gps_id, value in gps_ifd.items():
                    gps_name = PILExifTags.GPSTAGS.get(gps_id, str(gps_id))
                    gps_named[gps_name] = value
                lat = _gps_coord_to_decimal(gps_named.get("GPSLatitude"), gps_named.get("GPSLatitudeRef"))
                lon = _gps_coord_to_decimal(gps_named.get("GPSLongitude"), gps_named.get("GPSLongitudeRef"))
                if lat is not None and lon is not None:
                    gps_decimal = (lat, lon)
                    altitude_text = ""
                    altitude = _ratio_to_float(gps_named.get("GPSAltitude"))
                    if altitude is not None:
                        altitude_text = f", {altitude:.2f}m"
                    lines.append(f"GPS 정보: {_format_decimal_degrees(lat, 'N', 'S')}, {_format_decimal_degrees(lon, 'E', 'W')}{altitude_text}")
        else:
            lines.append("")
            lines.append("EXIF 촬영 정보가 없습니다.")
    finally:
        try:
            img.close()
        except Exception:
            pass

    return "\n".join(lines), gps_decimal


def combine_images_side_by_side(left: QImage, right: Optional[QImage]) -> QImage:
    if right is None or right.isNull():
        return left
    gap = 18
    height = max(left.height(), right.height())
    width = left.width() + right.width() + gap
    combined = QImage(width, height, QImage.Format.Format_RGB32)
    combined.fill(QColor("#111111"))
    painter = QPainter(combined)
    painter.drawImage(0, (height - left.height()) // 2, left)
    painter.fillRect(left.width(), 0, gap, height, QColor("#090909"))
    painter.drawImage(left.width() + gap, (height - right.height()) // 2, right)
    painter.end()
    return combined


@dataclass(frozen=True)
class PageItem:
    kind: str                 # image | pdf
    source_type: str          # file | zip
    path: str                 # real file path, or zip file path
    display_name: str
    page_index: int = 0
    entry_name: Optional[str] = None
    file_size: int = 0

    @property
    def origin_key(self) -> str:
        if self.source_type == "zip":
            return f"{self.path}::{self.entry_name or ''}"
        return self.path


class DocumentModel:
    def __init__(self, root_path: str, title: str, pages: Optional[List[PageItem]] = None):
        self.root_path = os.path.abspath(root_path)
        self.title = title
        self.pages: List[PageItem] = pages or []
        self.session_id = os.urandom(8).hex()
        self._zip_handle: Optional[zipfile.ZipFile] = None
        self._zip_path: Optional[str] = None

    def close(self) -> None:
        try:
            if self._zip_handle is not None:
                self._zip_handle.close()
        except Exception:
            pass
        self._zip_handle = None

    def __len__(self) -> int:
        return len(self.pages)

    def page(self, index: int) -> PageItem:
        return self.pages[index]

    def set_zip_handle(self, zip_path: str, zf: zipfile.ZipFile) -> None:
        self._zip_path = os.path.abspath(zip_path)
        self._zip_handle = zf

    def read_bytes(self, item: PageItem) -> bytes:
        if item.source_type == "zip":
            with open_safe_zip(item.path) as zf:
                return zf.read(item.entry_name or "")
        with open(item.path, "rb") as f:
            return f.read()

    def _load_pil_image(self, item: PageItem):
        if not HAS_PIL:
            raise RuntimeError("Pillow가 설치되어 있지 않습니다.")
        if item.source_type == "zip":
            data = self.read_bytes(item)
            img = PILImage.open(io.BytesIO(data))
        else:
            img = PILImage.open(item.path)
        img.load()
        img = PILImageOps.exif_transpose(img)
        return img

    def render_image(self, index: int) -> QImage:
        item = self.page(index)
        try:
            if item.kind == "image":
                img = self._load_pil_image(item)
                img = limit_pil_image_size(img)
                qimg = pil_to_qimage(img)
                try:
                    img.close()
                except Exception:
                    pass
                return qimg

            if item.kind == "pdf":
                if not HAS_FITZ:
                    raise RuntimeError("PyMuPDF가 설치되어 있지 않아 PDF를 열 수 없습니다.")
                if item.source_type == "zip":
                    data = self.read_bytes(item)
                    doc = Fitz.open(stream=data, filetype="pdf")
                else:
                    doc = Fitz.open(item.path)
                try:
                    page = doc.load_page(item.page_index)
                    matrix = Fitz.Matrix(PDF_DISPLAY_SCALE, PDF_DISPLAY_SCALE)
                    pix = page.get_pixmap(matrix=matrix, alpha=False)
                    return fitz_pixmap_to_qimage(pix)
                finally:
                    doc.close()

            raise RuntimeError(f"지원하지 않는 페이지 형식: {item.kind}")
        except Exception as e:
            write_crash_log(f"Render failed: {item}\n{traceback.format_exc()}")
            return make_error_qimage(f"열 수 없습니다\n\n{item.display_name}\n\n{e}")

    def render_thumbnail(self, index: int, target_size: QSize = THUMB_SIZE) -> QImage:
        item = self.page(index)
        try:
            if item.kind == "image":
                img = self._load_pil_image(item)
                img.thumbnail((target_size.width(), target_size.height()), pil_lanczos_filter())
                qimg = pil_to_qimage(img)
                try:
                    img.close()
                except Exception:
                    pass
                return qimg

            if item.kind == "pdf":
                if not HAS_FITZ:
                    raise RuntimeError("PyMuPDF가 없습니다.")
                if item.source_type == "zip":
                    data = self.read_bytes(item)
                    doc = Fitz.open(stream=data, filetype="pdf")
                else:
                    doc = Fitz.open(item.path)
                try:
                    page = doc.load_page(item.page_index)
                    rect = page.rect
                    scale = min(
                        max(0.1, PDF_THUMB_MAX_EDGE / max(1.0, rect.width)),
                        max(0.1, PDF_THUMB_MAX_EDGE / max(1.0, rect.height)),
                    )
                    pix = page.get_pixmap(matrix=Fitz.Matrix(scale, scale), alpha=False)
                    qimg = fitz_pixmap_to_qimage(pix)
                    return qimg.scaled(target_size, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                finally:
                    doc.close()

            raise RuntimeError("지원하지 않는 썸네일 형식")
        except Exception as e:
            return make_error_qimage(str(e), QSize(target_size.width(), target_size.height()))


def count_pdf_pages_from_file(path: str) -> int:
    if not HAS_FITZ:
        return 0
    doc = Fitz.open(path)
    try:
        return doc.page_count
    finally:
        doc.close()


def count_pdf_pages_from_bytes(data: bytes) -> int:
    if not HAS_FITZ:
        return 0
    doc = Fitz.open(stream=data, filetype="pdf")
    try:
        return doc.page_count
    finally:
        doc.close()


def build_model_from_pdf(path: str) -> Tuple[DocumentModel, int]:
    page_count = count_pdf_pages_from_file(path)
    pages = [
        PageItem(
            kind="pdf",
            source_type="file",
            path=os.path.abspath(path),
            display_name=safe_display_name(path, i),
            page_index=i,
        )
        for i in range(page_count)
    ]
    title = normalized_name(Path(path).name)
    return DocumentModel(path, title, pages), 0


def build_model_from_folder(folder_path: str, target_file: Optional[str] = None) -> Tuple[DocumentModel, int]:
    folder = Path(folder_path)
    pages: List[PageItem] = []
    initial_index = 0
    target_abs = os.path.abspath(target_file) if target_file else ""

    candidates = []
    for p in folder.iterdir():
        if not p.is_file():
            continue
        kind = kind_from_extension_or_bytes(p.name)
        if kind is None and not p.suffix:
            kind = sniff_file_kind(str(p))
        if kind in ("image", "pdf"):
            candidates.append((p, kind))
    candidates.sort(key=lambda item: natural_sort_key(item[0].name))

    for p, kind in candidates:
        abs_path = os.path.abspath(str(p))
        if kind == "image":
            if abs_path == target_abs:
                initial_index = len(pages)
            pages.append(
                PageItem(
                    kind="image",
                    source_type="file",
                    path=abs_path,
                    display_name=normalized_name(p.name),
                    file_size=p.stat().st_size if p.exists() else 0,
                )
            )
        elif kind == "pdf":
            try:
                page_count = count_pdf_pages_from_file(abs_path)
            except Exception as e:
                write_crash_log(f"PDF page count failed: {abs_path}\n{e}")
                page_count = 0
            for page_idx in range(page_count):
                if abs_path == target_abs and page_idx == 0:
                    initial_index = len(pages)
                pages.append(
                    PageItem(
                        kind="pdf",
                        source_type="file",
                        path=abs_path,
                        display_name=safe_display_name(p.name, page_idx),
                        page_index=page_idx,
                        file_size=p.stat().st_size if p.exists() else 0,
                    )
                )

    return DocumentModel(str(folder), normalized_name(folder.name or str(folder)), pages), initial_index


def build_model_from_zip(zip_path: str) -> Tuple[DocumentModel, int]:
    abs_zip = os.path.abspath(zip_path)
    zf = open_safe_zip(abs_zip)
    pages: List[PageItem] = []

    infos = []
    for info in zf.infolist():
        name = info.filename.replace("\\", "/")
        if getattr(info, "is_dir", lambda: name.endswith("/"))():
            continue
        if name.startswith("__MACOSX/") or "/__MACOSX/" in name:
            continue
        base = name.split("/")[-1]
        if not base or base.startswith("."):
            continue
        kind = kind_from_extension_or_bytes(base)
        if kind is None:
            kind = sniff_zip_entry_kind(zf, info)
        if kind in ("image", "pdf"):
            infos.append((info, kind))

    infos.sort(key=lambda item: natural_sort_key(item[0].filename))

    for info, kind in infos:
        name = info.filename.replace("\\", "/")
        base = normalized_name(name.split("/")[-1])
        if kind == "image":
            pages.append(
                PageItem(
                    kind="image",
                    source_type="zip",
                    path=abs_zip,
                    entry_name=name,
                    display_name=base,
                    file_size=info.file_size,
                )
            )
        elif kind == "pdf":
            try:
                data = zf.read(name)
                page_count = count_pdf_pages_from_bytes(data)
            except Exception as e:
                write_crash_log(f"ZIP PDF page count failed: {abs_zip}::{name}\n{e}")
                page_count = 0
            for page_idx in range(page_count):
                pages.append(
                    PageItem(
                        kind="pdf",
                        source_type="zip",
                        path=abs_zip,
                        entry_name=name,
                        display_name=safe_display_name(base, page_idx),
                        page_index=page_idx,
                        file_size=info.file_size,
                    )
                )

    zf.close()
    return DocumentModel(abs_zip, normalized_name(Path(zip_path).name), pages), 0


def build_model_from_path(path: str) -> Tuple[DocumentModel, int]:
    path = os.path.abspath(path)
    if os.path.isdir(path):
        return build_model_from_folder(path)

    ext = Path(path).suffix.lower()
    detected_kind = kind_from_extension_or_bytes(path)
    if detected_kind is None:
        detected_kind = sniff_file_kind(path)

    if detected_kind == "image":
        return build_model_from_folder(os.path.dirname(path), target_file=path)
    if detected_kind == "pdf":
        return build_model_from_pdf(path)
    if ext in ZIP_EXTS:
        return build_model_from_zip(path)
    raise RuntimeError(f"지원하지 않는 파일 형식입니다: {ext or path}")


class ThumbnailSignals(QObject):
    finished = Signal(str, int, QImage, str)


class RenderSignals(QObject):
    finished = Signal(str, int, QImage, str)


class RenderWorker(QRunnable):
    def __init__(self, model: DocumentModel, index: int):
        super().__init__()
        self.model = model
        self.index = index
        self.signals = RenderSignals()

    @Slot()
    def run(self):
        error = ""
        try:
            qimg = self.model.render_image(self.index)
        except Exception as e:
            qimg = make_error_qimage(str(e))
            error = str(e)
        self.signals.finished.emit(self.model.session_id, self.index, qimg, error)


class ThumbnailWorker(QRunnable):
    def __init__(self, model: DocumentModel, index: int, size: QSize):
        super().__init__()
        self.model = model
        self.index = index
        self.size = size
        self.signals = ThumbnailSignals()

    @Slot()
    def run(self):
        error = ""
        try:
            qimg = self.model.render_thumbnail(self.index, self.size)
        except Exception as e:
            qimg = make_error_qimage(str(e), self.size)
            error = str(e)
        self.signals.finished.emit(self.model.session_id, self.index, qimg, error)


class ImageCanvas(QGraphicsView):
    nextRequested = Signal()
    prevRequested = Signal()
    zoomInRequested = Signal()
    zoomOutRequested = Signal()
    fitRequested = Signal()
    actualSizeRequested = Signal()
    toggleFullscreenRequested = Signal()
    contextMenuRequested = Signal(QPoint)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.touch_mode = False
        self._touch_start_pos = None
        self._touch_last_pos = None
        self._touch_total_delta = None
        self._touch_last_pinch_dist = 0.0
        self._touch_was_pinch = False

        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setBackgroundBrush(QColor("#111111"))
        self.setRenderHints(QPainter.RenderHint.SmoothPixmapTransform | QPainter.RenderHint.Antialiasing)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        self.setDragMode(QGraphicsView.DragMode.NoDrag)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        self._scene: QGraphicsScene = QGraphicsScene(self)
        self.setScene(self._scene)
        self.pixmap_item: Optional[QGraphicsPixmapItem] = None
        self.message_item: Optional[QGraphicsTextItem] = None
        self.fit_to_window = True
        self.fit_mode = "window"
        self.zoom_factor = 1.0
        self._wheel_accum = 0
        self._dragging = False
        self._right_press_pos = None
        self._slide_anim: Optional[QVariantAnimation] = None

        self.show_message("파일을 열거나 이 창으로 드래그하세요")

    def set_touch_mode(self, enabled: bool) -> None:
        self.touch_mode = enabled
        self.setAttribute(Qt.WidgetAttribute.WA_AcceptTouchEvents, enabled)
        self.viewport().setAttribute(Qt.WidgetAttribute.WA_AcceptTouchEvents, enabled)
        self.setMouseTracking(enabled)
        self.viewport().setMouseTracking(enabled)

    def _touch_points(self, event):
        if hasattr(event, "points"):
            return list(event.points())
        if hasattr(event, "touchPoints"):
            return list(event.touchPoints())
        return []

    def _touch_point_pos(self, point):
        if hasattr(point, "position"):
            return point.position()
        if hasattr(point, "pos"):
            return point.pos()
        return None

    def _touch_distance(self, points) -> float:
        if len(points) < 2:
            return 0.0
        p1 = self._touch_point_pos(points[0])
        p2 = self._touch_point_pos(points[1])
        if p1 is None or p2 is None:
            return 0.0
        return math.hypot(p2.x() - p1.x(), p2.y() - p1.y())

    def _pan_by_touch_delta(self, dx: float, dy: float) -> None:
        hbar = self.horizontalScrollBar()
        vbar = self.verticalScrollBar()
        hbar.setValue(hbar.value() - int(dx))
        vbar.setValue(vbar.value() - int(dy))

    def _reset_touch_state(self) -> None:
        self._touch_start_pos = None
        self._touch_last_pos = None
        self._touch_total_delta = None
        self._touch_last_pinch_dist = 0.0
        self._touch_was_pinch = False

    def _handle_touch_event(self, event) -> bool:
        points = self._touch_points(event)
        event_type = event.type()

        if event_type in (QEvent.Type.TouchEnd, QEvent.Type.TouchCancel):
            if (
                not self._touch_was_pinch
                and self._touch_total_delta is not None
                and (self.fit_to_window or self.zoom_factor <= 1.05)
            ):
                dx = self._touch_total_delta.x()
                dy = self._touch_total_delta.y()
                if abs(dx) >= 90 and abs(dx) > abs(dy) * 1.35:
                    if dx < 0:
                        self.nextRequested.emit()
                    else:
                        self.prevRequested.emit()
            self._reset_touch_state()
            event.accept()
            return True

        if len(points) >= 2:
            distance = self._touch_distance(points)
            if distance > 0:
                if self._touch_last_pinch_dist > 0:
                    ratio = max(0.7, min(1.3, distance / self._touch_last_pinch_dist))
                    if abs(ratio - 1.0) > 0.015:
                        self.apply_zoom(ratio)
                self._touch_last_pinch_dist = distance
                self._touch_was_pinch = True
            event.accept()
            return True

        if len(points) == 1:
            pos = self._touch_point_pos(points[0])
            if pos is None:
                return False
            if self._touch_start_pos is None or event_type == QEvent.Type.TouchBegin:
                self._touch_start_pos = pos
                self._touch_last_pos = pos
                self._touch_total_delta = pos - pos
                self._touch_was_pinch = False
                event.accept()
                return True

            if self._touch_last_pos is not None:
                delta = pos - self._touch_last_pos
                self._touch_total_delta = pos - self._touch_start_pos
                if self.pixmap_item is not None:
                    self._pan_by_touch_delta(delta.x(), delta.y())
            self._touch_last_pos = pos
            event.accept()
            return True

        return False

    def viewportEvent(self, event):
        if self.touch_mode and event.type() in (
            QEvent.Type.TouchBegin,
            QEvent.Type.TouchUpdate,
            QEvent.Type.TouchEnd,
            QEvent.Type.TouchCancel,
        ):
            return self._handle_touch_event(event)
        return super().viewportEvent(event)

    def show_message(self, text: str) -> None:
        self._scene.clear()
        self.pixmap_item = None
        message_item = self._scene.addText(text)
        self.message_item = message_item
        message_item.setDefaultTextColor(QColor("#d0d0d0"))
        self.center_message()

    def center_message(self) -> None:
        if not self.message_item:
            return
        rect = self.viewport().rect()
        self._scene.setSceneRect(0, 0, rect.width(), rect.height())
        br = self.message_item.boundingRect()
        self.message_item.setPos((rect.width() - br.width()) / 2, (rect.height() - br.height()) / 2)

    def set_image(self, qimg: QImage) -> None:
        if self._slide_anim is not None:
            self._slide_anim.stop()
            self._slide_anim = None
        pixmap = QPixmap.fromImage(qimg)
        self._scene.clear()
        self.message_item = None
        pixmap_item = self._scene.addPixmap(pixmap)
        self.pixmap_item = pixmap_item
        pixmap_item.setTransformationMode(Qt.TransformationMode.SmoothTransformation)
        self._scene.setSceneRect(pixmap_item.boundingRect())
        if self.fit_mode == "window":
            self.apply_fit()
        elif self.fit_mode == "width":
            self.apply_fit_width()
        elif self.fit_mode == "height":
            self.apply_fit_height()
        else:
            self.apply_zoom(self.zoom_factor, reset=True)

    def _fit_qimage_to_viewport_pixmap(self, qimg: QImage) -> QPixmap:
        viewport_size = self.viewport().size()
        width = max(1, viewport_size.width())
        height = max(1, viewport_size.height())
        frame = QPixmap(width, height)
        frame.fill(QColor("#111111"))
        if qimg.isNull():
            return frame

        scaled = qimg.scaled(
            QSize(width, height),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        painter = QPainter(frame)
        x = (width - scaled.width()) // 2
        y = (height - scaled.height()) // 2
        painter.drawImage(x, y, scaled)
        painter.end()
        return frame

    def slide_to_image(self, qimg: QImage, direction: int) -> None:
        if self.pixmap_item is None or self.viewport().width() <= 1 or self.viewport().height() <= 1:
            self.set_image(qimg)
            return

        if self._slide_anim is not None:
            self._slide_anim.stop()
            self._slide_anim = None

        direction = 1 if direction >= 0 else -1
        width = max(1, self.viewport().width())
        height = max(1, self.viewport().height())
        old_frame = self.viewport().grab()
        new_frame = self._fit_qimage_to_viewport_pixmap(qimg)
        final_fit = self.fit_to_window
        final_fit_mode = self.fit_mode
        final_zoom = self.zoom_factor

        self._scene.clear()
        self.message_item = None
        self.pixmap_item = None
        self.resetTransform()
        self._scene.setSceneRect(0, 0, width, height)
        old_item = self._scene.addPixmap(old_frame)
        new_item = self._scene.addPixmap(new_frame)
        old_item.setTransformationMode(Qt.TransformationMode.SmoothTransformation)
        new_item.setTransformationMode(Qt.TransformationMode.SmoothTransformation)
        old_item.setPos(0, 0)
        new_item.setPos(width * direction, 0)

        anim = QVariantAnimation(self)
        anim.setStartValue(0.0)
        anim.setEndValue(1.0)
        anim.setDuration(190)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._slide_anim = anim

        def update(value):
            progress = float(value)
            old_item.setPos(-width * progress * direction, 0)
            new_item.setPos(width * direction * (1.0 - progress), 0)

        def finish():
            self._slide_anim = None
            self.fit_to_window = final_fit
            self.fit_mode = final_fit_mode
            self.zoom_factor = final_zoom
            self.set_image(qimg)

        anim.valueChanged.connect(update)
        anim.finished.connect(finish)
        anim.start()

    def apply_fit(self) -> None:
        self.fit_to_window = True
        self.fit_mode = "window"
        self.zoom_factor = 1.0
        self.resetTransform()
        if self.pixmap_item is not None:
            rect = self.pixmap_item.boundingRect()
            if rect.width() > 0 and rect.height() > 0:
                self.fitInView(rect, Qt.AspectRatioMode.KeepAspectRatio)

    def apply_fit_width(self) -> None:
        self.fit_to_window = True
        self.fit_mode = "width"
        self.zoom_factor = 1.0
        self.resetTransform()
        if self.pixmap_item is not None:
            rect = self.pixmap_item.boundingRect()
            if rect.width() > 0:
                scale = max(0.001, self.viewport().width() / rect.width())
                self.scale(scale, scale)

    def apply_fit_height(self) -> None:
        self.fit_to_window = True
        self.fit_mode = "height"
        self.zoom_factor = 1.0
        self.resetTransform()
        if self.pixmap_item is not None:
            rect = self.pixmap_item.boundingRect()
            if rect.height() > 0:
                scale = max(0.001, self.viewport().height() / rect.height())
                self.scale(scale, scale)

    def apply_actual_size(self) -> None:
        self.fit_to_window = False
        self.fit_mode = "actual"
        self.zoom_factor = 1.0
        self.resetTransform()

    def reset_to_fit_mode(self) -> None:
        self.fit_to_window = True
        self.fit_mode = "window"
        self.zoom_factor = 1.0
        self.resetTransform()

    def apply_zoom(self, factor: float, reset: bool = False) -> None:
        if self.pixmap_item is None:
            return
        self.fit_to_window = False
        self.fit_mode = "zoom"
        if reset:
            self.resetTransform()
            self.scale(factor, factor)
            self.zoom_factor = factor
        else:
            new_zoom = max(0.05, min(12.0, self.zoom_factor * factor))
            factor = new_zoom / max(0.001, self.zoom_factor)
            self.scale(factor, factor)
            self.zoom_factor = new_zoom

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.pixmap_item is not None and self.fit_to_window:
            if self.fit_mode == "width":
                QTimer.singleShot(0, self.apply_fit_width)
            elif self.fit_mode == "height":
                QTimer.singleShot(0, self.apply_fit_height)
            else:
                QTimer.singleShot(0, self.apply_fit)
        else:
            self.center_message()

    def wheelEvent(self, event):
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            if event.angleDelta().y() > 0:
                self.zoomInRequested.emit()
            else:
                self.zoomOutRequested.emit()
            event.accept()
            return

        delta = event.angleDelta().y()
        if delta == 0:
            delta = -event.pixelDelta().y()
        self._wheel_accum += delta
        if abs(self._wheel_accum) >= 120:
            if self._wheel_accum < 0:
                self.nextRequested.emit()
            else:
                self.prevRequested.emit()
            self._wheel_accum = 0
        event.accept()

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.toggleFullscreenRequested.emit()
            event.accept()
            return
        super().mouseDoubleClickEvent(event)

    def mousePressEvent(self, event):
        if event.button() in (Qt.MouseButton.MiddleButton, Qt.MouseButton.RightButton):
            if event.button() == Qt.MouseButton.RightButton:
                self._right_press_pos = event.position().toPoint()
            self._dragging = True
            self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
            fake = event
            super().mousePressEvent(fake)
            return
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        super().mouseReleaseEvent(event)
        if self._dragging and event.button() in (Qt.MouseButton.MiddleButton, Qt.MouseButton.RightButton):
            self._dragging = False
            self.setDragMode(QGraphicsView.DragMode.NoDrag)
            if event.button() == Qt.MouseButton.RightButton and self._right_press_pos is not None:
                release_pos = event.position().toPoint()
                if (release_pos - self._right_press_pos).manhattanLength() <= 6:
                    self.contextMenuRequested.emit(event.globalPosition().toPoint())
            self._right_press_pos = None


class NavigationBar(QFrame):
    pinToggled = Signal(bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("NavigationBar")
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setMouseTracking(True)
        self.setFixedHeight(64)
        self.labels = {
            "doc_empty": "No Doc",
            "open": "Open",
            "folder": "Folder",
            "pin": "Pin",
            "auto": "Auto",
            "list": "List",
            "fit": "Fit",
            "fullscreen": "Full",
            "window": "Window",
        }

        self.title_label = QLabel(self.labels["doc_empty"])
        self.title_label.setObjectName("NavTitle")
        self.title_label.setFixedWidth(118)

        self.page_label = QLabel("0 / 0")
        self.page_label.setObjectName("NavPage")
        self.page_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.page_label.setFixedWidth(86)

        self.open_button = self._button(self.labels["open"], 48)
        self.folder_button = self._button(self.labels["folder"], 48)
        self.pin_button = self._button(self.labels["pin"], 42)
        self.pin_button.setCheckable(True)
        self.thumb_button = self._button(self.labels["list"], 48)
        self.thumb_button.setCheckable(True)
        self.first_button = self._button("<<", 38)
        self.prev_button = self._button("<", 38)
        self.next_button = self._button(">", 38)
        self.last_button = self._button(">>", 38)
        self.zoom_out_button = self._button("-", 34)
        self.zoom_in_button = self._button("+", 34)
        self.fit_button = self._button(self.labels["fit"], 48)
        self.actual_button = self._button("100", 44)
        self.fullscreen_button = self._button(self.labels["fullscreen"], 54)

        self.document_buttons = [
            self.thumb_button,
            self.first_button,
            self.prev_button,
            self.next_button,
            self.last_button,
            self.zoom_out_button,
            self.zoom_in_button,
            self.fit_button,
            self.actual_button,
        ]

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(6)
        layout.addWidget(self.open_button)
        layout.addWidget(self.pin_button)
        layout.addWidget(self.prev_button)
        layout.addWidget(self.page_label)
        layout.addWidget(self.next_button)
        layout.addSpacing(4)
        layout.addWidget(self.thumb_button)
        layout.addWidget(self.zoom_out_button)
        layout.addWidget(self.zoom_in_button)
        layout.addWidget(self.fit_button)
        layout.addWidget(self.fullscreen_button)

        for hidden_widget in (
            self.folder_button,
            self.title_label,
            self.first_button,
            self.last_button,
            self.actual_button,
        ):
            hidden_widget.hide()

        self.pin_button.toggled.connect(self.pinToggled.emit)
        self.set_empty_state()

    def _button(self, text: str, width: int) -> QPushButton:
        button = QPushButton(text)
        button.setFixedSize(width, 40)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        return button

    def set_language_labels(self, labels: Dict[str, str]) -> None:
        fullscreen_active = self.fullscreen_button.text() == self.labels["window"]
        self.labels.update(labels)
        self.open_button.setText(self.labels["open"])
        self.folder_button.setText(self.labels["folder"])
        self.fit_button.setText(self.labels["fit"])
        self.set_thumbnails_checked(self.thumb_button.isChecked())
        self.set_fullscreen_active(fullscreen_active)
        self.set_pinned(self.pin_button.isChecked())
        if self.title_label.toolTip() == "":
            self.title_label.setText(self.labels["doc_empty"])

    def _short_title(self, title: str) -> str:
        title = title.strip() or self.labels["doc_empty"]
        return title if len(title) <= 13 else title[:12] + "..."

    def set_empty_state(self) -> None:
        self.title_label.setText(self.labels["doc_empty"])
        self.title_label.setToolTip("")
        self.page_label.setText("0 / 0")
        for button in self.document_buttons:
            button.setEnabled(False)
        self.set_thumbnails_checked(False)

    def set_document_state(self, title: str, current: int, total: int) -> None:
        has_doc = total > 0 and current >= 0
        display_title = self._short_title(title)
        self.title_label.setText(display_title)
        self.title_label.setToolTip(title)
        self.page_label.setText(f"{current + 1} / {total}" if has_doc else "0 / 0")

        for button in self.document_buttons:
            button.setEnabled(has_doc)
        self.first_button.setEnabled(has_doc and current > 0)
        self.prev_button.setEnabled(has_doc and current > 0)
        self.next_button.setEnabled(has_doc and current < total - 1)
        self.last_button.setEnabled(has_doc and current < total - 1)

    def set_thumbnails_checked(self, checked: bool) -> None:
        self.thumb_button.setChecked(checked)
        self.thumb_button.setText(self.labels["list"])

    def set_fullscreen_active(self, active: bool) -> None:
        self.fullscreen_button.setText(self.labels["window"] if active else self.labels["fullscreen"])

    def set_pinned(self, pinned: bool) -> None:
        self.pin_button.setChecked(pinned)
        self.pin_button.setText(self.labels["pin"] if pinned else self.labels["auto"])


class WorshipTimerOverlay(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("WorshipTimerOverlay")
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedSize(216, 118)
        self.labels = {
            "start": "Start",
            "stop": "Stop",
            "reset": "Reset",
        }

        self._running = False
        self._elapsed_seconds = 0.0
        self._timer_started_at: Optional[float] = None

        self.clock_label = QLabel("--:--:--")
        self.clock_label.setObjectName("WorshipClock")
        self.clock_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.elapsed_label = QLabel("00:00:00")
        self.elapsed_label.setObjectName("WorshipElapsed")
        self.elapsed_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.toggle_button = QPushButton(self.labels["start"])
        self.toggle_button.setFixedHeight(28)
        self.toggle_button.setMinimumWidth(82)
        self.reset_button = QPushButton(self.labels["reset"])
        self.reset_button.setFixedHeight(28)
        self.reset_button.setMinimumWidth(82)

        button_layout = QHBoxLayout()
        button_layout.setContentsMargins(0, 0, 0, 0)
        button_layout.setSpacing(6)
        button_layout.addWidget(self.toggle_button)
        button_layout.addWidget(self.reset_button)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(4)
        layout.addWidget(self.clock_label)
        layout.addWidget(self.elapsed_label)
        layout.addLayout(button_layout)

        self.tick_timer = QTimer(self)
        self.tick_timer.setInterval(200)
        self.tick_timer.timeout.connect(self._update_labels)
        self.tick_timer.start()

        self.toggle_button.clicked.connect(self.toggle_running)
        self.reset_button.clicked.connect(self.reset_timer)
        self._update_labels()

    def set_language_labels(self, labels: Dict[str, str]) -> None:
        self.labels.update(labels)
        self._update_labels()

    def _current_elapsed(self) -> float:
        if self._running and self._timer_started_at is not None:
            return self._elapsed_seconds + max(0.0, time.monotonic() - self._timer_started_at)
        return self._elapsed_seconds

    def _format_elapsed(self, seconds: float) -> str:
        total = int(seconds)
        hours = total // 3600
        minutes = (total % 3600) // 60
        secs = total % 60
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"

    def _update_labels(self) -> None:
        now = QDateTime.currentDateTime()
        clock_text = now.toString("HH:mm:ss")
        self.clock_label.setText(clock_text)
        self.elapsed_label.setText(self._format_elapsed(self._current_elapsed()))
        self.toggle_button.setText(self.labels["stop"] if self._running else self.labels["start"])

    def toggle_running(self) -> None:
        if self._running:
            self._elapsed_seconds = self._current_elapsed()
            self._timer_started_at = None
            self._running = False
        else:
            self._timer_started_at = time.monotonic()
            self._running = True
        self._update_labels()

    def reset_timer(self) -> None:
        self._elapsed_seconds = 0.0
        self._timer_started_at = time.monotonic() if self._running else None
        self._update_labels()

    def mouseReleaseEvent(self, event):
        child = self.childAt(event.position().toPoint())
        if event.button() == Qt.MouseButton.LeftButton and not isinstance(child, QPushButton):
            self.toggle_running()
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.reset_timer()
            event.accept()
            return
        super().mouseDoubleClickEvent(event)


class ImageInfoOverlay(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("ImageInfoOverlay")
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setVisible(False)
        self._gps: Optional[Tuple[float, float]] = None

        self.title_label = QLabel("Image Info / EXIF")
        self.title_label.setObjectName("ImageInfoTitle")

        self.viewer = QTextEdit(self)
        self.viewer.setObjectName("ImageInfoText")
        self.viewer.setReadOnly(True)

        self.map_button = QPushButton("Map")
        self.close_button = QPushButton("Close")

        title_layout = QHBoxLayout()
        title_layout.setContentsMargins(0, 0, 0, 0)
        title_layout.setSpacing(8)
        title_layout.addWidget(self.title_label, 1)
        title_layout.addWidget(self.close_button)

        button_layout = QHBoxLayout()
        button_layout.setContentsMargins(0, 0, 0, 0)
        button_layout.setSpacing(8)
        button_layout.addWidget(self.map_button)
        button_layout.addStretch(1)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 12)
        layout.setSpacing(8)
        layout.addLayout(title_layout)
        layout.addWidget(self.viewer, 1)
        layout.addLayout(button_layout)

        self.map_button.clicked.connect(self.open_map)
        self.close_button.clicked.connect(self.hide)

    def set_info(self, title: str, text: str, gps: Optional[Tuple[float, float]], map_text: str, close_text: str) -> None:
        self._gps = gps
        self.title_label.setText(title)
        self.viewer.setPlainText(text)
        self.map_button.setText(map_text)
        self.map_button.setEnabled(gps is not None)
        self.close_button.setText(close_text)
        self.show()
        self.raise_()

    def open_map(self) -> None:
        if self._gps is None:
            return
        lat, lon = self._gps
        QDesktopServices.openUrl(QUrl(f"https://www.google.com/maps?q={lat:.7f},{lon:.7f}"))


class MainWindow(QMainWindow):
    def __init__(self, initial_path: Optional[str] = None):
        super().__init__()
        self.config = load_config()
        self.language = self.config.get("language", default_language())
        if self.language not in LANGUAGES:
            self.language = default_language()
            self.config["language"] = self.language
        self.model: Optional[DocumentModel] = None
        self.current_index = -1
        self.thumb_pool = QThreadPool.globalInstance()
        self.render_pool = QThreadPool(self)
        self.render_pool.setMaxThreadCount(1)
        self.thumb_loaded: Dict[int, QImage] = {}
        self.thumb_running = set()
        self.thumb_icons: Dict[int, QIcon] = {}
        self.render_cache: Dict[int, QImage] = {}
        self.render_cache_bytes: Dict[int, int] = {}
        self.render_running = set()
        self._updating_thumb_selection = False
        self._loading_document = False
        self._page_nav_target: Optional[int] = None
        self._pending_display_index: Optional[int] = None
        self._page_nav_timer = QTimer(self)
        self._page_nav_timer.setSingleShot(True)
        self._page_nav_timer.setInterval(35)
        self._page_nav_timer.timeout.connect(self._flush_page_navigation)
        self.rotation_degrees = int(self.config.get("rotation_degrees", 0)) % 360

        self.setWindowTitle(f"{APP_NAME} {APP_VERSION}")
        self.setAcceptDrops(True)
        self.resize(1280, 860)
        self._build_ui()
        self._bind_actions()
        self._apply_dark_style()
        self._restore_window_state()

        if initial_path and os.path.exists(initial_path):
            QTimer.singleShot(50, lambda: self.open_path(initial_path))

    def _t(self, key: str, **kwargs) -> str:
        text = TEXT.get(self.language, TEXT["ko"]).get(key, TEXT["ko"].get(key, key))
        if kwargs:
            return text.format(**kwargs)
        return text

    def _set_language(self, language: str) -> None:
        if language not in LANGUAGES:
            return
        self.language = language
        self.config["language"] = language
        self._apply_language()
        save_config(self.config)

    def _apply_language(self) -> None:
        self.open_file_action.setText(self._t("open_file"))
        self.open_folder_action.setText(self._t("open_folder"))
        self.prev_action.setText(self._t("previous_page"))
        self.next_action.setText(self._t("next_page"))
        self.fit_action.setText(self._t("fit_window"))
        self.fit_width_action.setText(self._t("fit_width"))
        self.fit_height_action.setText(self._t("fit_height"))
        self.actual_action.setText(self._t("actual_size"))
        self.zoom_in_action.setText(self._t("zoom_in"))
        self.zoom_out_action.setText(self._t("zoom_out"))
        self.thumb_action.setText(self._t("thumbnails"))
        self.touch_action.setText(self._t("touch_mode"))
        self.slide_action.setText(self._t("slide_transition"))
        self.double_page_action.setText(self._t("double_page"))
        self.rotate_right_action.setText(self._t("rotate_right"))
        self.rotate_left_action.setText(self._t("rotate_left"))
        self.slideshow_action.setText(self._t("slideshow"))
        self.slideshow_interval_menu.setTitle(self._t("slideshow_interval"))
        self.recent_menu.setTitle(self._t("recent"))
        self.image_info_action.setText(self._t("image_info"))
        self.shortcuts_action.setText(self._t("shortcuts"))
        self.license_info_action.setText(self._t("license_info"))
        self.reset_settings_action.setText(self._t("reset_settings"))
        self.worship_timer_action.setText(self._t("worship_timer"))
        self.fullscreen_action.setText(self._t("fullscreen"))
        self.nav_action.setText(self._t("navigation_bar"))
        self.close_action.setText(self._t("close_document"))
        self.exit_action.setText(self._t("exit"))

        self.file_menu.setTitle(self._t("file_menu"))
        self.view_menu.setTitle(self._t("view_menu"))
        self.zoom_menu.setTitle(self._t("zoom_menu"))
        self.layout_menu.setTitle(self._t("layout_menu"))
        self.playback_menu.setTitle(self._t("playback_menu"))
        self.overlay_menu.setTitle(self._t("overlay_menu"))
        self.tools_menu.setTitle(self._t("tools_menu"))
        self.language_menu.setTitle(self._t("language_menu"))
        self.help_menu.setTitle(self._t("help_menu"))

        for code, action in self.language_actions.items():
            action.setText(LANGUAGES[code])
            action.setChecked(code == self.language)
        self.nav_bar.set_language_labels({
            "doc_empty": self._t("nav_doc_empty"),
            "open": self._t("nav_open"),
            "folder": self._t("nav_folder"),
            "pin": self._t("nav_pin"),
            "auto": self._t("nav_auto"),
            "list": self._t("nav_list"),
            "fit": self._t("nav_fit"),
            "fullscreen": self._t("nav_fullscreen"),
            "window": self._t("nav_window"),
        })
        self.worship_timer.set_language_labels({
            "start": self._t("timer_start"),
            "stop": self._t("timer_stop"),
            "reset": self._t("timer_reset"),
        })
        if self.model is None:
            self.status_label.setText(self._t("ready"))
            self.canvas.show_message(self._t("empty_canvas"))
        elif self.current_index >= 0:
            item = self.model.page(self.current_index)
            self._set_page_status(f"{self.current_index + 1} / {len(self.model)}   {item.display_name}")
            if hasattr(self, "image_info_overlay") and self.image_info_overlay.isVisible():
                self.show_image_info()
        self._refresh_recent_menu()
        self._refresh_slideshow_interval_menu()

    def _build_ui(self) -> None:
        self.canvas = ImageCanvas(self)
        self.canvas.nextRequested.connect(self.next_page)
        self.canvas.prevRequested.connect(self.prev_page)
        self.canvas.zoomInRequested.connect(self.zoom_in)
        self.canvas.zoomOutRequested.connect(self.zoom_out)
        self.canvas.toggleFullscreenRequested.connect(self.toggle_fullscreen)
        self.canvas.contextMenuRequested.connect(self._show_canvas_context_menu)
        self.canvas.setMouseTracking(True)
        self.canvas.viewport().setMouseTracking(True)
        self.canvas.viewport().installEventFilter(self)

        self.thumb_list = QListWidget()
        self.thumb_list.setViewMode(QListWidget.ViewMode.IconMode)
        self.thumb_list.setIconSize(THUMB_SIZE)
        self.thumb_list.setResizeMode(QListWidget.ResizeMode.Adjust)
        self.thumb_list.setMovement(QListWidget.Movement.Static)
        self.thumb_list.setSpacing(8)
        self.thumb_list.setUniformItemSizes(False)
        self.thumb_list.setWordWrap(True)
        self.thumb_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.thumb_list.itemClicked.connect(self._on_thumb_clicked)
        self.thumb_list.customContextMenuRequested.connect(self._show_thumbnail_context_menu)
        self.thumb_list.verticalScrollBar().valueChanged.connect(self.schedule_visible_thumbnails)

        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        self.splitter.addWidget(self.thumb_list)
        self.splitter.addWidget(self.canvas)
        self.splitter.setStretchFactor(0, 0)
        self.splitter.setStretchFactor(1, 1)
        self.setCentralWidget(self.splitter)

        self.nav_bar = NavigationBar(self.canvas.viewport())
        self.nav_bar.raise_()
        self.nav_bar.installEventFilter(self)
        self.nav_auto_hide_timer = QTimer(self)
        self.nav_auto_hide_timer.setSingleShot(True)
        self.nav_auto_hide_timer.timeout.connect(self._hide_navigation_bar)

        self.slideshow_timer = QTimer(self)
        self.slideshow_timer.setInterval(int(self.config.get("slideshow_interval_ms", 5000)))
        self.slideshow_timer.timeout.connect(self._advance_slideshow)

        self.worship_timer = WorshipTimerOverlay(self.canvas.viewport())
        self.worship_timer.raise_()
        self.image_info_overlay = ImageInfoOverlay(self.canvas.viewport())
        self.image_info_overlay.raise_()

        self.status = QStatusBar()
        self.status_label = QLabel(self._t("ready"))
        self.status.addWidget(self.status_label, 1)
        self.setStatusBar(self.status)

        self.open_file_action = QAction(self)
        self.open_folder_action = QAction(self)
        self.prev_action = QAction(self)
        self.next_action = QAction(self)
        self.fit_action = QAction(self)
        self.fit_width_action = QAction(self)
        self.fit_height_action = QAction(self)
        self.actual_action = QAction(self)
        self.zoom_in_action = QAction(self)
        self.zoom_out_action = QAction(self)
        self.thumb_action = QAction(self)
        self.thumb_action.setCheckable(True)
        self.thumb_action.setChecked(bool(self.config.get("show_thumbnails", True)))
        self.touch_action = QAction(self)
        self.touch_action.setCheckable(True)
        self.touch_action.setChecked(bool(self.config.get("touch_mode", False)))
        self.slide_action = QAction(self)
        self.slide_action.setCheckable(True)
        self.slide_action.setChecked(bool(self.config.get("slide_transition", True)))
        self.double_page_action = QAction(self)
        self.double_page_action.setCheckable(True)
        self.double_page_action.setChecked(bool(self.config.get("double_page_view", False)))
        self.rotate_right_action = QAction(self)
        self.rotate_left_action = QAction(self)
        self.slideshow_action = QAction(self)
        self.slideshow_action.setCheckable(True)
        self.slideshow_interval_menu = QMenu(self)
        self.recent_menu = QMenu(self)
        self.image_info_action = QAction(self)
        self.shortcuts_action = QAction(self)
        self.license_info_action = QAction(self)
        self.reset_settings_action = QAction(self)
        self.worship_timer_action = QAction(self)
        self.worship_timer_action.setCheckable(True)
        self.worship_timer_action.setChecked(bool(self.config.get("worship_timer_visible", True)))
        self.fullscreen_action = QAction(self)
        self.nav_action = QAction(self)
        self.nav_action.setCheckable(True)
        self.nav_action.setChecked(True)
        self.close_action = QAction(self)
        self.close_action.triggered.connect(self.close_document)
        self.exit_action = QAction(self)
        self.exit_action.triggered.connect(self.close)
        self.language_group = QActionGroup(self)
        self.language_group.setExclusive(True)
        self.language_actions: Dict[str, QAction] = {}
        for code, label in LANGUAGES.items():
            action = QAction(label, self)
            action.setCheckable(True)
            action.setChecked(code == self.language)
            action.triggered.connect(lambda checked=False, c=code: self._set_language(c))
            self.language_group.addAction(action)
            self.language_actions[code] = action

        self.file_menu = self.menuBar().addMenu("")
        self.file_menu.addAction(self.open_file_action)
        self.file_menu.addAction(self.open_folder_action)
        self.file_menu.addMenu(self.recent_menu)
        self.file_menu.addSeparator()
        self.file_menu.addAction(self.close_action)
        self.file_menu.addAction(self.exit_action)

        self.view_menu = self.menuBar().addMenu("")
        self.zoom_menu = self.view_menu.addMenu("")
        self.zoom_menu.addAction(self.fit_action)
        self.zoom_menu.addAction(self.fit_width_action)
        self.zoom_menu.addAction(self.fit_height_action)
        self.zoom_menu.addAction(self.actual_action)
        self.zoom_menu.addSeparator()
        self.zoom_menu.addAction(self.zoom_in_action)
        self.zoom_menu.addAction(self.zoom_out_action)

        self.layout_menu = self.view_menu.addMenu("")
        self.layout_menu.addAction(self.thumb_action)
        self.layout_menu.addAction(self.double_page_action)
        self.layout_menu.addSeparator()
        self.layout_menu.addAction(self.rotate_left_action)
        self.layout_menu.addAction(self.rotate_right_action)

        self.overlay_menu = self.view_menu.addMenu("")
        self.overlay_menu.addAction(self.worship_timer_action)
        self.overlay_menu.addAction(self.nav_action)

        self.view_menu.addSeparator()
        self.view_menu.addAction(self.fullscreen_action)

        self.playback_menu = self.menuBar().addMenu("")
        self.playback_menu.addAction(self.slide_action)
        self.playback_menu.addAction(self.slideshow_action)
        self.playback_menu.addMenu(self.slideshow_interval_menu)

        self.tools_menu = self.menuBar().addMenu("")
        self.tools_menu.addAction(self.image_info_action)
        self.tools_menu.addAction(self.touch_action)
        self.tools_menu.addSeparator()
        self.tools_menu.addAction(self.reset_settings_action)

        self.language_menu = self.menuBar().addMenu("")
        for action in self.language_actions.values():
            self.language_menu.addAction(action)

        self.help_menu = self.menuBar().addMenu("")
        self.help_menu.addAction(self.shortcuts_action)
        self.help_menu.addAction(self.license_info_action)

        self._apply_language()

        self._set_thumbnails_visible(self.thumb_action.isChecked())
        self._set_touch_mode(self.touch_action.isChecked(), save=False)
        self.nav_bar.set_empty_state()
        self.nav_bar.set_thumbnails_checked(self.thumb_action.isChecked())
        self.nav_bar.set_pinned(bool(self.config.get("nav_pinned", True)))
        self._set_worship_timer_visible(self.worship_timer_action.isChecked(), save=False)
        self._refresh_recent_menu()
        self._refresh_slideshow_interval_menu()
        QTimer.singleShot(0, self._position_navigation_bar)
        QTimer.singleShot(0, self._position_worship_timer)

    def _bind_actions(self) -> None:
        self.open_file_action.triggered.connect(self.open_file_dialog)
        self.open_folder_action.triggered.connect(self.open_folder_dialog)
        self.prev_action.triggered.connect(self.prev_page)
        self.next_action.triggered.connect(self.next_page)
        self.fit_action.triggered.connect(self.fit_to_window)
        self.fit_width_action.triggered.connect(self.fit_width)
        self.fit_height_action.triggered.connect(self.fit_height)
        self.actual_action.triggered.connect(self.actual_size)
        self.zoom_in_action.triggered.connect(self.zoom_in)
        self.zoom_out_action.triggered.connect(self.zoom_out)
        self.thumb_action.triggered.connect(lambda checked: self._set_thumbnails_visible(checked))
        self.touch_action.triggered.connect(lambda checked: self._set_touch_mode(checked))
        self.slide_action.triggered.connect(lambda checked: self._set_slide_transition(checked))
        self.double_page_action.triggered.connect(lambda checked: self._set_double_page_view(checked))
        self.rotate_right_action.triggered.connect(lambda: self.rotate_current(90))
        self.rotate_left_action.triggered.connect(lambda: self.rotate_current(-90))
        self.slideshow_action.triggered.connect(lambda checked: self._set_slideshow_running(checked))
        self.image_info_action.triggered.connect(self.show_image_info)
        self.shortcuts_action.triggered.connect(self.show_shortcuts_help)
        self.license_info_action.triggered.connect(self.show_license_info)
        self.reset_settings_action.triggered.connect(self.reset_settings)
        self.worship_timer_action.triggered.connect(lambda checked: self._set_worship_timer_visible(checked))
        self.fullscreen_action.triggered.connect(self.toggle_fullscreen)
        self.nav_action.triggered.connect(lambda checked: self._set_navigation_visible(checked, user_requested=True))

        self.nav_bar.open_button.clicked.connect(lambda: self.open_file_dialog())
        self.nav_bar.folder_button.clicked.connect(lambda: self.open_folder_dialog())
        self.nav_bar.pinToggled.connect(self._set_navigation_pinned)
        self.nav_bar.thumb_button.clicked.connect(lambda: self.toggle_thumbnails())
        self.nav_bar.first_button.clicked.connect(lambda: self.first_page())
        self.nav_bar.prev_button.clicked.connect(lambda: self.prev_page())
        self.nav_bar.next_button.clicked.connect(lambda: self.next_page())
        self.nav_bar.last_button.clicked.connect(lambda: self.last_page())
        self.nav_bar.zoom_out_button.clicked.connect(lambda: self.zoom_out())
        self.nav_bar.zoom_in_button.clicked.connect(lambda: self.zoom_in())
        self.nav_bar.fit_button.clicked.connect(lambda: self.fit_to_window())
        self.nav_bar.actual_button.clicked.connect(lambda: self.actual_size())
        self.nav_bar.fullscreen_button.clicked.connect(lambda: self.toggle_fullscreen())

        shortcuts = [
            ("Ctrl+O", self.open_file_dialog),
            ("Ctrl+L", self.open_folder_dialog),
            ("Right", self.next_page),
            ("Down", self.next_page),
            ("PgDown", self.next_page),
            ("Space", self.next_page),
            ("Left", self.prev_page),
            ("Up", self.prev_page),
            ("PgUp", self.prev_page),
            ("Backspace", self.prev_page),
            ("Home", self.first_page),
            ("End", self.last_page),
            ("+", self.zoom_in),
            ("=", self.zoom_in),
            ("-", self.zoom_out),
            ("F", self.fit_to_window),
            ("W", self.fit_width),
            ("H", self.fit_height),
            ("1", self.actual_size),
            ("D", self.toggle_double_page_view),
            ("R", lambda: self.rotate_current(90)),
            ("Shift+R", lambda: self.rotate_current(-90)),
            ("S", self.toggle_slideshow),
            ("Ctrl+I", self.show_image_info),
            ("F1", self.show_shortcuts_help),
            ("Tab", self.toggle_thumbnails),
            ("T", self.toggle_thumbnails),
            ("Ctrl+T", self.toggle_touch_mode),
            ("Ctrl+E", self.toggle_slide_transition),
            ("Ctrl+Shift+T", self.toggle_worship_timer),
            ("N", self.toggle_navigation_bar),
            ("F11", self.toggle_fullscreen),
            ("Esc", self.escape_action),
        ]
        for seq, func in shortcuts:
            sc = QShortcut(QKeySequence(seq), self)
            sc.activated.connect(func)

    def _apply_dark_style(self) -> None:
        self.setStyleSheet(
            """
            QMainWindow { background: #111111; color: #dddddd; }
            QMenuBar { background: #181818; color: #dddddd; }
            QMenuBar::item:selected { background: #333333; }
            QMenu { background: #242424; color: #eeeeee; border: 1px solid #444444; }
            QMenu::item:selected { background: #007acc; }
            QFrame#NavigationBar {
                background: rgba(23, 23, 23, 236);
                border: 1px solid #3a3a3a;
                border-radius: 4px;
            }
            QLabel#NavTitle {
                color: #eeeeee;
                font-weight: 600;
                padding-left: 2px;
            }
            QLabel#NavPage {
                color: #ffffff;
                background: #242424;
                border: 1px solid #3a3a3a;
                border-radius: 3px;
                padding: 6px 8px;
                font-weight: 700;
            }
            QPushButton {
                background: #242424;
                color: #dddddd;
                border: 1px solid #3a3a3a;
                border-radius: 3px;
                padding: 4px 6px;
            }
            QPushButton:hover { background: #303030; border-color: #4a4a4a; }
            QPushButton:pressed { background: #005a9e; }
            QPushButton:checked { color: #ffffff; background: #005a9e; border-color: #007acc; }
            QPushButton:disabled { color: #666666; background: #1d1d1d; border-color: #2b2b2b; }
            QFrame#WorshipTimerOverlay {
                background: rgba(18, 18, 18, 226);
                border: 1px solid #3a3a3a;
                border-radius: 6px;
            }
            QLabel#WorshipClock {
                color: #cfcfcf;
                font-size: 18px;
                font-weight: 600;
                background: transparent;
            }
            QLabel#WorshipElapsed {
                color: #ffffff;
                font-size: 28px;
                font-weight: 800;
                background: transparent;
            }
            QFrame#ImageInfoOverlay {
                background: rgba(18, 18, 18, 218);
                border: 1px solid #3a3a3a;
                border-radius: 6px;
            }
            QLabel#ImageInfoTitle {
                color: #ffffff;
                font-size: 15px;
                font-weight: 700;
                background: transparent;
            }
            QTextEdit#ImageInfoText {
                color: #eeeeee;
                background: rgba(8, 8, 8, 118);
                border: 1px solid #303030;
                border-radius: 4px;
                padding: 8px;
                selection-background-color: #005a9e;
            }
            QListWidget { background: #151515; color: #dddddd; border: 0px; outline: 0; }
            QListWidget::item { background: #202020; border-radius: 6px; padding: 6px; }
            QListWidget::item:selected { background: #005a9e; color: #ffffff; }
            QStatusBar { background: #181818; color: #bbbbbb; border-top: 1px solid #333333; }
            QLabel { color: #bbbbbb; }
            """
        )

    def _restore_window_state(self) -> None:
        geometry = self.config.get("geometry", "")
        if geometry:
            try:
                x, y, w, h = [int(v) for v in geometry.split(",")]
                self.setGeometry(x, y, w, h)
            except Exception:
                pass
        splitter = self.config.get("splitter") or []
        if len(splitter) == 2:
            try:
                self.splitter.setSizes([int(splitter[0]), int(splitter[1])])
            except Exception:
                pass
        else:
            self.splitter.setSizes([230, 1050])

    def _save_window_state(self) -> None:
        if not self.isFullScreen():
            geo = self.geometry()
            self.config["geometry"] = f"{geo.x()},{geo.y()},{geo.width()},{geo.height()}"
        self.config["splitter"] = self.splitter.sizes()
        self.config["show_thumbnails"] = self.thumb_action.isChecked()
        self.config["nav_pinned"] = self.nav_bar.pin_button.isChecked()
        self.config["touch_mode"] = self.touch_action.isChecked()
        self.config["slide_transition"] = self.slide_action.isChecked()
        self.config["worship_timer_visible"] = self.worship_timer_action.isChecked()
        self.config["double_page_view"] = self.double_page_action.isChecked()
        self.config["rotation_degrees"] = self.rotation_degrees
        self.config["slideshow_interval_ms"] = self.slideshow_timer.interval()
        save_config(self.config)

    def _position_navigation_bar(self) -> None:
        if not hasattr(self, "nav_bar"):
            return
        self.nav_bar.adjustSize()
        viewport = self.canvas.viewport()
        vw = viewport.width()
        vh = viewport.height()
        nav_w = min(self.nav_bar.sizeHint().width(), max(360, vw - 32))
        nav_h = self.nav_bar.height()
        x = max(12, (vw - nav_w) // 2)
        y = max(12, vh - nav_h - 34)
        self.nav_bar.setFixedWidth(nav_w)
        self.nav_bar.move(x, y)
        self.nav_bar.raise_()

    def _position_worship_timer(self) -> None:
        if not hasattr(self, "worship_timer"):
            return
        viewport = self.canvas.viewport()
        margin = 16
        x = max(margin, viewport.width() - self.worship_timer.width() - margin)
        y = margin
        self.worship_timer.move(x, y)
        self.worship_timer.raise_()

    def _position_image_info_overlay(self) -> None:
        if not hasattr(self, "image_info_overlay") or not self.image_info_overlay.isVisible():
            return
        viewport = self.canvas.viewport()
        margin = 16
        vw = viewport.width()
        vh = viewport.height()
        width = min(420, max(300, vw - margin * 2))
        top = margin
        if self.worship_timer.isVisible():
            top = self.worship_timer.y() + self.worship_timer.height() + 12

        bottom_limit = vh - margin
        if self.nav_bar.isVisible():
            bottom_limit = min(bottom_limit, self.nav_bar.y() - 12)
        available_height = bottom_limit - top
        if available_height < 220:
            top = margin
            available_height = vh - margin * 2
        height = min(560, max(220, available_height))
        x = max(margin, vw - width - margin)
        self.image_info_overlay.setGeometry(x, top, width, height)
        self.image_info_overlay.raise_()

    def _position_canvas_overlays(self) -> None:
        self._position_navigation_bar()
        self._position_worship_timer()
        self._position_image_info_overlay()

    def show_shortcuts_help(self) -> None:
        if self.language == "en":
            text = (
                "File\n"
                "  Ctrl+O        Open file\n"
                "  Ctrl+L        Open folder\n"
                "  Esc           Exit fullscreen or close document\n\n"
                "Page Navigation\n"
                "  Right / Down / PgDown / Space    Next page\n"
                "  Left / Up / PgUp / Backspace     Previous page\n"
                "  Home          First page\n"
                "  End           Last page\n\n"
                "View\n"
                "  + / =         Zoom in\n"
                "  -             Zoom out\n"
                "  F             Fit to window\n"
                "  W             Fit width\n"
                "  H             Fit height\n"
                "  1             100%\n"
                "  D             Toggle two page view\n"
                "  R             Rotate right 90 degrees\n"
                "  Shift+R       Rotate left 90 degrees\n"
                "  Tab / T       Toggle thumbnails\n"
                "  F11           Toggle fullscreen\n\n"
                "Tools\n"
                "  S             Start/stop slideshow\n"
                "  Ctrl+I        Show image info / EXIF\n"
                "  Ctrl+T        Toggle touch mode\n"
                "  Ctrl+E        Toggle slide transition\n"
                "  Ctrl+Shift+T  Toggle clock / timer\n"
                "  N             Toggle navigation bar\n"
                "  F1            Show this help"
            )
        else:
            text = (
                "파일\n"
                "  Ctrl+O        파일 열기\n"
                "  Ctrl+L        폴더 열기\n"
                "  Esc           전체 화면 해제 또는 문서 닫기\n\n"
                "페이지 이동\n"
                "  Right / Down / PgDown / Space    다음 페이지\n"
                "  Left / Up / PgUp / Backspace     이전 페이지\n"
                "  Home          첫 페이지\n"
                "  End           마지막 페이지\n\n"
                "보기\n"
                "  + / =         확대\n"
                "  -             축소\n"
                "  F             창에 맞춤\n"
                "  W             너비에 맞춤\n"
                "  H             높이에 맞춤\n"
                "  1             100%\n"
                "  D             두 쪽 보기 켜기/끄기\n"
                "  R             오른쪽으로 90도 회전\n"
                "  Shift+R       왼쪽으로 90도 회전\n"
                "  Tab / T       썸네일 켜기/끄기\n"
                "  F11           전체 화면 켜기/끄기\n\n"
                "도구\n"
                "  S             슬라이드쇼 시작/정지\n"
                "  Ctrl+I        이미지 정보 / EXIF 보기\n"
                "  Ctrl+T        터치 모드 켜기/끄기\n"
                "  Ctrl+E        슬라이드 전환 켜기/끄기\n"
                "  Ctrl+Shift+T  시계 / 타이머 켜기/끄기\n"
                "  N             내비게이션 바 켜기/끄기\n"
                "  F1            이 도움말 열기"
            )
        self._show_shortcuts_dialog(text)

    def _show_shortcuts_dialog(self, text: str) -> None:
        sections: List[Tuple[str, List[Tuple[str, str]]]] = []
        current_rows: List[Tuple[str, str]] = []

        for raw_line in text.splitlines():
            if not raw_line.strip():
                continue

            if raw_line[:1].isspace():
                item = raw_line.strip()
                match = re.match(r"(.+?)\s{2,}(.+)", item)
                if match:
                    current_rows.append((match.group(1), match.group(2)))
                else:
                    current_rows.append((item, ""))
                continue

            current_rows = []
            sections.append((raw_line.strip(), current_rows))

        dialog = QDialog(self)
        dialog.setWindowTitle(self._t("shortcuts"))
        dialog.setModal(True)
        dialog.resize(580, 640)
        dialog.setStyleSheet(
            """
            QDialog {
                background: #1b1b1b;
                color: #eeeeee;
            }
            QScrollArea {
                background: transparent;
                border: 0;
            }
            QScrollArea > QWidget > QWidget {
                background: transparent;
            }
            QLabel#ShortcutTitle {
                color: #ffffff;
                font-size: 20px;
                font-weight: 700;
            }
            QLabel#ShortcutSection {
                color: #8bc7ff;
                font-size: 13px;
                font-weight: 700;
                padding-top: 10px;
            }
            QLabel#ShortcutKey {
                color: #ffffff;
                background: #262626;
                border: 1px solid #3d3d3d;
                border-radius: 4px;
                padding: 5px 8px;
                font-family: Consolas, "Cascadia Mono", monospace;
                font-size: 12px;
            }
            QLabel#ShortcutDescription {
                color: #e5e5e5;
                font-size: 13px;
            }
            QPushButton {
                min-width: 76px;
                padding: 6px 12px;
            }
            """
        )

        root = QVBoxLayout(dialog)
        root.setContentsMargins(22, 18, 22, 18)
        root.setSpacing(14)

        title = QLabel(self._t("shortcuts"))
        title.setObjectName("ShortcutTitle")
        root.addWidget(title)

        scroll = QScrollArea(dialog)
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        content = QWidget(scroll)
        grid = QGridLayout(content)
        grid.setContentsMargins(0, 0, 6, 0)
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(6)
        grid.setColumnMinimumWidth(0, 230)
        grid.setColumnStretch(1, 1)

        row = 0
        for section, shortcuts in sections:
            section_label = QLabel(section)
            section_label.setObjectName("ShortcutSection")
            grid.addWidget(section_label, row, 0, 1, 2)
            row += 1

            for keys, description in shortcuts:
                key_label = QLabel(keys)
                key_label.setObjectName("ShortcutKey")
                key_label.setMinimumHeight(28)
                key_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)

                desc_label = QLabel(description)
                desc_label.setObjectName("ShortcutDescription")
                desc_label.setWordWrap(True)

                grid.addWidget(key_label, row, 0)
                grid.addWidget(desc_label, row, 1)
                row += 1

        scroll.setWidget(content)
        root.addWidget(scroll)

        close_button = QPushButton(self._t("close"))
        close_button.clicked.connect(dialog.accept)
        button_row = QHBoxLayout()
        button_row.addStretch(1)
        button_row.addWidget(close_button)
        root.addLayout(button_row)

        dialog.exec()

    def _license_info_text(self) -> str:
        if self.language == "en":
            return (
                f"{APP_NAME} {APP_VERSION}\n"
                "Copyright (c) 2026 JJOYA. All rights reserved unless a separate project license says otherwise.\n\n"
                "This application uses open source components. When distributing source code or installer builds, keep the relevant license notices with the project or release.\n\n"
                "Main third-party components:\n"
                "- PySide6 / Qt for Python: LGPLv3/GPLv3 or Qt Commercial License.\n"
                "- Pillow: Historical Permission Notice and Disclaimer (HPND).\n"
                "- PyMuPDF / MuPDF: GNU AGPLv3 or Artifex Commercial License. Distribution with PyMuPDF may require making the corresponding application source code available under AGPL-compatible terms.\n"
                "- pillow-heif / HEIF support: license terms depend on the bundled package and codec components; keep their notices with installer releases.\n\n"
                "This notice is a practical summary for users and distributors, not legal advice."
            )

        return (
            f"{APP_NAME} {APP_VERSION}\n"
            "Copyright (c) 2026 JJOYA. 별도 프로젝트 라이선스가 제공되지 않는 한 저작권은 제작자에게 있습니다.\n\n"
            "이 앱은 오픈소스 구성 요소를 사용합니다. 소스 코드나 설치 파일을 배포할 때는 관련 라이선스 고지를 저장소 또는 릴리스에 함께 남겨야 합니다.\n\n"
            "주요 외부 구성 요소:\n"
            "- PySide6 / Qt for Python: LGPLv3/GPLv3 또는 Qt 상용 라이선스.\n"
            "- Pillow: Historical Permission Notice and Disclaimer (HPND).\n"
            "- PyMuPDF / MuPDF: GNU AGPLv3 또는 Artifex 상용 라이선스. PyMuPDF를 포함해 배포하는 경우 AGPL 조건에 따라 앱의 대응 소스 코드를 제공해야 할 수 있습니다.\n"
            "- pillow-heif / HEIF 지원: 포함된 패키지와 코덱 구성 요소에 따라 라이선스 조건이 달라질 수 있으므로 설치 파일 배포 시 관련 고지를 함께 보관하세요.\n\n"
            "이 안내는 사용자와 배포자를 위한 실무 요약이며 법률 자문은 아닙니다."
        )

    def show_license_info(self) -> None:
        dialog = QDialog(self)
        dialog.setWindowTitle(self._t("license_info"))
        dialog.setModal(True)
        dialog.resize(660, 520)
        dialog.setStyleSheet(
            """
            QDialog {
                background: #1b1b1b;
                color: #eeeeee;
            }
            QLabel#LicenseTitle {
                color: #ffffff;
                font-size: 20px;
                font-weight: 700;
            }
            QTextEdit#LicenseText {
                color: #eeeeee;
                background: #141414;
                border: 1px solid #3a3a3a;
                border-radius: 4px;
                padding: 10px;
                selection-background-color: #005a9e;
            }
            QPushButton {
                min-width: 76px;
                padding: 6px 12px;
            }
            """
        )

        root = QVBoxLayout(dialog)
        root.setContentsMargins(22, 18, 22, 18)
        root.setSpacing(14)

        title = QLabel(self._t("license_info"))
        title.setObjectName("LicenseTitle")
        root.addWidget(title)

        text_view = QTextEdit(dialog)
        text_view.setObjectName("LicenseText")
        text_view.setReadOnly(True)
        text_view.setPlainText(self._license_info_text())
        root.addWidget(text_view, 1)

        close_button = QPushButton(self._t("close"))
        close_button.clicked.connect(dialog.accept)
        button_row = QHBoxLayout()
        button_row.addStretch(1)
        button_row.addWidget(close_button)
        root.addLayout(button_row)

        dialog.exec()

    def _view_state_text(self) -> str:
        parts = []
        mode_names = {
            "window": self._t("view_state_window"),
            "width": self._t("view_state_width"),
            "height": self._t("view_state_height"),
            "actual": "100%",
            "zoom": f"{int(self.canvas.zoom_factor * 100)}%",
        }
        parts.append(mode_names.get(self.canvas.fit_mode, self.canvas.fit_mode))
        if self.double_page_action.isChecked():
            parts.append(self._t("view_state_double"))
        if self.rotation_degrees % 360:
            parts.append(self._t("view_state_rotation", degrees=self.rotation_degrees % 360))
        if self.slideshow_timer.isActive():
            parts.append(self._t("view_state_slideshow", seconds=self.slideshow_timer.interval() // 1000))
        return " | ".join(parts)

    def _set_page_status(self, text: str) -> None:
        state = self._view_state_text()
        self.status_label.setText(f"{text}   [{state}]" if state else text)

    def show_image_info(self) -> None:
        if self.model is None or self.current_index < 0:
            QMessageBox.information(self, self._t("image_info"), self._t("no_open_image"))
            return

        text, gps = extract_image_metadata(self.model, self.current_index)
        self.image_info_overlay.set_info(
            self._t("image_info"),
            text,
            gps,
            self._t("open_map"),
            self._t("close"),
        )
        self._position_image_info_overlay()

    def _set_worship_timer_visible(self, visible: bool, save: bool = True) -> None:
        self.worship_timer.setVisible(visible)
        self.worship_timer_action.setChecked(visible)
        self.config["worship_timer_visible"] = visible
        if visible:
            self._position_worship_timer()
        if save:
            save_config(self.config)

    def toggle_worship_timer(self) -> None:
        self._set_worship_timer_visible(not self.worship_timer_action.isChecked())

    def _set_navigation_visible(self, visible: bool, user_requested: bool = False) -> None:
        self.nav_bar.setVisible(visible)
        self.nav_action.setChecked(visible)
        if visible:
            self._position_navigation_bar()
            if not self.nav_bar.pin_button.isChecked() and not user_requested:
                self.nav_auto_hide_timer.start(2400)
        else:
            self.nav_auto_hide_timer.stop()

    def _show_navigation_bar(self) -> None:
        self._set_navigation_visible(True)

    def _hide_navigation_bar(self) -> None:
        if self.nav_bar.pin_button.isChecked() or self.nav_bar.underMouse():
            return
        self._set_navigation_visible(False)

    def toggle_navigation_bar(self) -> None:
        self._set_navigation_visible(not self.nav_bar.isVisible(), user_requested=True)

    def _set_navigation_pinned(self, pinned: bool) -> None:
        self.nav_bar.set_pinned(pinned)
        self.config["nav_pinned"] = pinned
        if pinned:
            self.nav_auto_hide_timer.stop()
            self._set_navigation_visible(True, user_requested=True)
        else:
            self.nav_auto_hide_timer.start(900)
        save_config(self.config)

    def eventFilter(self, obj, event):
        if obj == self.canvas.viewport():
            if event.type() in (QEvent.Type.Resize, QEvent.Type.Show):
                QTimer.singleShot(0, self._position_canvas_overlays)
            if event.type() in (QEvent.Type.MouseMove, QEvent.Type.Enter):
                if not self.nav_bar.pin_button.isChecked():
                    self._show_navigation_bar()
        elif obj == self.nav_bar:
            if event.type() == QEvent.Type.Enter:
                self.nav_auto_hide_timer.stop()
            elif event.type() == QEvent.Type.Leave and not self.nav_bar.pin_button.isChecked():
                self.nav_auto_hide_timer.start(1200)
        return super().eventFilter(obj, event)

    def _add_context_action(self, menu: QMenu, text: str, callback=None, enabled: bool = True) -> QAction:
        action = menu.addAction(text)
        action.setEnabled(enabled)
        if callback is not None:
            action.triggered.connect(callback)
        return action

    def _page_source_text(self, index: int) -> str:
        if self.model is None or index < 0 or index >= len(self.model):
            return ""
        item = self.model.page(index)
        if item.source_type == "zip" and item.entry_name:
            return f"{item.path}::{item.entry_name}"
        return item.path

    def _copy_text_to_clipboard(self, text: str, status: str) -> None:
        QApplication.clipboard().setText(text)
        self.status_label.setText(status)

    def _open_page_location(self, index: int) -> None:
        if self.model is None or index < 0 or index >= len(self.model):
            return
        item = self.model.page(index)
        if not item.path:
            return
        folder = Path(item.path).parent
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(folder)))

    def _show_image_info_for_index(self, index: int) -> None:
        if self.model is None or index < 0 or index >= len(self.model):
            return
        if index != self.current_index:
            self.show_page(index)
        QTimer.singleShot(0, self.show_image_info)

    def _add_view_context_sections(self, menu: QMenu) -> None:
        zoom_menu = menu.addMenu(self._t("zoom_menu"))
        zoom_menu.addAction(self.fit_action)
        zoom_menu.addAction(self.fit_width_action)
        zoom_menu.addAction(self.fit_height_action)
        zoom_menu.addAction(self.actual_action)
        zoom_menu.addSeparator()
        zoom_menu.addAction(self.zoom_in_action)
        zoom_menu.addAction(self.zoom_out_action)

        layout_menu = menu.addMenu(self._t("layout_menu"))
        layout_menu.addAction(self.thumb_action)
        layout_menu.addAction(self.double_page_action)
        layout_menu.addSeparator()
        layout_menu.addAction(self.rotate_left_action)
        layout_menu.addAction(self.rotate_right_action)

        playback_menu = menu.addMenu(self._t("playback_menu"))
        playback_menu.addAction(self.slide_action)
        playback_menu.addAction(self.slideshow_action)
        interval_menu = playback_menu.addMenu(self._t("slideshow_interval"))
        current_interval = self.slideshow_timer.interval() // 1000
        for seconds in (2, 3, 5, 8, 10, 15, 30):
            action = interval_menu.addAction(self._t("seconds", seconds=seconds))
            action.setCheckable(True)
            action.setChecked(seconds == current_interval)
            action.triggered.connect(lambda checked=False, s=seconds: self._set_slideshow_interval(s))

        overlay_menu = menu.addMenu(self._t("overlay_menu"))
        overlay_menu.addAction(self.worship_timer_action)
        overlay_menu.addAction(self.nav_action)

    def _build_document_context_menu(self, target_index: Optional[int] = None) -> QMenu:
        menu = QMenu(self)
        model = self.model
        has_model = model is not None and len(model) > 0
        index = self.current_index if target_index is None else target_index
        has_page = model is not None and index is not None and 0 <= index < len(model)

        if not has_model:
            self._add_context_action(menu, self._t("open_file"), self.open_file_dialog)
            self._add_context_action(menu, self._t("open_folder"), self.open_folder_dialog)
            menu.addSeparator()
            self._add_context_action(menu, self._t("no_document_loaded"), enabled=False)
            return menu
        assert model is not None

        if has_page:
            assert index is not None
            if index != self.current_index:
                self._add_context_action(menu, self._t("go_to_page", page=index + 1), lambda checked=False, i=index: self.show_page(i))
                menu.addSeparator()

        can_prev = self.current_index > 0
        can_next = self.current_index < len(model) - 1
        self._add_context_action(menu, self._t("previous_page"), self.prev_page, can_prev)
        self._add_context_action(menu, self._t("next_page"), self.next_page, can_next)
        page_menu = menu.addMenu(self._t("go_to"))
        self._add_context_action(page_menu, self._t("first_page"), self.first_page, self.current_index > 0)
        self._add_context_action(page_menu, self._t("last_page"), self.last_page, self.current_index < len(model) - 1)

        menu.addSeparator()
        self._add_view_context_sections(menu)

        menu.addSeparator()
        if has_page:
            assert index is not None
            item = model.page(index)
            copy_menu = menu.addMenu(self._t("copy"))
            self._add_context_action(
                copy_menu,
                self._t("copy_page_name"),
                lambda checked=False, text=item.display_name: self._copy_text_to_clipboard(text, self._t("page_name_copied")),
            )
            self._add_context_action(
                copy_menu,
                self._t("copy_source_path"),
                lambda checked=False, i=index: self._copy_text_to_clipboard(self._page_source_text(i), self._t("source_path_copied")),
            )
            self._add_context_action(
                copy_menu,
                self._t("copy_page_number"),
                lambda checked=False, i=index: self._copy_text_to_clipboard(str(i + 1), self._t("page_number_copied")),
            )
            self._add_context_action(menu, self._t("open_containing_folder"), lambda checked=False, i=index: self._open_page_location(i))
            self._add_context_action(menu, self._t("image_info"), lambda checked=False, i=index: self._show_image_info_for_index(i))

        menu.addSeparator()
        self._add_context_action(menu, self._t("open_file"), self.open_file_dialog)
        self._add_context_action(menu, self._t("open_folder"), self.open_folder_dialog)
        self._add_context_action(menu, self._t("close_document"), self.close_document)
        self._add_context_action(menu, self._t("fullscreen"), self.toggle_fullscreen)
        return menu

    def _show_canvas_context_menu(self, global_pos: QPoint) -> None:
        menu = self._build_document_context_menu()
        menu.exec(global_pos)

    def _show_thumbnail_context_menu(self, pos: QPoint) -> None:
        item = self.thumb_list.itemAt(pos)
        target_index = None
        if item is not None:
            data = item.data(Qt.ItemDataRole.UserRole)
            if isinstance(data, int):
                target_index = data
        menu = self._build_document_context_menu(target_index)
        menu.exec(self.thumb_list.viewport().mapToGlobal(pos))

    def _refresh_recent_menu(self) -> None:
        self.recent_menu.clear()
        paths = [p for p in self.config.get("recent_paths", []) if isinstance(p, str) and os.path.exists(p)]
        pinned = [p for p in self.config.get("recent_pinned", []) if isinstance(p, str) and os.path.exists(p)]
        pinned_keys = {os.path.normcase(os.path.abspath(p)) for p in pinned}
        ordered = pinned + [p for p in paths if os.path.normcase(os.path.abspath(p)) not in pinned_keys]
        paths = ordered[:12]
        self.config["recent_pinned"] = pinned[:12]
        self.config["recent_paths"] = paths
        if not paths:
            empty_action = self.recent_menu.addAction(self._t("no_recent_files"))
            empty_action.setEnabled(False)
            return
        for path in paths:
            label = Path(path).name or path
            if os.path.normcase(os.path.abspath(path)) in pinned_keys:
                label = f"* {label}"
            item_menu = self.recent_menu.addMenu(label)
            item_menu.setToolTip(path)
            open_action = item_menu.addAction(self._t("open"))
            open_action.triggered.connect(lambda checked=False, p=path: self.open_path(p))
            pin_text = self._t("unpin") if os.path.normcase(os.path.abspath(path)) in pinned_keys else self._t("pin")
            pin_action = item_menu.addAction(pin_text)
            pin_action.triggered.connect(lambda checked=False, p=path: self._toggle_recent_pin(p))
            remove_action = item_menu.addAction(self._t("remove_from_list"))
            remove_action.triggered.connect(lambda checked=False, p=path: self._remove_recent_path(p))
        self.recent_menu.addSeparator()
        clear_action = self.recent_menu.addAction(self._t("clear_recent"))
        clear_action.triggered.connect(self._clear_recent_paths)

    def _remember_recent_path(self, path: str) -> None:
        path = os.path.abspath(path)
        paths = [p for p in self.config.get("recent_paths", []) if isinstance(p, str)]
        paths = [p for p in paths if os.path.normcase(os.path.abspath(p)) != os.path.normcase(path)]
        paths.insert(0, path)
        self.config["recent_paths"] = paths[:12]
        self._refresh_recent_menu()

    def _toggle_recent_pin(self, path: str) -> None:
        path = os.path.abspath(path)
        key = os.path.normcase(path)
        pinned = [p for p in self.config.get("recent_pinned", []) if isinstance(p, str)]
        if key in {os.path.normcase(os.path.abspath(p)) for p in pinned}:
            pinned = [p for p in pinned if os.path.normcase(os.path.abspath(p)) != key]
        else:
            pinned.insert(0, path)
        self.config["recent_pinned"] = pinned[:12]
        self._remember_recent_path(path)
        save_config(self.config)

    def _remove_recent_path(self, path: str) -> None:
        key = os.path.normcase(os.path.abspath(path))
        self.config["recent_paths"] = [
            p for p in self.config.get("recent_paths", [])
            if isinstance(p, str) and os.path.normcase(os.path.abspath(p)) != key
        ]
        self.config["recent_pinned"] = [
            p for p in self.config.get("recent_pinned", [])
            if isinstance(p, str) and os.path.normcase(os.path.abspath(p)) != key
        ]
        self._refresh_recent_menu()
        save_config(self.config)

    def _clear_recent_paths(self) -> None:
        self.config["recent_paths"] = []
        self.config["recent_pinned"] = []
        self._refresh_recent_menu()
        save_config(self.config)

    def _refresh_slideshow_interval_menu(self) -> None:
        self.slideshow_interval_menu.clear()
        current = self.slideshow_timer.interval()
        for seconds in (3, 5, 10, 30):
            action = self.slideshow_interval_menu.addAction(self._t("seconds", seconds=seconds))
            action.setCheckable(True)
            action.setChecked(current == seconds * 1000)
            action.triggered.connect(lambda checked=False, s=seconds: self._set_slideshow_interval(s))

    def _set_slideshow_interval(self, seconds: int) -> None:
        interval = max(1, int(seconds)) * 1000
        was_active = self.slideshow_timer.isActive()
        self.slideshow_timer.setInterval(interval)
        self.config["slideshow_interval_ms"] = interval
        self._refresh_slideshow_interval_menu()
        if was_active:
            self.slideshow_timer.start()
            if self.model is not None and self.current_index >= 0:
                item = self.model.page(self.current_index)
                self._set_page_status(f"{self.current_index + 1} / {len(self.model)}   {item.display_name}")
        save_config(self.config)

    def _cache_rendered_image(self, index: int, qimg: QImage) -> None:
        if index in self.render_cache:
            self.render_cache.pop(index, None)
            self.render_cache_bytes.pop(index, None)
        self.render_cache[index] = qimg
        bytes_per_line = qimg.bytesPerLine() if not qimg.isNull() else 0
        self.render_cache_bytes[index] = max(1, bytes_per_line * max(1, qimg.height()))
        if sum(self.render_cache_bytes.values()) <= RENDER_CACHE_LIMIT_BYTES:
            return
        keep = set(range(max(0, self.current_index - 6), self.current_index + 13))
        for key in list(self.render_cache.keys()):
            if sum(self.render_cache_bytes.values()) <= RENDER_CACHE_LIMIT_BYTES:
                break
            if key not in keep:
                self.render_cache.pop(key, None)
                self.render_cache_bytes.pop(key, None)

    def _render_page_image(self, index: int) -> QImage:
        if self.model is None:
            return make_error_qimage("No document")
        cached = self.render_cache.get(index)
        if cached is not None:
            return cached
        qimg = self.model.render_image(index)
        self._cache_rendered_image(index, qimg)
        return qimg

    def _apply_rotation(self, qimg: QImage) -> QImage:
        angle = self.rotation_degrees % 360
        if angle == 0 or qimg.isNull():
            return qimg
        return qimg.transformed(QTransform().rotate(angle), Qt.TransformationMode.SmoothTransformation)

    def _render_display_image(self, index: int) -> QImage:
        if self.model is None:
            return make_error_qimage("No document")
        left = self._render_page_image(index)
        qimg = left
        if self.double_page_action.isChecked() and index + 1 < len(self.model):
            right = self._render_page_image(index + 1)
            qimg = combine_images_side_by_side(left, right)
        return self._apply_rotation(qimg)

    def _required_display_indices(self, index: int) -> List[int]:
        if self.model is None:
            return []
        indices = [index]
        if self.double_page_action.isChecked() and index + 1 < len(self.model):
            indices.append(index + 1)
        return indices

    def _display_image_ready(self, index: int) -> bool:
        return all(i in self.render_cache for i in self._required_display_indices(index))

    def _preview_page_image(self, index: int) -> QImage:
        cached_thumb = self.thumb_loaded.get(index)
        if cached_thumb is not None and not cached_thumb.isNull():
            viewport = self.canvas.viewport().size()
            return cached_thumb.scaled(
                viewport,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        size = self.canvas.viewport().size()
        width = max(320, size.width())
        height = max(240, size.height())
        return make_error_qimage(f"Loading page {index + 1}...", QSize(width, height))

    def _preview_display_image(self, index: int) -> QImage:
        left = self._preview_page_image(index)
        qimg = left
        if self.model is not None and self.double_page_action.isChecked() and index + 1 < len(self.model):
            qimg = combine_images_side_by_side(left, self._preview_page_image(index + 1))
        return self._apply_rotation(qimg)

    def _schedule_render_indices(self, indices: List[int], priority: int = 0) -> None:
        if self.model is None:
            return
        for index in indices:
            if index < 0 or index >= len(self.model):
                continue
            if index in self.render_cache or index in self.render_running:
                continue
            self.render_running.add(index)
            worker = RenderWorker(self.model, index)
            worker.signals.finished.connect(self.on_render_preloaded)
            self.render_pool.start(worker, priority)

    def _schedule_render_preload(self) -> None:
        if self.model is None or self.current_index < 0:
            return
        step = 2 if self.double_page_action.isChecked() else 1
        candidates = [
            self.current_index + 1,
            self.current_index + step,
            self.current_index + step + 1,
            self.current_index + step + 2,
            self.current_index + step + 3,
            self.current_index - 1,
            self.current_index - 2,
        ]
        self._schedule_render_indices(candidates, priority=-1)

    @Slot(str, int, QImage, str)
    def on_render_preloaded(self, session_id: str, index: int, qimg: QImage, error: str) -> None:
        if self.model is None or session_id != self.model.session_id:
            return
        self.render_running.discard(index)
        if not error and 0 <= index < len(self.model):
            self._cache_rendered_image(index, qimg)
        if (
            self._pending_display_index is not None
            and self._pending_display_index == self.current_index
            and self._display_image_ready(self._pending_display_index)
        ):
            pending = self._pending_display_index
            self._pending_display_index = None
            self.show_page(pending)

    def _set_double_page_view(self, enabled: bool, save: bool = True) -> None:
        self.double_page_action.setChecked(enabled)
        self.config["double_page_view"] = enabled
        if self.model is not None and self.current_index >= 0:
            self.show_page(self.current_index)
        if save:
            save_config(self.config)

    def toggle_double_page_view(self) -> None:
        self._set_double_page_view(not self.double_page_action.isChecked())

    def rotate_current(self, delta: int) -> None:
        self.rotation_degrees = (self.rotation_degrees + delta) % 360
        self.config["rotation_degrees"] = self.rotation_degrees
        if self.model is not None and self.current_index >= 0:
            self.show_page(self.current_index)
        save_config(self.config)

    def _set_slideshow_running(self, running: bool) -> None:
        self.slideshow_action.setChecked(running)
        if running:
            if self.model is None:
                self.slideshow_action.setChecked(False)
                return
            self.slideshow_timer.start()
            if self.model is not None and self.current_index >= 0:
                item = self.model.page(self.current_index)
                self._set_page_status(f"{self.current_index + 1} / {len(self.model)}   {item.display_name}")
            else:
                self.status_label.setText(self._t("slideshow_started"))
        else:
            self.slideshow_timer.stop()
            if self.model is not None and self.current_index >= 0:
                item = self.model.page(self.current_index)
                self._set_page_status(f"{self.current_index + 1} / {len(self.model)}   {item.display_name}")
            else:
                self.status_label.setText(self._t("slideshow_stopped"))

    def toggle_slideshow(self) -> None:
        self._set_slideshow_running(not self.slideshow_action.isChecked())

    def _advance_slideshow(self) -> None:
        if self.model is None:
            self._set_slideshow_running(False)
            return
        step = 2 if self.double_page_action.isChecked() else 1
        next_index = self.current_index + step
        if next_index >= len(self.model):
            self._set_slideshow_running(False)
            return
        self.show_page(next_index)

    def reset_settings(self) -> None:
        answer = QMessageBox.question(
            self,
            self._t("reset_settings"),
            self._t("reset_prompt"),
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        keep_recent_dir = self.config.get("last_dir", str(Path.home()))
        self.config.clear()
        self.config.update(default_config())
        self.config["last_dir"] = keep_recent_dir
        self.config["bookmarks"] = {}
        self.config["recent_paths"] = []
        self.config["recent_pinned"] = []
        self.rotation_degrees = 0
        self.double_page_action.setChecked(False)
        self.slide_action.setChecked(True)
        self.touch_action.setChecked(False)
        self._set_language(self.language)
        self.slideshow_timer.setInterval(5000)
        self._set_slideshow_running(False)
        self._refresh_recent_menu()
        self._refresh_slideshow_interval_menu()
        self.canvas.reset_to_fit_mode()
        if self.model is not None and self.current_index >= 0:
            self.show_page(self.current_index)
        save_config(self.config)

    def open_file_dialog(self) -> None:
        last_dir = self.config.get("last_dir") or str(Path.home())
        if self.language == "en":
            file_filter = (
                "Supported Files (*.jpg *.jpeg *.png *.bmp *.gif *.webp *.heic *.heif *.tif *.tiff *.avif *.pdf *.zip *.cbz);;"
                "Images (*.jpg *.jpeg *.png *.bmp *.gif *.webp *.heic *.heif *.tif *.tiff *.avif);;"
                "PDF (*.pdf);;"
                "Archives (*.zip *.cbz);;"
                "All Files (*.*)"
            )
        else:
            file_filter = (
                "지원 파일 (*.jpg *.jpeg *.png *.bmp *.gif *.webp *.heic *.heif *.tif *.tiff *.avif *.pdf *.zip *.cbz);;"
                "이미지 (*.jpg *.jpeg *.png *.bmp *.gif *.webp *.heic *.heif *.tif *.tiff *.avif);;"
                "PDF (*.pdf);;"
                "압축 파일 (*.zip *.cbz);;"
                "모든 파일 (*.*)"
            )
        path, _ = QFileDialog.getOpenFileName(self, self._t("open_file"), last_dir, file_filter)
        if path:
            self.config["last_dir"] = str(Path(path).parent)
            self.open_path(path)

    def open_folder_dialog(self) -> None:
        last_dir = self.config.get("last_dir") or str(Path.home())
        path = QFileDialog.getExistingDirectory(self, self._t("open_folder"), last_dir)
        if path:
            self.config["last_dir"] = path
            self.open_path(path)

    def open_path(self, path: str) -> None:
        if self._loading_document:
            return
        path = os.path.abspath(path)
        self._loading_document = True
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        self.status_label.setText(self._t("loading"))
        QApplication.processEvents()

        old_model = self.model
        try:
            self._remember_current_page()
            model, initial_index = build_model_from_path(path)
            if len(model) == 0:
                model.close()
                raise RuntimeError("열 수 있는 이미지 또는 PDF 페이지가 없습니다.")

            if old_model is not None:
                old_model.close()

            self.model = model
            bookmark = self.config.get("bookmarks", {}).get(model.root_path)
            if bookmark is not None and initial_index == 0:
                try:
                    initial_index = max(0, min(len(model) - 1, int(bookmark)))
                except Exception:
                    pass

            self.thumb_loaded.clear()
            self.thumb_running.clear()
            self.thumb_icons.clear()
            self.render_cache.clear()
            self.render_cache_bytes.clear()
            self.render_running.clear()
            self._pending_display_index = None
            self.populate_thumbnails()
            self.canvas.reset_to_fit_mode()
            self.show_page(initial_index)
            self.setWindowTitle(f"{APP_NAME} - {model.title}")
            self.status_label.setText(self._t("document_pages", title=model.title, count=len(model)))
            self.config["last_dir"] = path if os.path.isdir(path) else str(Path(path).parent)
            self._remember_recent_path(path)
            save_config(self.config)
        except Exception as e:
            if old_model is not None and self.model is old_model:
                pass
            write_crash_log(f"Open failed: {path}\n{traceback.format_exc()}")
            QMessageBox.critical(self, self._t("open_failed_title"), f"{self._t('open_failed')}\n\n{path}\n\n{e}")
            self.status_label.setText(self._t("open_failed"))
        finally:
            QApplication.restoreOverrideCursor()
            self._loading_document = False

    def close_document(self) -> None:
        self._remember_current_page()
        if self.model is not None:
            self.model.close()
        self.model = None
        self.current_index = -1
        self.thumb_list.clear()
        self.thumb_loaded.clear()
        self.thumb_running.clear()
        self.thumb_icons.clear()
        self.render_cache.clear()
        self.render_cache_bytes.clear()
        self.render_running.clear()
        self._pending_display_index = None
        self._set_slideshow_running(False)
        self.image_info_overlay.hide()
        self.canvas.reset_to_fit_mode()
        self.canvas.show_message(self._t("empty_canvas"))
        self.status_label.setText(self._t("ready"))
        self.nav_bar.set_empty_state()
        self.nav_bar.set_thumbnails_checked(self.thumb_action.isChecked())
        self.setWindowTitle(f"{APP_NAME} {APP_VERSION}")

    def _remember_current_page(self) -> None:
        if self.model is None or self.current_index < 0:
            return
        bookmarks = self.config.setdefault("bookmarks", {})
        bookmarks[self.model.root_path] = int(self.current_index)
        if len(bookmarks) > 300:
            for key in list(bookmarks.keys())[: len(bookmarks) - 300]:
                bookmarks.pop(key, None)
        save_config(self.config)

    def populate_thumbnails(self) -> None:
        self.thumb_list.clear()
        if self.model is None:
            return
        placeholder = self.placeholder_icon()
        for idx, item in enumerate(self.model.pages):
            lw_item = QListWidgetItem(placeholder, item.display_name)
            lw_item.setData(Qt.ItemDataRole.UserRole, idx)
            lw_item.setSizeHint(QSize(170, 230))
            self.thumb_list.addItem(lw_item)
        QTimer.singleShot(0, self.schedule_visible_thumbnails)

    def placeholder_icon(self) -> QIcon:
        pix = QPixmap(THUMB_SIZE)
        pix.fill(QColor("#2b2b2b"))
        painter = QPainter(pix)
        painter.setPen(QColor("#666666"))
        painter.drawRect(0, 0, pix.width() - 1, pix.height() - 1)
        painter.end()
        return QIcon(pix)

    def schedule_visible_thumbnails(self) -> None:
        if self.model is None or not self.thumb_action.isChecked():
            return
        viewport = self.thumb_list.viewport().rect().adjusted(-40, -260, 40, 260)
        count = self.thumb_list.count()
        scheduled = 0
        for i in range(count):
            if i in self.thumb_loaded or i in self.thumb_running:
                continue
            item = self.thumb_list.item(i)
            rect = self.thumb_list.visualItemRect(item)
            if rect.isValid() and rect.intersects(viewport):
                self.schedule_thumbnail(i)
                scheduled += 1
                if scheduled >= 40:
                    break

        if self.current_index >= 0:
            for i in range(max(0, self.current_index - 8), min(count, self.current_index + 9)):
                if i not in self.thumb_loaded and i not in self.thumb_running:
                    self.schedule_thumbnail(i)

    def schedule_thumbnail(self, index: int) -> None:
        if self.model is None or index < 0 or index >= len(self.model):
            return
        if index in self.thumb_loaded or index in self.thumb_running:
            return
        self.thumb_running.add(index)
        worker = ThumbnailWorker(self.model, index, THUMB_SIZE)
        worker.signals.finished.connect(self.on_thumbnail_ready)
        self.thumb_pool.start(worker)

    @Slot(str, int, QImage, str)
    def on_thumbnail_ready(self, session_id: str, index: int, qimg: QImage, error: str) -> None:
        if self.model is None or session_id != self.model.session_id:
            return
        self.thumb_running.discard(index)
        if index < 0 or index >= self.thumb_list.count():
            return
        self.thumb_loaded[index] = qimg
        if len(self.thumb_loaded) > THUMB_CACHE_LIMIT:
            for key in list(self.thumb_loaded.keys())[: len(self.thumb_loaded) - THUMB_CACHE_LIMIT]:
                self.thumb_loaded.pop(key, None)
        pix = QPixmap.fromImage(qimg)
        icon = QIcon(pix)
        self.thumb_icons[index] = icon
        item = self.thumb_list.item(index)
        if item is not None:
            item.setIcon(icon)

    def _on_thumb_clicked(self, item: QListWidgetItem) -> None:
        idx = item.data(Qt.ItemDataRole.UserRole)
        if isinstance(idx, int):
            self.show_page(idx)

    def _request_page(self, index: int) -> None:
        if self.model is None:
            return
        index = max(0, min(len(self.model) - 1, index))
        self._page_nav_target = index
        item = self.model.page(index)
        if self.double_page_action.isChecked() and index + 1 < len(self.model):
            self._set_page_status(f"{index + 1}-{index + 2} / {len(self.model)}   {item.display_name}")
        else:
            self._set_page_status(f"{index + 1} / {len(self.model)}   {item.display_name}")
        self._page_nav_timer.start()

    def _flush_page_navigation(self) -> None:
        if self.model is None or self._page_nav_target is None:
            return
        index = self._page_nav_target
        self._page_nav_target = None
        if index != self.current_index:
            self.show_page(index)

    def show_page(self, index: int) -> None:
        if self.model is None:
            return
        if index < 0 or index >= len(self.model):
            return
        self._page_nav_timer.stop()
        self._page_nav_target = None
        old_index = self.current_index
        display_ready = self._display_image_ready(index)
        use_slide = (
            self.slide_action.isChecked()
            and old_index >= 0
            and index != old_index
            and abs(index - old_index) == 1
            and self.canvas.pixmap_item is not None
            and display_ready
        )
        if display_ready:
            QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
            QApplication.processEvents()
        try:
            self.current_index = index
            if display_ready:
                self._pending_display_index = None
                qimg = self._render_display_image(index)
            else:
                self._pending_display_index = index
                qimg = self._preview_display_image(index)
                self._schedule_render_indices(self._required_display_indices(index), priority=10)
            if use_slide:
                self.canvas.slide_to_image(qimg, 1 if index > old_index else -1)
                QTimer.singleShot(220, self._position_canvas_overlays)
            else:
                self.canvas.set_image(qimg)
            QTimer.singleShot(0, self._position_canvas_overlays)
            item = self.model.page(index)
            if self.double_page_action.isChecked() and index + 1 < len(self.model):
                self._set_page_status(f"{index + 1}-{index + 2} / {len(self.model)}   {item.display_name}")
            else:
                self._set_page_status(f"{index + 1} / {len(self.model)}   {item.display_name}")
            self.nav_bar.set_document_state(self.model.title, index, len(self.model))
            self.nav_bar.set_thumbnails_checked(self.thumb_action.isChecked())

            self._updating_thumb_selection = True
            try:
                self.thumb_list.setCurrentRow(index)
                self.thumb_list.scrollToItem(self.thumb_list.item(index), QAbstractItemView.ScrollHint.PositionAtCenter)
            finally:
                self._updating_thumb_selection = False
            self.schedule_visible_thumbnails()
            self._schedule_render_preload()
            if self.image_info_overlay.isVisible():
                QTimer.singleShot(0, self.show_image_info)
        finally:
            if display_ready:
                QApplication.restoreOverrideCursor()

    def next_page(self) -> None:
        if self.model is None:
            return
        step = 2 if self.double_page_action.isChecked() else 1
        base = self._page_nav_target if self._page_nav_target is not None else self.current_index
        if base < len(self.model) - 1:
            self._request_page(min(len(self.model) - 1, base + step))

    def prev_page(self) -> None:
        if self.model is None:
            return
        step = 2 if self.double_page_action.isChecked() else 1
        base = self._page_nav_target if self._page_nav_target is not None else self.current_index
        if base > 0:
            self._request_page(max(0, base - step))

    def first_page(self) -> None:
        if self.model is not None:
            self.show_page(0)

    def last_page(self) -> None:
        if self.model is not None:
            self.show_page(len(self.model) - 1)

    def zoom_in(self) -> None:
        self.canvas.apply_zoom(1.2)
        self.status_label.setText(f"{self._t('zoom_in_status')}   [{self._view_state_text()}]")

    def zoom_out(self) -> None:
        self.canvas.apply_zoom(1 / 1.2)
        self.status_label.setText(f"{self._t('zoom_out_status')}   [{self._view_state_text()}]")

    def fit_to_window(self) -> None:
        self.canvas.apply_fit()
        self.status_label.setText(f"{self._t('fit_window_status')}   [{self._view_state_text()}]")

    def fit_width(self) -> None:
        self.canvas.apply_fit_width()
        self.status_label.setText(f"{self._t('fit_width_status')}   [{self._view_state_text()}]")

    def fit_height(self) -> None:
        self.canvas.apply_fit_height()
        self.status_label.setText(f"{self._t('fit_height_status')}   [{self._view_state_text()}]")

    def actual_size(self) -> None:
        self.canvas.apply_actual_size()
        self.status_label.setText(f"100%   [{self._view_state_text()}]")

    def _set_touch_mode(self, enabled: bool, save: bool = True) -> None:
        self.canvas.set_touch_mode(enabled)
        self.touch_action.setChecked(enabled)
        self.config["touch_mode"] = enabled
        if enabled:
            self.status_label.setText(self._t("touch_on"))
        else:
            self.status_label.setText(self._t("touch_off"))
        if save:
            save_config(self.config)

    def toggle_touch_mode(self) -> None:
        self._set_touch_mode(not self.touch_action.isChecked())

    def _set_slide_transition(self, enabled: bool, save: bool = True) -> None:
        self.slide_action.setChecked(enabled)
        self.config["slide_transition"] = enabled
        self.status_label.setText(self._t("slide_on") if enabled else self._t("slide_off"))
        if save:
            save_config(self.config)

    def toggle_slide_transition(self) -> None:
        self._set_slide_transition(not self.slide_action.isChecked())

    def _set_thumbnails_visible(self, visible: bool) -> None:
        self.thumb_list.setVisible(visible)
        self.thumb_action.setChecked(visible)
        self.config["show_thumbnails"] = visible
        self.nav_bar.set_thumbnails_checked(visible)
        if visible:
            self.splitter.setSizes([230, max(600, self.width() - 230)])
            QTimer.singleShot(0, self.schedule_visible_thumbnails)
        QTimer.singleShot(0, self._position_navigation_bar)
        save_config(self.config)

    def toggle_thumbnails(self) -> None:
        self._set_thumbnails_visible(not self.thumb_action.isChecked())

    def toggle_fullscreen(self) -> None:
        if self.isFullScreen():
            self.showNormal()
            self.menuBar().show()
            self.status.show()
            self.nav_bar.set_fullscreen_active(False)
        else:
            self.showFullScreen()
            self.menuBar().hide()
            self.status.hide()
            self.nav_bar.set_fullscreen_active(True)
        QTimer.singleShot(0, self._position_navigation_bar)
        QTimer.singleShot(0, self._position_worship_timer)

    def escape_action(self) -> None:
        if self.isFullScreen():
            self.toggle_fullscreen()
        else:
            self.close_document()

    def showEvent(self, event):
        super().showEvent(event)
        QTimer.singleShot(0, self._position_navigation_bar)
        QTimer.singleShot(0, self._position_worship_timer)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        QTimer.singleShot(0, self._position_navigation_bar)
        QTimer.singleShot(0, self._position_worship_timer)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            for url in event.mimeData().urls():
                path = url.toLocalFile()
                if path and (
                    os.path.isdir(path)
                    or Path(path).suffix.lower() in SUPPORTED_EXTS
                    or sniff_file_kind(path) in ("image", "pdf")
                ):
                    event.acceptProposedAction()
                    return
        event.ignore()

    def dropEvent(self, event):
        if not event.mimeData().hasUrls():
            return
        for url in event.mimeData().urls():
            path = url.toLocalFile()
            if path:
                self.open_path(path)
                event.acceptProposedAction()
                return

    def closeEvent(self, event):
        self._remember_current_page()
        if self.model is not None:
            self.model.close()
        self._save_window_state()
        event.accept()


def check_runtime_dependencies(parent=None) -> bool:
    missing = []
    if not HAS_PIL:
        missing.append("Pillow")
    if not HAS_FITZ:
        missing.append("PyMuPDF")
    if missing:
        QMessageBox.critical(
            parent,
            "필수 패키지 없음",
            "다음 패키지가 필요합니다.\n\n"
            + "\n".join(f"- {x}" for x in missing)
            + "\n\n설치 예:\n"
            + "pip install PySide6 pillow PyMuPDF pillow-heif",
        )
        return False
    return True


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app_icon = QIcon(str(app_resource_path("jv3.ico")))
    if not app_icon.isNull():
        app.setWindowIcon(app_icon)

    if not check_runtime_dependencies():
        return 1

    initial_path = None
    if len(sys.argv) >= 2:
        candidate = sys.argv[1]
        if os.path.exists(candidate):
            initial_path = candidate

    win = MainWindow(initial_path=initial_path)
    if not app_icon.isNull():
        win.setWindowIcon(app_icon)
    win.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
