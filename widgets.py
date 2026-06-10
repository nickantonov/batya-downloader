# Батя Downloader — widgets.py  (Custom Canvas Widgets v2.0)
# Copyright © Borodachamba Studio by Nick Antonov. All rights reserved.
#
# Кастомные виджеты с WOW-эффектами: градиентная кнопка, градиентный прогресс,
# LED с glow-эффектом, фоновая текстура окна.

import tkinter as tk
import math


# ── Палитра (должна совпадать с ui.py) ────────────────────────────────────────
BG      = "#0D0F1A"
CARD    = "#141824"
ACCENT  = "#06B6D4"   # бирюза
ACCENT2 = "#3B82F6"   # синий
BORDER  = "#1E3A4A"
TEXT    = "#F1F5F9"
OFF_LED = "#1E2A35"


def _hex_to_rgb(h: str):
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _lerp_color(c1: str, c2: str, t: float) -> str:
    r1, g1, b1 = _hex_to_rgb(c1)
    r2, g2, b2 = _hex_to_rgb(c2)
    r = int(r1 + (r2 - r1) * t)
    g = int(g1 + (g2 - g1) * t)
    b = int(b1 + (b2 - b1) * t)
    return f"#{r:02X}{g:02X}{b:02X}"


def _draw_rounded_rect(canvas: tk.Canvas, x1, y1, x2, y2, r, **kwargs):
    """Рисует скруглённый прямоугольник на Canvas через polygon."""
    pts = [
        x1 + r, y1,
        x2 - r, y1,
        x2, y1,
        x2, y1 + r,
        x2, y2 - r,
        x2, y2,
        x2 - r, y2,
        x1 + r, y2,
        x1, y2,
        x1, y2 - r,
        x1, y1 + r,
        x1, y1,
    ]
    return canvas.create_polygon(pts, smooth=True, **kwargs)


# ─────────────────────────────────────────────────────────────────────────────
#  GradientButton
# ─────────────────────────────────────────────────────────────────────────────

class GradientButton(tk.Canvas):
    """Кнопка с горизонтальным градиентом ACCENT→ACCENT2, скруглённые углы."""

    _COLOR_A  = ACCENT
    _COLOR_B  = ACCENT2
    _COLOR_AH = "#22D3EE"   # hover — чуть ярче бирюза
    _COLOR_BH = "#60A5FA"   # hover синий
    _RADIUS   = 16
    _STRIPS   = 80          # количество полосок для градиента

    def __init__(self, parent, text: str, command=None,
                 height: int = 56, **kwargs):
        super().__init__(
            parent,
            height=height,
            bd=0, highlightthickness=0,
            bg=BG,
            cursor="hand2",
            **kwargs,
        )
        self._text    = text
        self._command = command
        self._height  = height
        self._hover   = False

        self.bind("<Configure>",    self._redraw)
        self.bind("<Enter>",        self._on_enter)
        self.bind("<Leave>",        self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)

    # ── рисование ─────────────────────────────────────────────────────────────

    def _redraw(self, _event=None):
        self.delete("all")
        w = self.winfo_width()
        h = self._height
        r = self._RADIUS
        c1 = self._COLOR_AH if self._hover else self._COLOR_A
        c2 = self._COLOR_BH if self._hover else self._COLOR_B

        # Фоновая заглушка (тёмная), чтобы не просвечивал BG по краям дуг
        self.create_rectangle(0, 0, w, h, fill=BG, outline="")

        # Градиент — n вертикальных полосок
        n = self._STRIPS
        for i in range(n):
            t  = i / n
            x1 = int(w * i / n)
            x2 = int(w * (i + 1) / n) + 1
            color = _lerp_color(c1, c2, t)
            self.create_rectangle(x1, 0, x2, h, fill=color, outline="")

        # Скругление углов: сначала закрываем угловой квадрат фоном,
        # затем восстанавливаем дугу нужным цветом градиента
        self._clip_corners(w, h, r, c1, c2)

        # Текст
        self.create_text(
            w // 2, h // 2,
            text=self._text,
            font=("Segoe UI", 15, "bold"),
            fill=TEXT,
        )

    def _clip_corners(self, w, h, r, c1, c2):
        """Правильное скругление: квадрат→фон, потом дуга→градиент."""
        bg = BG
        # Верхний левый
        self.create_rectangle(0, 0, r, r, fill=bg, outline="")
        self.create_arc(0, 0, r * 2, r * 2, start=90, extent=90,
                        fill=c1, outline=c1, style="pieslice")
        # Верхний правый
        self.create_rectangle(w - r, 0, w, r, fill=bg, outline="")
        self.create_arc(w - r * 2, 0, w, r * 2, start=0, extent=90,
                        fill=c2, outline=c2, style="pieslice")
        # Нижний левый
        self.create_rectangle(0, h - r, r, h, fill=bg, outline="")
        self.create_arc(0, h - r * 2, r * 2, h, start=180, extent=90,
                        fill=c1, outline=c1, style="pieslice")
        # Нижний правый
        self.create_rectangle(w - r, h - r, w, h, fill=bg, outline="")
        self.create_arc(w - r * 2, h - r * 2, w, h, start=270, extent=90,
                        fill=c2, outline=c2, style="pieslice")

    # ── события ───────────────────────────────────────────────────────────────

    def _on_enter(self, _e):
        self._hover = True
        self._redraw()

    def _on_leave(self, _e):
        self._hover = False
        self._redraw()

    def _on_press(self, _e):
        pass

    def _on_release(self, _e):
        if self._command:
            self._command()

    # ── публичный API ─────────────────────────────────────────────────────────

    def configure(self, **kwargs):
        if "state" in kwargs:
            state = kwargs.pop("state")
            if state == "disabled":
                self._COLOR_A = "#065F7A"
                self._COLOR_B = "#1D4ED8"
                self.unbind("<ButtonRelease-1>")
                self.configure(cursor="arrow")
            else:
                self._COLOR_A = ACCENT
                self._COLOR_B = ACCENT2
                self.bind("<ButtonRelease-1>", self._on_release)
                self.configure(cursor="hand2")
            self._redraw()
        if "text" in kwargs:
            self._text = kwargs.pop("text")
            self._redraw()
        super().configure(**kwargs)

    def set_bg(self, bg: str):
        """Обновить фоновый цвет (для смены темы)."""
        global BG  # noqa: PLW0603
        self._clip_bg = bg
        self._redraw()


# ─────────────────────────────────────────────────────────────────────────────
#  GradientProgressBar
# ─────────────────────────────────────────────────────────────────────────────

class GradientProgressBar(tk.Canvas):
    """Прогресс-бар с градиентом ACCENT→ACCENT2, скруглённые концы."""

    _TRACK  = "#1E2235"
    _RADIUS = 7
    _STRIPS = 120

    def __init__(self, parent, height: int = 14, **kwargs):
        super().__init__(
            parent,
            height=height,
            bd=0, highlightthickness=0,
            bg=BG,
            **kwargs,
        )
        self._height   = height
        self._progress = 0.0   # 0.0 .. 1.0
        self.bind("<Configure>", self._redraw)

    def set(self, value: float):
        """Установить прогресс 0.0–1.0."""
        self._progress = max(0.0, min(1.0, value))
        self._redraw()

    def _redraw(self, _event=None):
        self.delete("all")
        w = self.winfo_width()
        h = self._height
        r = self._RADIUS
        if w <= 0:
            return

        # Трек (тёмный)
        _draw_rounded_rect(self, 0, 0, w, h, r,
                           fill=self._TRACK, outline="")

        # Заполненная часть
        fill_w = int(w * self._progress)
        if fill_w > r * 2:
            n = self._STRIPS
            for i in range(n):
                t  = i / n
                x1 = int(fill_w * i / n)
                x2 = int(fill_w * (i + 1) / n) + 1
                color = _lerp_color(ACCENT, ACCENT2, t)
                self.create_rectangle(x1, 0, x2, h, fill=color, outline="")

            # Скруглённые концы поверх
            # Левый конец
            self.create_arc(0, 0, r * 2, h, start=90, extent=180,
                            fill=ACCENT, outline=ACCENT)
            # Правый конец заполнения
            end_color = _lerp_color(ACCENT, ACCENT2, fill_w / w)
            self.create_arc(fill_w - r * 2, 0, fill_w, h,
                            start=270, extent=180,
                            fill=end_color, outline=end_color)

        elif fill_w > 0:
            self.create_oval(0, 0, fill_w, h, fill=ACCENT, outline="")

        # Уголки трека скруглить (стереть)
        self.create_arc(0, 0, r * 2, h, start=90, extent=180,
                        fill=self._TRACK, outline=self._TRACK)
        self.create_arc(w - r * 2, 0, w, h, start=270, extent=180,
                        fill=self._TRACK, outline=self._TRACK)
        self.create_rectangle(0, 0, r, h,
                               fill=self._TRACK, outline="")
        self.create_rectangle(w - r, 0, w, h,
                               fill=self._TRACK, outline="")
        # Перерисуем скруглённые края трека правильно
        self.create_arc(0, 0, r * 2, h, start=90, extent=180,
                        fill=self._TRACK, outline=self._TRACK)
        self.create_arc(w - r * 2, 0, w, h, start=270, extent=180,
                        fill=self._TRACK, outline=self._TRACK)


# ─────────────────────────────────────────────────────────────────────────────
#  GlowLED
# ─────────────────────────────────────────────────────────────────────────────

class GlowLED(tk.Canvas):
    """Светодиод с glow-ореолом через Canvas oval."""

    _SIZE   = 18   # диаметр основного кружка
    _GLOW   = 10   # радиус glow-ореола вокруг

    def __init__(self, parent, **kwargs):
        total = self._SIZE + self._GLOW * 2
        super().__init__(
            parent,
            width=total, height=total,
            bd=0, highlightthickness=0,
            bg=BG,
            **kwargs,
        )
        self._color  = None
        self._active = False
        self._draw_off()

    def _draw_off(self):
        self.delete("all")
        g = self._GLOW
        s = self._SIZE
        cx = g + s // 2
        cy = g + s // 2
        # Только тёмный кружок
        self.create_oval(g, g, g + s, g + s, fill=OFF_LED, outline="")

    def _draw_on(self, color: str):
        self.delete("all")
        g  = self._GLOW
        s  = self._SIZE
        cx = g + s // 2
        cy = g + s // 2

        # Glow-ореолы (несколько концентрических, затухающих)
        r1, g1, b1 = _hex_to_rgb(color)
        for i in range(self._GLOW, 0, -1):
            alpha_t = i / self._GLOW          # 1.0 → 0.0
            # Смешиваем цвет со фоном
            br, bg_, bb = _hex_to_rgb(BG)
            cr = int(br + (r1 - br) * alpha_t * 0.5)
            cg = int(bg_ + (g1 - bg_) * alpha_t * 0.5)
            cb = int(bb + (b1 - bb) * alpha_t * 0.5)
            glow_c = f"#{cr:02X}{cg:02X}{cb:02X}"
            pad = self._GLOW - i
            self.create_oval(pad, pad,
                             pad + s + i * 2,
                             pad + s + i * 2,
                             fill=glow_c, outline="")

        # Основной кружок
        self.create_oval(g, g, g + s, g + s, fill=color, outline="")

        # Блик (highlight) — белый маленький эллипс в верхнем левом
        self.create_oval(
            g + 3, g + 2,
            g + s // 2, g + s // 2,
            fill="#FFFFFF", outline="", stipple="gray50",
        )

    def set_state(self, active: bool, color: str = "#22C55E"):
        self._active = active
        self._color  = color
        if active:
            self._draw_on(color)
        else:
            self._draw_off()

    def set_bg(self, bg: str):
        self.configure(bg=bg)
        if self._active:
            self._draw_on(self._color)
        else:
            self._draw_off()


# ─────────────────────────────────────────────────────────────────────────────
#  BackgroundTexture
# ─────────────────────────────────────────────────────────────────────────────

class BackgroundTexture(tk.Canvas):
    """Фоновый холст с едва видимыми концентрическими скруглёнными прямоугольниками."""

    _RINGS   = 5
    _STEP    = 40   # пикселей между кольцами
    _COLOR   = "#1A1D2E"

    def __init__(self, parent, **kwargs):
        super().__init__(
            parent,
            bd=0, highlightthickness=0,
            bg=BG,
            **kwargs,
        )
        self.bind("<Configure>", self._redraw)

    def _redraw(self, _event=None):
        self.delete("all")
        w = self.winfo_width()
        h = self.winfo_height()
        if w <= 0 or h <= 0:
            return
        cx, cy = w // 2, h // 2
        for i in range(1, self._RINGS + 1):
            pad = i * self._STEP
            x1 = cx - pad
            y1 = cy - pad
            x2 = cx + pad
            y2 = cy + pad
            r  = min(pad, 30)
            _draw_rounded_rect(
                self, x1, y1, x2, y2, r,
                fill="", outline=self._COLOR,
                width=1,
            )
