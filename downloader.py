# Батя Downloader — downloader.py
# Copyright © 2026 Borodachamba Studio by Nick Antonov.
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version. See LICENSE in this repository.

import json
import os
import shutil
import sys
import time
import urllib.parse
import urllib.request


def _ffmpeg_path():
    """Путь к ffmpeg.exe: бандл PyInstaller -> bin/ рядом с кодом -> PATH."""
    if getattr(sys, 'frozen', False):
        bundled = os.path.join(sys._MEIPASS, 'ffmpeg.exe')
        if os.path.isfile(bundled):
            return bundled
    here = os.path.dirname(os.path.abspath(__file__))
    for cand in (os.path.join(here, 'bin', 'ffmpeg.exe'),
                 os.path.join(here, 'ffmpeg.exe')):
        if os.path.isfile(cand):
            return cand
    return shutil.which('ffmpeg')


QUALITY_FORMATS = {
    "4k":    "bestvideo[height<=2160][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=2160]+bestaudio/best",
    "1080p": "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=1080]+bestaudio/best",
    "720p":  "bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=720]+bestaudio/best",
    "480p":  "bestvideo[height<=480][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=480]+bestaudio/best",
    "mp3":   "bestaudio/best",
}

# ВАЖНО (проверено на yt-dlp 2026.x): клиент "android" больше НЕ отдаёт
# нормальные форматы. YouTube пропускает его https-форматы в SABR-эксперименте:
#   "Some android client https formats have been skipped as they are missing a URL"
#   -> "No video formats found!" для части видео,
#   -> а для части видео остаётся только muxed 360p (format 18),
#      и приложение «успешно» качает 360p вместо выбранных 1080p/4K.
# Клиент "tv_embedded" в новых версиях вообще помечен unsupported и скипается.
# Поэтому player_client по умолчанию НЕ задаём вовсе: yt-dlp сам выберет
# рабочий фолбэк (сейчас это android_vr). Явный android_vr — только вторая
# попытка, если дефолтная стратегия yt-dlp вдруг не сработала.
YT_CLIENT_FALLBACKS = [None, "android_vr"]

_live_checked = False


def _yt():
    """Ленивый импорт yt-dlp.

    Один раз за запуск: если самолечение ранее скачало свежий yt-dlp в
    ~/.batya_downloader/yt_dlp_live и он новее встроенного/системного —
    подключаем его (activate_if_present). Иначе остаёмся на обычной версии.
    """
    global _live_checked
    if not _live_checked:
        _live_checked = True
        try:
            import self_heal
            self_heal.activate_if_present()
        except Exception:
            pass
    import yt_dlp
    return yt_dlp


def _js_runtimes() -> dict:
    """JS-рантаймы для n-challenge: yt-dlp 2026.x по умолчанию включает
    только deno. Если deno нет, но есть node — включаем и его."""
    runtimes = {}
    for name in ("deno", "node"):
        if shutil.which(name):
            runtimes[name] = {}
    return runtimes


def _base_options() -> dict:
    opts = {"quiet": True, "no_warnings": True,
            "noplaylist": True, "retries": 5, "socket_timeout": 20}
    ffmpeg = _ffmpeg_path()
    if ffmpeg:
        opts["ffmpeg_location"] = ffmpeg
    js = _js_runtimes()
    if js:
        opts["js_runtimes"] = js
    return opts


def is_valid_youtube_url(url: str) -> bool:
    url = url.strip().lower()
    return ("youtube.com/watch" in url or "youtu.be/" in url
            or "youtube.com/shorts" in url or "youtube.com/live/" in url
            or "youtube.com/embed/" in url or "music.youtube.com" in url)


def _oembed_info(url: str):
    """Запасной источник метаданных для превью: oEmbed endpoint YouTube.

    Работает даже когда yt-dlp не смог достать форматы (403/SABR/бот-чек):
    отдаёт title и thumbnail_url. Duration oEmbed не даёт — будет 0.
    """
    try:
        api = ("https://www.youtube.com/oembed?url="
               + urllib.parse.quote(url, safe="") + "&format=json")
        req = urllib.request.Request(api, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.load(resp)
        return {
            "title":     data.get("title", ""),
            "thumbnail": data.get("thumbnail_url", ""),
            "duration":  0,
        }
    except Exception:
        return None


def get_video_info(url: str) -> dict:
    """Возвращает title, thumbnail, duration без скачивания.

    Превью не должно зависеть от доступности форматов: сначала пробуем
    обычную extraction дефолтным клиентом yt-dlp, затем android_vr, и всё
    это с process=False — yt-dlp тогда не обрабатывает/не выбирает форматы
    и не падает с "No video formats found", отдавая title/thumbnail/duration.
    В крайнем случае — oEmbed.
    """
    yt_dlp = _yt()
    last_exc = None
    for client in YT_CLIENT_FALLBACKS:
        opts = {"skip_download": True}
        if client:
            opts["extractor_args"] = {"youtube": {"player_client": [client]}}
        opts.update(_base_options())
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=False, process=False)
            if info:
                entries = info.get("entries")
                if entries:
                    first = next((e for e in entries if e), None)
                    if first:
                        info = first
                return {
                    "title":     info.get("title", ""),
                    "thumbnail": info.get("thumbnail", ""),
                    "duration":  info.get("duration", 0) or 0,
                }
        except Exception as e:
            last_exc = e

    fallback = _oembed_info(url)
    if fallback and (fallback["title"] or fallback["thumbnail"]):
        return fallback
    if last_exc is not None:
        raise last_exc
    raise yt_dlp.utils.DownloadError("Не удалось получить информацию о видео")


def _retryable_error(msg: str) -> bool:
    """Ошибки, которые может решить переключение клиента YouTube / повтор."""
    low = msg.lower()
    return ("403" in msg or "forbidden" in low
            or "unable to download video data" in low
            or "no video formats found" in low
            or "requested format is not available" in low
            or "format is not available" in low
            or "no formats" in low
            or "unable to extract" in low
            or "page needs to be reloaded" in low
            or "sabr" in low
            or "missing a url" in low
            or "video unavailable" in low
            or "sign in" in low
            or "bot" in low
            or "network" in low or "connection" in low
            or "unable to connect" in low
            or "timed out" in low or "timeout" in low)


def _healable_error(msg: str) -> bool:
    """Ошибки, которые обычно лечит обновление yt-dlp."""
    low = msg.lower()
    return ("403" in msg or "forbidden" in low
            or "unable to download video data" in low
            or "no video formats found" in low
            or "requested format is not available" in low
            or "page needs to be reloaded" in low
            or "sabr" in low
            or "sign in" in low
            or "bot" in low
            or "incomplete yt-dlp" in low)


def _human_error(msg: str) -> str:
    low = msg.lower()
    if "403" in msg or "forbidden" in low:
        return "YouTube временно заблокировал запрос. Повторите попытку позже."
    if "no video formats" in low or "requested format is not available" in low \
            or "unsupported url" in low or "not a valid url" in low:
        return "Неверная ссылка или видео недоступно. Скопируйте адрес со страницы YouTube."
    if "no space" in low or "not enough space" in low:
        return "Недостаточно места на диске."
    if "network" in low or "connection" in low or "unable to connect" in low \
            or "timed out" in low or "timeout" in low:
        return "Нет подключения к интернету. Проверьте сеть."
    if "ffmpeg" in low or "postprocessor" in low:
        return "FFmpeg не найден. Переустановите программу."
    return "Ошибка при скачивании. Проверьте ссылку и попробуйте снова."


def download_video(url: str, output_dir: str, quality: str = "1080p",
                   progress_callback=None, done_callback=None,
                   error_callback=None, cancel_check=None,
                   heal=True, status_callback=None):
    """
    Скачивает видео с YouTube.
    progress_callback(percent: float) — вызывается при обновлении прогресса
    done_callback(filepath: str)      — вызывается по завершении
    error_callback(message: str)      — вызывается при ошибке
    heal=True — при ошибке на стороне YouTube сам обновит yt-dlp и повторит
    status_callback(message: str)     — промежуточные сообщения (самолечение)
    """
    fmt = QUALITY_FORMATS.get(quality, QUALITY_FORMATS["1080p"])
    last_msg = ""

    def run_clients() -> None:
        nonlocal last_msg
        yt_dlp = _yt()
        for client in YT_CLIENT_FALLBACKS:
            if cancel_check and cancel_check():
                if error_callback:
                    error_callback("Скачивание отменено.")
                last_msg = ""
                return

            def yt_hook(d):
                if cancel_check and cancel_check():
                    raise yt_dlp.utils.DownloadError("Отменено пользователем")
                if d.get("status") == "downloading" and progress_callback:
                    total = d.get("total_bytes") or d.get("total_bytes_estimate")
                    downloaded = d.get("downloaded_bytes", 0)
                    if total:
                        progress_callback(downloaded / total * 100)

            _done_fired = [False]

            def postprocessor_hook(d):
                if d.get("status") == "finished" and done_callback and not _done_fired[0]:
                    _done_fired[0] = True
                    filepath = (d.get("info_dict") or {}).get("filepath") or output_dir
                    done_callback(filepath)

            ydl_opts = {
                "outtmpl": os.path.join(output_dir, "%(title)s.%(ext)s"),
                "format": fmt,
                "merge_output_format": "mp4",
                "progress_hooks": [yt_hook],
                "postprocessor_hooks": [postprocessor_hook],
            }
            if client:
                ydl_opts["extractor_args"] = {"youtube": {"player_client": [client]}}
                if status_callback:
                    status_callback(f"Пробую другой способ загрузки ({client})...")
            ydl_opts.update(_base_options())

            if quality == "mp3":
                ydl_opts["postprocessors"] = [{
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "192",
                }]
                ydl_opts.pop("merge_output_format", None)

            try:
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    ydl.download([url])
                last_msg = ""
                return
            except yt_dlp.utils.DownloadError as e:
                msg = str(e)
                if "отменено пользователем" in msg.lower():
                    if error_callback:
                        error_callback("Скачивание отменено.")
                    last_msg = ""
                    return
                last_msg = msg
                if not _retryable_error(msg):
                    return
            except Exception as e:
                last_msg = str(e)
                if not _retryable_error(str(e)):
                    return

    run_clients()

    if last_msg and heal and _healable_error(last_msg):
        try:
            import self_heal
            if status_callback:
                status_callback("Ошибка на стороне YouTube. Проверяю обновление yt-dlp...")
            if self_heal.is_outdated():
                if status_callback:
                    status_callback("Найдено обновление yt-dlp. Устанавливаю...")
                new_ver = self_heal.update_yt_dlp(status_callback)
                if new_ver:
                    globals()["_live_checked"] = True
                    if status_callback:
                        status_callback(f"yt-dlp обновлён до {new_ver}. Повторяю скачивание...")
                    run_clients()
        except Exception:
            pass

    # Второй шанс: YouTube часто временно режет первый запрос (403)
    if last_msg and _retryable_error(last_msg):
        if status_callback:
            status_callback("Повторяю попытку через несколько секунд...")
        time.sleep(4)
        run_clients()

    if last_msg and error_callback:
        error_callback(_human_error(last_msg))
