"""Two simple charts drawn with QPainter (no extra package needed)."""
from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QColor, QFont, QPainter, QPen
from PyQt6.QtWidgets import QSizePolicy, QWidget

from . import style


class Chart(QWidget):
    """Parent class: stores the data; each child class draws it differently (polymorphism)."""

    def __init__(self):
        super().__init__()
        self.labels, self.values = [], []
        self.setMinimumHeight(220)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def set_data(self, labels, values):
        self.labels, self.values = list(labels), [float(value) for value in values]
        self.update()                        # ask Qt to repaint

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        if not self.values or max(self.values) == 0:
            painter.setPen(QColor(style.colours()["muted"]))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "No data yet")
            return
        self.draw(painter)

    def draw(self, painter):
        raise NotImplementedError


class ColumnChart(Chart):
    """Vertical bars, e.g. visits per day."""

    def draw(self, painter):
        colours = style.colours()
        left, top, bottom_space = 34, 22, 34
        width = self.width() - left - 10
        height = self.height() - top - bottom_space
        highest = max(self.values)
        steps = 4 if highest >= 4 else int(highest)     # whole numbers only on the scale
        highest = max(highest, steps)
        painter.setFont(QFont(self.font().family(), 8))
        for step in range(steps + 1):               # light grid lines with numbers
            y = top + height - height * step / steps
            painter.setPen(QPen(QColor(colours["border"]), 1))
            painter.drawLine(left, int(y), left + width, int(y))
            painter.setPen(QColor(colours["muted"]))
            painter.drawText(QRectF(0, y - 8, left - 6, 16), Qt.AlignmentFlag.AlignRight,
                             f"{highest * step / steps:.0f}")
        slot = width / len(self.values)
        bar_width = max(6, slot * 0.6)
        for index, (label, value) in enumerate(zip(self.labels, self.values)):
            bar_height = height * value / highest
            x = left + index * slot + (slot - bar_width) / 2
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(colours["chart"] if value else colours["chart_soft"]))
            painter.drawRoundedRect(QRectF(x, top + height - bar_height, bar_width, bar_height), 3, 3)
            if value:
                painter.setPen(QColor(colours["text"]))
                painter.drawText(QRectF(x - 10, top + height - bar_height - 16, bar_width + 20, 14),
                                 Qt.AlignmentFlag.AlignCenter, f"{value:.0f}")
            painter.setPen(QColor(colours["muted"]))
            painter.drawText(QRectF(left + index * slot, top + height + 6, slot, 24),
                             Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop, label)


class BarChart(Chart):
    """Horizontal bars with a name on the left, e.g. top diagnoses."""

    def draw(self, painter):
        colours = style.colours()
        label_width = min(210, int(self.width() * 0.45))
        row_height = min(34, (self.height() - 10) / len(self.values))
        highest = max(self.values)
        painter.setFont(QFont(self.font().family(), 9))
        for index, (label, value) in enumerate(zip(self.labels, self.values)):
            y = 6 + index * row_height
            painter.setPen(QColor(colours["text"]))
            shown = painter.fontMetrics().elidedText(label, Qt.TextElideMode.ElideRight, label_width - 10)
            painter.drawText(QRectF(0, y, label_width - 10, row_height), Qt.AlignmentFlag.AlignVCenter, shown)
            bar_space = self.width() - label_width - 40
            bar_length = max(4, bar_space * value / highest)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(colours["chart"]))
            painter.drawRoundedRect(QRectF(label_width, y + row_height * 0.22, bar_length, row_height * 0.56), 4, 4)
            painter.setPen(QColor(colours["muted"]))
            painter.drawText(QRectF(label_width + bar_length + 6, y, 40, row_height),
                             Qt.AlignmentFlag.AlignVCenter, f"{value:.0f}")