# Батя Downloader — downloader.py
# Copyright © Borodachamba Studio by Nick Antonov. All rights reserved.

import os
import sys
import time


def _ffmpeg_path():
    """Возвращает путь к ffmpeg при запуске из EXE, иначе None (ищет в PATH)."""
    if getattr(sys, 'frozen', False):
        return os.path.join(sys._MEIPASS, 'ffmpeg.exe')
    return None


QUALITY_FORMATS = {
    "4k":    "bestvideo[height<=2160][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=2160]+bestaudio/best",
    "1080p": "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=1080]+bestaudio/best",
    "720p":  "bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=720]+bestaudio/best",
    "480p":  "bestvideo[height<=480][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=480]+bestaudio/best",
    "mp3":   "bestaudio/best",
}

# YouTube периодически возвращает HTTP 403 для своего клиента по умолчанию.
# Если передать несколько клиентов списком, yt-dlp смешивает форматы и
# выбранный для скачивания формат снова ловит 403. Поэтому перебираем
# клиентов по одному, пока какой-то не скачает успешно.
YT_CLIENT_FALLBACKS = ["android", "android_vr", "tv_embedded", "default"]


def _yt():
    """Ленивый импорт yt-dlp. Позволяет самолечению подменять библиотеку на лету."""
    import yt_dlp
    return yt_dlp


def _base_options() -> dict:
    opts = {"quiet": True, "no_warnings": True}
    ffmpeg = _ffmpeg_path()
    if ffmpeg:
        opts["ffmpeg_location"] = ffmpeg
    return opts


def is_valid_youtube_url(url: str) -> bool:
    url = url.strip()
    return "youtube.com/watch" in url or "youtu.be/" in url or "youtube.com/shorts" in url


def get_video_info(url: str) -> dict:
    """Возвращает title, thumbnail, duration без скачивания."""
    yt_dlp = _yt()
    opts = {"skip_download": True,
            "extractor_args": {"youtube": {"player_client": [YT_CLIENT_FALLBACKS[0]]}}}
    opts.update(_base_options())
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=False)
        return {
            "title":     info.get("title", ""),
            "thumbnail": info.get("thumbnail", ""),
            "duration":  info.get("duration", 0),
        }


def _retryable_error(msg: str) -> bool:
    """Ошибки, которые может решить переключение клиента YouTube."""
    low = msg.lower()
    return ("403" in msg or "forbidden" in low
            or "unable to download video data" in low
            or "no video formats found" in low
            or "video unavailable" in low
            or "sign in" in low
            or "bot" in low
            or "network" in low or "connection" in low
            or "unable to connect" in low)


def _healable_error(msg: str) -> bool:
    """Ошибки, которые обычно лечит обновление yt-dlp."""
    low = msg.lower()
    return ("403" in msg or "forbidden" in low
            or "unable to download video data" in low
            or "no video formats found" in low
            or "sign in" in low
            or "bot" in low
            or "incomplete yt-dlp" in low)


def _human_error(msg: str) -> str:
    low = msg.lower()
    if "403" in msg or "forbidden" in low:
        return "YouTube временно заблокировал запрос. Повторите попытку позже."
    if "no video formats" in low or "unsupported url" in low or "not a valid url" in low:
        return "Неверная ссылка. Скопируйте адрес со страницы YouTube."
    if "no space" in low or "not enough space" in low:
        return "Недостаточно места на диске."
    if "network" in low or "connection" in low or "unable to connect" in low:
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
                if d["status"] == "downloading" and progress_callback:
                    total = d.get("total_bytes") or d.get("total_bytes_estimate")
                    downloaded = d.get("downloaded_bytes", 0)
                    if total:
                        progress_callback(downloaded / total * 100)

            _done_fired = [False]

            def postprocessor_hook(d):
                if d["status"] == "finished" and done_callback and not _done_fired[0]:
                    _done_fired[0] = True
                    filepath = d.get("info_dict", {}).get("filepath") or output_dir
                    done_callback(filepath)

            ydl_opts = {
                "outtmpl": os.path.join(output_dir, "%(title)s.%(ext)s"),
                "format": fmt,
                "merge_output_format": "mp4",
                "progress_hooks": [yt_hook],
                "postprocessor_hooks": [postprocessor_hook],
                "extractor_args": {"youtube": {"player_client": [client]}},
            }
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