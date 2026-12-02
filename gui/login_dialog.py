"""The sign-in window shown before the app opens."""
from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPixmap
from PyQt6.QtWidgets import (QCheckBox, QDialog, QFrame, QHBoxLayout, QLabel, QLineEdit,
                             QPushButton, QVBoxLayout)

from database import DatabaseError

from . import style


def logo_pixmap(size=64, background="white", cross=style.PRIMARY):
    """A rounded square with a medical cross - the app's logo."""
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(background))
    painter.drawRoundedRect(QRectF(0, 0, size, size), size * 0.22, size * 0.22)
    painter.setBrush(QColor(cross))
    arm = size * 0.22
    painter.drawRect(QRectF((size - arm) / 2, size * 0.18, arm, size * 0.64))
    painter.drawRect(QRectF(size * 0.18, (size - arm) / 2, size * 0.64, arm))
    painter.end()
    return pixmap


class LoginDialog(QDialog):
    def __init__(self, staff_repository):
        super().__init__()
        self.staff_repository = staff_repository
        self.user = None
        self.setWindowTitle("Sign in - Patient Record System")
        self.setFixedSize(860, 500)
        self.setStyleSheet(style.build_style_sheet() + f"""
            QFrame#brandPanel {{ background: {style.PRIMARY}; }}
            QFrame#brandPanel QLabel {{ color: white; background: transparent; }}
            QLabel#loginTitle {{ font-size: 19pt; font-weight: 700; }}
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        brand = QFrame()
        brand.setObjectName("brandPanel")
        brand_layout = QVBoxLayout(brand)
        brand_layout.setContentsMargins(44, 50, 44, 40)
        logo = QLabel()
        logo.setPixmap(logo_pixmap(72))
        title = QLabel("Patient Record\nSystem")
        title.setStyleSheet("font-size: 24pt; font-weight: 700;")
        tagline = QLabel("Hospital edition\nPatients · Doctors · Appointments\nPharmacy · Billing")
        tagline.setStyleSheet("color: #CFE6EB; font-size: 11pt;")
        footer = QLabel("Secure sign-in · Every action is audited")
        footer.setStyleSheet("color: #9FC4CD; font-size: 9pt;")
        brand_layout.addWidget(logo)
        brand_layout.addSpacing(18)
        brand_layout.addWidget(title)
        brand_layout.addSpacing(8)
        brand_layout.addWidget(tagline)
        brand_layout.addStretch()
        brand_layout.addWidget(footer)
        layout.addWidget(brand, 5)

        form_area = QFrame()
        form = QVBoxLayout(form_area)
        form.setContentsMargins(56, 64, 56, 48)
        heading = QLabel("Welcome back")
        heading.setObjectName("loginTitle")
        sub = QLabel("Sign in with your staff account to continue.")
        sub.setObjectName("hint")
        self.username_box = QLineEdit(placeholderText="Username, e.g. reception")
        self.username_box.setAccessibleName("Username")
        self.password_box = QLineEdit(placeholderText="Password")
        self.password_box.setAccessibleName("Password")
        self.password_box.setEchoMode(QLineEdit.EchoMode.Password)
        self.show_password = QCheckBox("Show password")
        self.show_password.toggled.connect(self.toggle_password)
        self.error_label = QLabel("")
        self.error_label.setObjectName("errorText")
        self.error_label.setWordWrap(True)
        self.sign_in_button = QPushButton("Sign in")
        self.sign_in_button.setObjectName("primaryButton")
        self.sign_in_button.setMinimumHeight(42)
        self.sign_in_button.setDefault(True)
        self.sign_in_button.clicked.connect(self.sign_in)
        self.password_box.returnPressed.connect(self.sign_in)
        self.username_box.returnPressed.connect(self.password_box.setFocus)

        form.addWidget(heading)
        form.addWidget(sub)
        form.addSpacing(26)
        form.addWidget(QLabel("Username"))
        form.addWidget(self.username_box)
        form.addSpacing(10)
        form.addWidget(QLabel("Password"))
        form.addWidget(self.password_box)
        form.addWidget(self.show_password)
        form.addSpacing(6)
        form.addWidget(self.error_label)
        form.addStretch()
        form.addWidget(self.sign_in_button)
        layout.addWidget(form_area, 6)
        self.username_box.setFocus()

    def toggle_password(self, visible):
        self.password_box.setEchoMode(QLineEdit.EchoMode.Normal if visible else QLineEdit.EchoMode.Password)

    def sign_in(self):
        if not self.username_box.text().strip() or not self.password_box.text():
            self.error_label.setText("Please enter your username and password.")
            return
        try:
            self.user = self.staff_repository.authenticate(self.username_box.text(), self.password_box.text())
        except DatabaseError as error:
            self.error_label.setText(str(error))
            self.password_box.clear()
            self.password_box.setFocus()
            return
        self.accept()