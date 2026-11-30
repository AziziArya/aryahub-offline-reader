"""
AryaHub Offline Reader
Copyright © 2026 Arya Azizi | AryaHub
Website: https://aryahub.ir
All Rights Reserved.

Custom widgets: watermark background, status pill, vector icons.
"""
from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRectF, QSize, Qt, QTimer
from PySide6.QtGui import (QColor, QFont, QFontMetrics, QIcon, QPainter, QPainterPath,
                           QPen, QPixmap)
from PySide6.QtWidgets import QWidget

from ..branding import WATERMARK_TEXT

TILE_W, TILE_H, ANGLE = 360, 230, -24  # same tiling/angle as the AryaHub quiz watermark


class WatermarkWidget(QWidget):
    """Opaque background that paints a very faint, rotated, tiled brand watermark.
    Purely decorative: it never intercepts input (children draw above it)."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._bg = QColor("#080c12")
        self._wm = QColor("#ffffff")
        self._tile: QPixmap | None = None
        self.setAttribute(Qt.WA_StyledBackground, False)

    def set_colors(self, bg: str, wm: str) -> None:
        self._bg, self._wm, self._tile = QColor(bg), QColor(wm), None
        self.update()

    def _make_tile(self, dpr: float) -> QPixmap:
        pm = QPixmap(int(TILE_W * dpr), int(TILE_H * dpr))
        pm.setDevicePixelRatio(dpr)
        pm.fill(Qt.transparent)
        p = QPainter(pm)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.TextAntialiasing)
        f = QFont("Segoe UI", 12); f.setBold(True)
        p.setFont(f)
        c = QColor(self._wm); c.setAlphaF(0.05)
        p.setPen(c)
        p.translate(TILE_W / 2, TILE_H / 2)
        p.rotate(ANGLE)
        r = QFontMetrics(f).boundingRect(WATERMARK_TEXT)
        p.drawText(QPointF(-r.width() / 2, r.height() / 4), WATERMARK_TEXT)
        p.end()
        return pm

    def paintEvent(self, _e) -> None:
        p = QPainter(self)
        p.fillRect(self.rect(), self._bg)
        dpr = self.devicePixelRatioF()
        if self._tile is None or self._tile.devicePixelRatio() != dpr:
            self._tile = self._make_tile(dpr)
        p.drawTiledPixmap(self.rect(), self._tile)


class StatusPill(QWidget):
    COLORS = {"ready": "#10b981", "loading": "#f59e0b", "processing": "#f59e0b",
              "reading": "#60a5fa", "paused": "#a78bfa", "error": "#ef4444"}

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._state, self._text, self._phase = "loading", "", 0.0
        self._bg, self._fg, self._border = QColor("#141b27"), QColor("#f1f5f9"), QColor("#1f2937")
        self._timer = QTimer(self); self._timer.setInterval(40)
        self._timer.timeout.connect(self._tick)
        self.setAccessibleName("Status")

    def set_theme(self, bg: str, fg: str, border: str) -> None:
        self._bg, self._fg, self._border = QColor(bg), QColor(fg), QColor(border); self.update()

    def set_state(self, state: str, text: str) -> None:
        self._state, self._text = state, text
        (self._timer.start if state in ("reading", "processing", "loading") else self._timer.stop)()
        self.setAccessibleDescription(text)
        self.updateGeometry(); self.update()

    def _tick(self) -> None:
        self._phase = (self._phase + 0.08) % (2 * math.pi); self.update()

    def sizeHint(self) -> QSize:
        w = QFontMetrics(self.font()).horizontalAdvance("● " + self._text) + 34
        return QSize(max(110, w), 34)

    def paintEvent(self, _e) -> None:
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        p.setPen(QPen(self._border)); p.setBrush(self._bg)
        p.drawRoundedRect(r, r.height() / 2, r.height() / 2)
        col = QColor(self.COLORS.get(self._state, "#94a3b8"))
        cx = r.left() + 18 if self.layoutDirection() == Qt.LeftToRight else r.right() - 18
        cy = r.center().y()
        if self._state in ("reading", "processing", "loading"):
            halo = QColor(col); halo.setAlphaF(0.30 * (0.5 + 0.5 * math.sin(self._phase)))
            p.setPen(Qt.NoPen); p.setBrush(halo); p.drawEllipse(QPointF(cx, cy), 8, 8)
        p.setPen(Qt.NoPen); p.setBrush(col); p.drawEllipse(QPointF(cx, cy), 4.5, 4.5)
        p.setPen(self._fg)
        tr_ = r.adjusted(34, 0, -10, 0) if self.layoutDirection() == Qt.LeftToRight else r.adjusted(10, 0, -34, 0)
        p.drawText(tr_, Qt.AlignVCenter | Qt.AlignLeft, self._text)


def make_icon(kind: str, color: str = "#ffffff", size: int = 40) -> QIcon:
    """Crisp vector icons (play/pause/stop/restart/next/gear) rendered to pixmaps."""
    s = size * 2
    pm = QPixmap(s, s); pm.fill(Qt.transparent)
    p = QPainter(pm); p.setRenderHint(QPainter.Antialiasing)
    c = QColor(color); p.setPen(Qt.NoPen); p.setBrush(c)
    m = s * 0.28
    if kind == "play":
        path = QPainterPath(); path.moveTo(m + 4, m - 2); path.lineTo(s - m + 4, s / 2); path.lineTo(m + 4, s - m + 2); path.closeSubpath()
        p.drawPath(path)
    elif kind == "pause":
        w = s * 0.14
        p.drawRoundedRect(QRectF(s * 0.30, m, w, s - 2 * m), 4, 4)
        p.drawRoundedRect(QRectF(s * 0.56, m, w, s - 2 * m), 4, 4)
    elif kind == "stop":
        p.drawRoundedRect(QRectF(m, m, s - 2 * m, s - 2 * m), 7, 7)
    elif kind == "next":
        path = QPainterPath(); path.moveTo(m - 2, m); path.lineTo(s * 0.62, s / 2); path.lineTo(m - 2, s - m); path.closeSubpath()
        p.drawPath(path)
        p.drawRoundedRect(QRectF(s * 0.68, m, s * 0.1, s - 2 * m), 3, 3)
    elif kind == "restart":
        pen = QPen(c, s * 0.09, Qt.SolidLine, Qt.RoundCap); p.setPen(pen); p.setBrush(Qt.NoBrush)
        r = s / 2 - m
        p.drawArc(QRectF(s / 2 - r, s / 2 - r, 2 * r, 2 * r), 60 * 16, 270 * 16)
        th = math.radians(330)                      # arc end (counter-clockwise)
        px, py = s / 2 + r * math.cos(th), s / 2 - r * math.sin(th)
        tx, ty = -math.sin(th), -math.cos(th)       # tangent
        nx, ny = -ty, tx
        L = s * 0.17
        tip = QPainterPath()
        tip.moveTo(px + tx * L, py + ty * L)
        tip.lineTo(px - tx * L * 0.3 + nx * L * 0.9, py - ty * L * 0.3 + ny * L * 0.9)
        tip.lineTo(px - tx * L * 0.3 - nx * L * 0.9, py - ty * L * 0.3 - ny * L * 0.9)
        tip.closeSubpath(); p.setPen(Qt.NoPen); p.setBrush(c); p.drawPath(tip)
    elif kind == "gear":
        pen = QPen(c, s * 0.07, Qt.SolidLine, Qt.RoundCap); p.setPen(pen); p.setBrush(Qt.NoBrush)
        for i in range(8):
            a = math.radians(i * 45)
            p.drawLine(QPointF(s / 2 + math.cos(a) * s * 0.30, s / 2 + math.sin(a) * s * 0.30),
                       QPointF(s / 2 + math.cos(a) * s * 0.40, s / 2 + math.sin(a) * s * 0.40))
        p.drawEllipse(QPointF(s / 2, s / 2), s * 0.22, s * 0.22)
    elif kind == "info":
        pen = QPen(c, s * 0.07, Qt.SolidLine, Qt.RoundCap); p.setPen(pen); p.setBrush(Qt.NoBrush)
        p.drawEllipse(QPointF(s / 2, s / 2), s * 0.36, s * 0.36)
        p.drawLine(QPointF(s / 2, s * 0.46), QPointF(s / 2, s * 0.68))
        p.setPen(Qt.NoPen); p.setBrush(c); p.drawEllipse(QPointF(s / 2, s * 0.33), s * 0.04, s * 0.04)
    p.end()
    return QIcon(pm)
