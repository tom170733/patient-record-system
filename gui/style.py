"""The look of the app: two colour themes (light and dark) and the
Qt Style Sheet built from them (Qt's version of CSS)."""
from pathlib import Path

ARROW_PICTURE = (Path(__file__).parent / "arrow.svg").as_posix()   # the small arrow in drop-down lists
TICK_PICTURE = (Path(__file__).parent / "tick.svg").as_posix()     # the tick inside a checked box

PRIMARY = "#0F5C6E"          # deep teal: health and trust (also used by the splash screen)

THEMES = {
    "light": {
        "background": "#F3F6F8", "surface": "#FFFFFF", "text": "#1F2933", "muted": "#5F6B76",
        "border": "#DCE3E8", "primary": "#0F5C6E", "primary_dark": "#0B4655", "on_primary": "#FFFFFF",
        "accent": "#E6F2F4", "table_alt": "#F7FAFB", "table_header": "#EEF3F6",
        "sidebar": "#0D2B35", "sidebar_text": "#A9C2CA", "sidebar_active": "#164452",
        "sidebar_active_text": "#FFFFFF", "danger": "#B42318", "danger_soft": "#FDECEA",
        "success": "#1E7A4C", "warning": "#B7791F", "chart": "#0F5C6E", "chart_soft": "#9CC9D3",
    },
    "dark": {
        "background": "#0E161D", "surface": "#16212A", "text": "#E4ECF2", "muted": "#93A4B4",
        "border": "#273643", "primary": "#2DA5BA", "primary_dark": "#21899B", "on_primary": "#06151A",
        "accent": "#183440", "table_alt": "#1A2732", "table_header": "#1D2B36",
        "sidebar": "#091117", "sidebar_text": "#8FA6B3", "sidebar_active": "#15323D",
        "sidebar_active_text": "#FFFFFF", "danger": "#F0786C", "danger_soft": "#3A1C1A",
        "success": "#4CC38A", "warning": "#E3B341", "chart": "#2DA5BA", "chart_soft": "#2A5562",
    },
}

current_theme = "light"


def colours():
    """The colours of the theme in use (charts and coloured text read these)."""
    return THEMES[current_theme]


def set_theme(name):
    global current_theme
    current_theme = name if name in THEMES else "light"


def build_style_sheet():
    c = colours()
    return f"""
QMainWindow, QDialog, QWidget {{
    background: {c['background']};
    color: {c['text']};
    font-size: 10.5pt;
}}
QLabel {{ background: transparent; }}

/* ----- sidebar ----- */
QFrame#sidebar {{ background: {c['sidebar']}; border: none; }}
QFrame#sidebar QLabel {{ color: {c['sidebar_text']}; }}
QLabel#brandName {{ color: white; font-size: 13pt; font-weight: 700; }}
QLabel#brandTag {{ color: {c['sidebar_text']}; font-size: 9pt; }}
QLabel#sectionLabel {{ color: {c['sidebar_text']}; font-size: 8.5pt; font-weight: 700;
                       letter-spacing: 1px; padding: 14px 18px 4px 18px; }}
QPushButton#navButton {{
    background: transparent; color: {c['sidebar_text']}; border: none; border-radius: 8px;
    text-align: left; padding: 10px 14px; margin: 1px 10px; font-weight: 600;
}}
QPushButton#navButton:hover {{ background: {c['sidebar_active']}; color: white; }}
QPushButton#navButton:checked {{
    background: {c['sidebar_active']}; color: {c['sidebar_active_text']};
    border-left: 3px solid {c['chart_soft']};
}}
QFrame#userBox {{ background: {c['sidebar_active']}; border-radius: 10px; }}
QLabel#userName {{ color: white; font-weight: 700; }}
QLabel#userRole {{ color: {c['sidebar_text']}; font-size: 9pt; }}
QPushButton#sidebarSmall {{
    background: transparent; color: {c['sidebar_text']}; border: 1px solid {c['sidebar_active']};
    border-radius: 7px; padding: 7px 10px; text-align: left;
}}
QPushButton#sidebarSmall:hover {{ background: {c['sidebar_active']}; color: white; }}

/* ----- top bar ----- */
QFrame#topBar {{ background: {c['surface']}; border: none; border-bottom: 1px solid {c['border']}; }}
QLabel#pageTitle {{ font-size: 17pt; font-weight: 700; color: {c['text']}; }}
QLabel#pageSubtitle {{ color: {c['muted']}; }}
QLabel#roleChip {{
    background: {c['accent']}; color: {c['primary']}; border-radius: 11px;
    padding: 3px 12px; font-weight: 700; font-size: 9pt;
}}

/* ----- cards and panels ----- */
QFrame#card, QFrame#panel {{
    background: {c['surface']}; border: 1px solid {c['border']}; border-radius: 12px;
}}
QFrame#card {{ border-top: 4px solid {c['primary']}; }}
QFrame#cardWarning {{ background: {c['surface']}; border: 1px solid {c['border']};
                      border-top: 4px solid {c['warning']}; border-radius: 12px; }}
QFrame#cardDanger {{ background: {c['surface']}; border: 1px solid {c['border']};
                     border-top: 4px solid {c['danger']}; border-radius: 12px; }}
QLabel#cardNumber {{ font-size: 21pt; font-weight: 700; color: {c['text']}; }}
QLabel#cardLabel {{ color: {c['muted']}; font-size: 9.5pt; }}
QLabel#panelTitle {{ font-size: 11.5pt; font-weight: 700; color: {c['text']}; }}
QLabel#greeting {{ font-size: 13pt; font-weight: 600; color: {c['text']}; }}
QLabel#hint {{ color: {c['muted']}; font-size: 9.5pt; }}
QLabel#errorText {{ color: {c['danger']}; font-weight: 600; }}

/* ----- forms ----- */
QGroupBox {{
    background: {c['surface']}; border: 1px solid {c['border']}; border-radius: 12px;
    margin-top: 14px; padding: 18px 12px 12px 12px; font-weight: 600;
}}
QGroupBox::title {{ subcontrol-origin: margin; left: 12px; padding: 0 4px; color: {c['primary']}; }}
QLineEdit, QComboBox, QDateEdit, QDateTimeEdit, QPlainTextEdit, QSpinBox, QDoubleSpinBox {{
    background: {c['surface']}; color: {c['text']}; border: 1px solid {c['border']};
    border-radius: 7px; padding: 6px 8px; selection-background-color: {c['primary']};
}}
QComboBox::drop-down, QDateEdit::drop-down, QDateTimeEdit::drop-down {{ border: none; width: 26px; }}
QComboBox::down-arrow, QDateEdit::down-arrow, QDateTimeEdit::down-arrow {{
    image: url({ARROW_PICTURE}); width: 12px; height: 8px; margin-right: 8px;
}}
QComboBox QAbstractItemView {{
    background: {c['surface']}; color: {c['text']}; border: 1px solid {c['border']};
    selection-background-color: {c['accent']}; selection-color: {c['text']};
}}
QLineEdit:focus, QComboBox:focus, QDateEdit:focus, QDateTimeEdit:focus, QPlainTextEdit:focus,
QSpinBox:focus, QDoubleSpinBox:focus {{ border: 2px solid {c['primary']}; }}
QAbstractSpinBox::up-button, QAbstractSpinBox::down-button {{ width: 0; border: none; }}
QCheckBox {{ background: transparent; spacing: 8px; }}
QCheckBox::indicator {{ width: 16px; height: 16px; border: 1px solid {c['muted']}; border-radius: 4px;
                        background: {c['surface']}; }}
QCheckBox::indicator:checked {{ background: {c['primary']}; border: 1px solid {c['primary']};
                                image: url({TICK_PICTURE}); }}

/* ----- buttons ----- */
QPushButton {{
    background: {c['surface']}; color: {c['text']}; border: 1px solid {c['border']};
    border-radius: 7px; padding: 8px 14px; font-weight: 600;
}}
QPushButton:hover {{ background: {c['accent']}; }}
QPushButton:disabled {{ color: {c['muted']}; background: {c['background']}; }}
QPushButton#primaryButton {{ background: {c['primary']}; color: {c['on_primary']}; border: none; }}
QPushButton#primaryButton:hover {{ background: {c['primary_dark']}; }}
QPushButton#primaryButton:disabled {{ background: {c['border']}; color: {c['muted']}; }}
QPushButton#dangerButton {{ color: {c['danger']}; border: 1px solid {c['danger']}; }}
QPushButton#dangerButton:hover {{ background: {c['danger_soft']}; }}
QPushButton#dangerButton:disabled {{ color: {c['muted']}; border: 1px solid {c['border']}; }}

/* ----- tables ----- */
QTableWidget {{
    background: {c['surface']}; alternate-background-color: {c['table_alt']}; color: {c['text']};
    border: 1px solid {c['border']}; border-radius: 10px; gridline-color: {c['border']};
    selection-background-color: {c['accent']}; selection-color: {c['text']};
}}
QHeaderView::section {{
    background: {c['table_header']}; color: {c['muted']}; font-weight: 700; padding: 8px;
    border: none; border-bottom: 1px solid {c['border']};
}}
QTableCornerButton::section {{ background: {c['table_header']}; border: none; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: {c['border']}; border-radius: 4px; min-height: 30px; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
QScrollBar::handle:horizontal {{ background: {c['border']}; border-radius: 4px; min-width: 30px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}

/* ----- status bar, tooltips, message boxes ----- */
QStatusBar {{ background: {c['surface']}; color: {c['muted']}; border-top: 1px solid {c['border']}; }}
QToolTip {{ background: {c['text']}; color: {c['surface']}; border: none; padding: 6px; }}
QMessageBox QLabel {{ color: {c['text']}; }}
"""