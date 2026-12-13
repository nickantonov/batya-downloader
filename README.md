<p align="center">
  <img src="docs/logo.png" alt="Батя Downloader" width="180">
</p>

# Батя Downloader v3.1

> Скачивай YouTube-видео одним кликом. От сына — бате ❤

<p align="center">
  <a href="CHANGELOG.md"><img src="https://img.shields.io/badge/version-3.1.0-blue" alt="Версия 3.1.0"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-GPLv3-green.svg" alt="Лицензия GPLv3"></a>
  <img src="https://img.shields.io/badge/yt--dlp-2026.12.12-555555" alt="yt-dlp 2026.12.12">
  <img src="https://img.shields.io/badge/platform-Windows%20x64-lightgrey" alt="Платформа Windows x64">
</p>

<p align="center">
  <img src="docs/screenshot.png" alt="Батя Downloader v3.1 — тёмная тема, превью загрузилось" width="880">
</p>

---

## Возможности

- **Скачивание видео** с YouTube — вставил ссылку, выбрал качество, нажал кнопку
- **Качество на выбор**: 4K · 1080p · 720p · 480p · MP3
- **Превью** — название ролика и обложка подгружаются автоматически после вставки ссылки
- **Кнопка 📋 и правый клик** — быстрая вставка ссылки из буфера обмена
- **Индикаторы состояния**: 🟡 Жду · 🔴 Качаю · 🟢 Готово
- **Автооткрытие папки** после завершения загрузки
- **Отмена** скачивания в любой момент
- **Самолечение (v3.0)** — если YouTube перестал отдавать видео, программа сама обновляет `yt-dlp` и повторяет загрузку
- **Кнопка 🛠 (Обслуживание)** — меню проверки и ручного обновления `yt-dlp` в один клик
- **Тёмная тема** с поддержкой Light / Dark / Auto
- Тёмный заголовок окна Windows (DWM API)

---

## Что нового в v3.1 и что исправлено

**Главная проблема:** превью не грузилось, а скачивание отдавало не то качество —
виноват был не yt-dlp (даже свежий), а жёсткий список клиентов внутри программы.

- ✅ **Убран принудительный клиент `android`** — в yt-dlp 2026.x YouTube пропускает
  его форматы в SABR-эксперименте: часть видео падало с `No video formats found!`,
  а часть «успешно» качалась в 360p вместо выбранных 1080p/4K. Теперь клиент
  по умолчанию не задаётся — yt-dlp сам выбирает рабочий (`android_vr`),
  явный `android_vr` оставлен второй попыткой при сбое.
- ✅ **Превью больше не зависит от форматов** — метаданные берутся с `process=False`
  (title/thumbnail/duration без обработки форматов), плюс запасной путь через
  oEmbed, если yt-dlp вообще не смог достать информацию.
- ✅ **Обложка грузится независимо** от yt-dlp напрямую с `img.youtube.com`;
  заглушка 120×90 вместо настоящей обложки больше не принимается за превью.
- ✅ **Самолечение теперь работает между запусками** — скачанный свежий yt-dlp
  (`~/.batya_downloader/yt_dlp_live`) активируется при старте, если он новее
  встроенного, а не только в той же сессии после ошибки. Старая копия перед
  распаковкой полностью очищается (раньше оставалась смесь файлов версий).
- ✅ **FFmpeg ищется и в `bin/` рядом с программой**, а не только в бандле/PATH.
- ✅ Включён найденный JS-рантайм (`deno`/`node`) для n-challenge, добавлен
  `noplaylist`, ретраи и расширены распознаваемые ошибки (SABR, format not
  available, таймауты) — повторные попытки и самолечение срабатывают чаще.
- ✅ Ссылки `music.youtube.com`, `/live/`, `/embed/` и `?v=` не первым параметром
  теперь распознаются как YouTube.

📄 Подробный разбор — первопричины, диагностика по клиентам, проверка и
troubleshooting: [docs/CHANGES_v3.1.md](docs/CHANGES_v3.1.md).
История версий: [CHANGELOG.md](CHANGELOG.md).

---

## Что нового в v3.0 и что исправлено

**Главная проблема:** YouTube поменял алгоритмы, и скачивание перестало работать
(ошибка `HTTP 403 Forbidden` для клиента по умолчанию).

Исправления:

- ✅ **Подбор клиентов YouTube** — загрузка идёт через клиенты `android`,
  `android_vr`, `tv_embedded` вместо заблокированного стандартного;
- ✅ **yt-dlp обновлён** до актуальной версии;
- ✅ **Самолечение** — при ошибке на стороне YouTube программа сама обновляет
  `yt-dlp` и повторяет загрузку;
- ✅ **Меню Обслуживания (🛠)** — проверка и ручное обновление `yt-dlp` в один клик;
- ✅ **FFmpeg встроен в .exe** — больше не нужно ставить его в PATH отдельно;
- ✅ **Исправлена светлая тема** — корректная поддержка Light / Dark / Auto;
- ✅ **Новая иконка**;
- ✅ **Исправлена ошибка `libcrypto-3`** — отключено UPX-сжатие DLL, OpenSSL грузится стабильно;
- ✅ Уточнённые сообщения об ошибках (блокировка YouTube, FFmpeg, сеть и т.д.).

---

## Скриншоты

**Тёмная тема, превью подгрузилось:**

<p align="center">
  <img src="docs/screenshot.png" alt="Батя Downloader v3.1 — тёмная тема" width="880">
</p>

**Светлая тема:**

<p align="center">
  <img src="docs/screenshot_light.png" alt="Светлая тема" width="880">
</p>

**Окно обслуживания (проверка/обновление yt-dlp):**

<p align="center">
  <img src="docs/screenshot_heal.png" alt="Окно обслуживания" width="560">
</p>

---

## Установка и запуск

### Готовый .exe (рекомендуется)

Скачай `BatyaDownloader_Setup_V3.1_auto.exe` из раздела Releases и установи.

Или возьми портабл: `BatyaDownloader_Portable_V3.1_auto_x64.zip` — распакуй и запускай без установки.

### Из исходников

**Требования:** Python 3.10+; FFmpeg в PATH либо готовый `bin/ffmpeg.exe` рядом с программой (в релизной сборке FFmpeg уже вшит в .exe)

```bash
pip install -r requirements.txt
python main.py
```

Тесты:

```bash
python -m unittest discover -s tests -v
# сетевые проверки реального YouTube (PowerShell):
# $env:BATYA_NETWORK_TESTS=1; python -m unittest discover -s tests -v
```

### Сборка .exe

```bash
pip install pyinstaller
pyinstaller batya_downloader.spec --clean --noconfirm
```

Инсталлятор (требуется Inno Setup 6):

```bash
build.bat
```

---

## Зависимости

| Библиотека | Назначение |
|---|---|
| `yt-dlp` | Скачивание с YouTube |
| `customtkinter` | Современный UI |
| `Pillow` | Обработка изображений (превью) |
| `FFmpeg` | Конвертация аудио/видео |

---

## Структура проекта

```
batya_downloader/
├── main.py                  # Точка входа
├── ui.py                    # Интерфейс (BatyaApp + окно Обслуживания)
├── downloader.py            # Логика загрузки (yt-dlp)
├── self_heal.py             # Самолечение: проверка/обновление yt-dlp
├── widgets.py               # Кастомные виджеты (Canvas)
├── batya_downloader.spec    # PyInstaller конфиг
├── CHANGELOG.md             # история версий
├── installer.iss            # Inno Setup скрипт
├── build.bat                # Скрипт сборки
├── requirements.txt
├── tests/
│   └── test_downloader.py   # тесты (оффлайн + сетевые при BATYA_NETWORK_TESTS=1)
├── img/
│   ├── icon.ico
│   └── yarlik_progi.png
└── docs/
    ├── CHANGES_v3.1.md      # подробный разбор исправлений v3.1
    ├── logo.png             # уменьшенный логотип для README
    ├── screenshot.png       # тёмная тема + загруженное превью
    ├── screenshot_light.png # светлая тема
    └── screenshot_heal.png  # окно обслуживания
```

---

## Лицензия

Copyright © 2026 Borodachamba Studio by Nick Antonov.

Программа распространяется под лицензией **GNU General Public License v3**
(GPLv3): можно бесплатно использовать, распространять, копировать и изменять
программу и её исходный код при условии сохранения тех же свобод для всех
получателей. Полный текст лицензии — в файле [LICENSE](LICENSE)
(также см. https://www.gnu.org/licenses/gpl-3.0.html).
