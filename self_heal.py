# Батя Downloader — self_heal.py
# Copyright © Borodachamba Studio by Nick Antonov. All rights reserved.
#
# Самолечение: проверка и обновление yt-dlp прямо из приложения.
# YouTube часто меняет свои алгоритмы, из-за чего устаревший yt-dlp
# перестаёт скачивать. Этот модуль умеет скачать свежий yt-dlp с PyPI
# и подключить его без переустановки программы.

import io
import json
import os
import re
import sys
import zipfile
import urllib.request

PYPI_JSON_URL = "https://pypi.org/pypi/yt-dlp/json"
UA = "BatyaDownloader/2.0 (self-heal)"

PKG_DIR_NAME = "yt_dlp_live"


def _user_dir() -> str:
    base = os.path.join(os.path.expanduser("~"), ".batya_downloader")
    try:
        os.makedirs(base, exist_ok=True)
        return base
    except Exception:
        return os.path.join(os.environ.get("TEMP", "."), "batya_downloader")


def user_pkg_dir() -> str:
    return os.path.join(_user_dir(), PKG_DIR_NAME)


def current_version() -> str:
    import yt_dlp
    return getattr(yt_dlp.version, "__version__", "?")


def _key(v: str) -> tuple:
    parts = []
    for token in str(v).split("."):
        m = re.match(r"\d+", token)
        parts.append(int(m.group()) if m else -1)
    return tuple(parts)


def compare(current: str, latest: str) -> bool:
    """True, если latest новее, чем current."""
    return _key(latest) > _key(current)


def _pypi_payload() -> dict:
    req = urllib.request.Request(PYPI_JSON_URL, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.load(resp)


def get_latest_version() -> str:
    return _pypi_payload()["info"]["version"]


def _wheel_url(payload: dict):
    for f in payload.get("urls", []):
        if f.get("packagetype") == "bdist_wheel" and f["filename"].endswith(".whl"):
            return f["url"]
    return None


def is_outdated() -> bool:
    return compare(current_version(), get_latest_version())


def _download(url: str, dest: str, status_cb=None) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as resp:
        total = int(resp.headers.get("Content-Length") or 0)
        got = 0
        with open(dest, "wb") as f:
            while True:
                chunk = resp.read(1024 * 256)
                if not chunk:
                    break
                f.write(chunk)
                got += len(chunk)
                if status_cb:
                    pct = got / total * 100 if total else 0
                    status_cb(f"Скачиваю обновление... {got // 1024} КБ / {total // 1024} КБ" if not total else f"Скачиваю обновление... {pct:.0f}%")


def _purge_yt_dlp_modules() -> None:
    removed = []
    for name in list(sys.modules):
        if name == "yt_dlp" or name.startswith("yt_dlp."):
            removed.append(name)
            del sys.modules[name]
    return removed


def activate(pkg_dir: str) -> str:
    """Подключает распакованный yt-dlp и возвращает его версию."""
    if pkg_dir not in sys.path:
        sys.path.insert(0, pkg_dir)
    _purge_yt_dlp_modules()
    import yt_dlp
    return getattr(yt_dlp.version, "__version__", "?")


def update_yt_dlp(status_cb=None) -> str:
    """Скачивает свежий yt-dlp с PyPI, распаковывает и подключает его.

    status_cb(message) — прогресс для UI.
    Возвращает новую версию, либо None при неудаче.
    """
    if status_cb:
        status_cb("Запрашиваю последнюю версию yt-dlp...")
    payload = _pypi_payload()
    latest = payload["info"]["version"]
    url = _wheel_url(payload)
    if not url:
        raise RuntimeError("Не удалось найти пакет yt-dlp на PyPI")

    pkg_dir = user_pkg_dir()
    os.makedirs(pkg_dir, exist_ok=True)
    whl_path = os.path.join(pkg_dir, "yt_dlp.whl")

    if status_cb:
        status_cb(f"Найдена версия {latest}. Скачиваю...")
    _download(url, whl_path, status_cb)

    if status_cb:
        status_cb("Распаковываю...")
    with zipfile.ZipFile(whl_path) as z:
        z.extractall(pkg_dir)

    try:
        os.remove(whl_path)
    except Exception:
        pass

    new_ver = activate(pkg_dir)
    if status_cb:
        status_cb(f"Готово! yt-dlp обновлён до {new_ver}.")
    return new_ver