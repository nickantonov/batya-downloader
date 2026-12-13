# Батя Downloader — main.py
# Copyright © 2026 Borodachamba Studio by Nick Antonov.
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version. See LICENSE in this repository.

import os
import sys


def _run_cli():
    """Скрытый CLI-режим для диагностики: python main.py <youtube-url>.
    Скачивает в папку Downloads и пишет журнал в %TEMP%\\batya_cli_debug.txt.
    Запуск без аргументов открывает графический интерфейс.
    """
    args = sys.argv[1:]
    url = next((a for a in args if "youtu" in a.lower()), None)
    if not url:
        return False

    from downloader import download_video

    out = os.path.join(os.path.expanduser("~"), "Downloads")
    log_path = os.path.join(os.environ.get("TEMP", "."), "batya_cli_debug.txt")

    def log(msg):
        try:
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(str(msg) + "\n")
        except Exception:
            pass

    result = {}
    log("=== START url={} ===".format(url))
    download_video(
        url, out, quality="1080p",
        status_callback=log,
        done_callback=lambda fp: result.__setitem__("done", fp),
        error_callback=lambda m: result.__setitem__("err", m),
    )
    log("RESULT " + repr(result))
    return True


if __name__ == "__main__":
    if _run_cli():
        sys.exit(0)
    from ui import BatyaApp
    app = BatyaApp()
    app.mainloop()