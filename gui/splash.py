"""The opening (splash) screen shown for a moment while the app starts."""
from datetime import date

from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QColor, QFont, QPainter, QPen, QPixmap
from PyQt6.QtWidgets import QSplashScreen

from .style import PRIMARY

WIDTH, HEIGHT = 640, 360


def draw_splash_picture():
    picture = QPixmap(WIDTH, HEIGHT)
    picture.fill(QColor(PRIMARY))
    painter = QPainter(picture)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)

    # a white rounded square with a medical cross, as a simple logo
    painter.setBrush(QColor("white"))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawRoundedRect(QRectF(48, 64, 88, 88), 18, 18)
    painter.setBrush(QColor(PRIMARY))
    painter.drawRect(QRectF(82, 80, 20, 56))
    painter.drawRect(QRectF(64, 98, 56, 20))

    painter.setPen(QColor("white"))
    painter.setFont(QFont("Segoe UI", 26, QFont.Weight.Bold))
    painter.drawText(QRectF(48, 176, WIDTH - 96, 50), Qt.AlignmentFlag.AlignLeft, "Patient Record System")
    painter.setPen(QColor("#CFE6EB"))
    painter.setFont(QFont("Segoe UI", 12))
    painter.drawText(QRectF(48, 228, WIDTH - 96, 30), Qt.AlignmentFlag.AlignLeft,
                     "Patients · Doctors · Appointments · Medical records")

    painter.setPen(QPen(QColor("#3E8A9B"), 1))
    painter.drawLine(48, 290, WIDTH - 48, 290)
    painter.setPen(QColor("#CFE6EB"))
    painter.setFont(QFont("Segoe UI", 10))
    painter.drawText(QRectF(48, 302, 300, 24), Qt.AlignmentFlag.AlignLeft,
                     "Python · PyQt6 · PostgreSQL")
    painter.drawText(QRectF(WIDTH - 348, 302, 300, 24), Qt.AlignmentFlag.AlignRight,
                     f"© {date.today().year} · Open source (MIT)")
    painter.end()
    return picture


class SplashScreen(QSplashScreen):
    def __init__(self):
        super().__init__(draw_splash_picture())

    def show_step(self, message):
        """Show a small loading message at the bottom of the picture."""
        self.showMessage(message, Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignRight,
                         QColor("white"))