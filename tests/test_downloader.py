# -*- coding: utf-8 -*-
"""Тесты Батя Downloader.

Оффлайн-тесты запускаются всегда:
    python -m unittest discover -s tests -v

Сетевые тесты (реальный YouTube) — только с флагом окружения:
    set BATYA_NETWORK_TESTS=1   (cmd) / $env:BATYA_NETWORK_TESTS=1  (PowerShell)
    python -m unittest discover -s tests -v
"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import downloader  # noqa: E402

NETWORK = os.environ.get("BATYA_NETWORK_TESTS") == "1"
needs_network = unittest.skipUnless(NETWORK, "нужен BATYA_NETWORK_TESTS=1")


class TestUrls(unittest.TestCase):
    def test_valid(self):
        for url in (
            "https://www.youtube.com/watch?v=jNQXAC9IVRw",
            "https://youtu.be/jNQXAC9IVRw",
            "https://www.youtube.com/shorts/jNQXAC9IVRw",
            "https://www.youtube.com/live/jNQXAC9IVRw",
            "https://music.youtube.com/watch?v=jNQXAC9IVRw",
            "https://www.youtube.com/embed/jNQXAC9IVRw",
        ):
            self.assertTrue(downloader.is_valid_youtube_url(url), url)

    def test_invalid(self):
        for url in ("", "https://example.com/video", "hello"):
            self.assertFalse(downloader.is_valid_youtube_url(url), url)


class TestErrors(unittest.TestCase):
    def test_retryable(self):
        # android-клиент в yt-dlp 2026.x: "No video formats found" и SABR.
        self.assertTrue(downloader._retryable_error(
            "ERROR: [youtube] x: No video formats found!"))
        self.assertTrue(downloader._retryable_error(
            "Requested format is not available"))
        self.assertTrue(downloader._retryable_error("HTTP Error 403: Forbidden"))
        self.assertTrue(downloader._retryable_error("Unable to extract ..."))

    def test_not_retryable(self):
        self.assertFalse(downloader._retryable_error("Invalid URL"))

    def test_healable(self):
        self.assertTrue(downloader._healable_error("No video formats found"))
        self.assertTrue(downloader._healable_error("HTTP Error 403"))

    def test_human(self):
        self.assertIn("заблокировал", downloader._human_error("403 Forbidden"))
        self.assertIn("места", downloader._human_error("No space left"))


class TestConfig(unittest.TestCase):
    def test_quality_formats(self):
        for q in ("4k", "1080p", "720p", "480p", "mp3"):
            self.assertIn(q, downloader.QUALITY_FORMATS)

    def test_ffmpeg_resolvable(self):
        path = downloader._ffmpeg_path()
        self.assertTrue(path and os.path.isfile(path), path)

    def test_client_fallbacks_do_not_force_android(self):
        # Регрессия v3.0: первым стоял "android" -> превью падало с
        # "No video formats found", а скачивание отдавало 360p.
        self.assertNotEqual(downloader.YT_CLIENT_FALLBACKS[0], "android")
        self.assertNotIn("android", downloader.YT_CLIENT_FALLBACKS)
        self.assertNotIn("tv_embedded", downloader.YT_CLIENT_FALLBACKS)


class TestExtractVideoId(unittest.TestCase):
    def test_patterns(self):
        try:
            from ui import BatyaApp
        except Exception as e:  # без дисплея/зависимостей тест не применим
            self.skipTest(f"ui import unavailable: {e}")
        ex = BatyaApp._extract_video_id
        vid = "jNQXAC9IVRw"
        self.assertEqual(ex(f"https://www.youtube.com/watch?v={vid}"), vid)
        self.assertEqual(ex(f"https://www.youtube.com/watch?t=5&v={vid}"), vid)
        self.assertEqual(ex(f"https://youtu.be/{vid}"), vid)
        self.assertEqual(ex(f"https://www.youtube.com/shorts/{vid}"), vid)
        self.assertEqual(ex(f"https://www.youtube.com/live/{vid}"), vid)
        self.assertEqual(ex("https://example.com/"), "")


@needs_network
class TestNetwork(unittest.TestCase):
    def test_get_video_info_classic(self):
        # Именно для этого видео старый код падал в превью (клиент android).
        info = downloader.get_video_info(
            "https://www.youtube.com/watch?v=jNQXAC9IVRw")
        self.assertEqual(info["title"], "Me at the zoo")
        self.assertTrue(info["thumbnail"])
        self.assertEqual(info["duration"], 19)

    def test_get_video_info_modern(self):
        info = downloader.get_video_info(
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ")
        self.assertIn("Rick Astley", info["title"])
        self.assertTrue(info["thumbnail"])

    def test_download_short(self):
        with tempfile.TemporaryDirectory() as out:
            done, errors = {}, {}
            downloader.download_video(
                "https://www.youtube.com/watch?v=jNQXAC9IVRw", out,
                quality="480p", heal=False,
                done_callback=lambda fp: done.__setitem__("fp", fp),
                error_callback=lambda m: errors.__setitem__("msg", m),
                cancel_check=lambda: False)
            self.assertEqual(errors, {})
            self.assertTrue(done.get("fp"))
            self.assertGreater(os.path.getsize(done["fp"]), 0)


if __name__ == "__main__":
    unittest.main()
