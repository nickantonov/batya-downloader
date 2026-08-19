# Батя Downloader v3.0

> Скачивай YouTube-видео одним кликом. От сына — бате ❤

![Screenshot](docs/screenshot.png)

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

## Скриншот

![Батя Downloader v3.0](docs/screenshot.png)

---

## Установка и запуск

### Готовый .exe (рекомендуется)

Скачай `BatyaDownloader_Setup_v3.0.exe` из раздела Releases и установи.

Или возьми портабл: `BatyaDownloader_Portable_v3.0_x64.zip` — распакуй и запускай без установки.

### Из исходников

**Требования:** Python 3.10+, FFmpeg в PATH

```bash
pip install -r requirements.txt
python main.py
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
├── installer.iss            # Inno Setup скрипт
├── build.bat                # Скрипт сборки
├── requirements.txt
├── img/
│   ├── icon.ico
│   └── yarlik_progi.png
└── docs/
    └── screenshot.png
```

---

## Лицензия

Copyright © 2026 Borodachamba Studio by Nick Antonov. All rights reserved.

Программа является закрытым проприетарным программным обеспечением.
Любое копирование, распространение или модификация без письменного
разрешения правообладателя запрещены. Подробнее — см. файл [LICENSE](LICENSE).
