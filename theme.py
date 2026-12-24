"""Estilo GigaTech (tema oscuro de la Plataforma, skill gigatech-ui) en QSS, iconos de línea y utilidades visuales."""
import os
import sys

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap

_UI = os.path.join(getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__))), "assets", "ui").replace("\\", "/")

# Colores de GigaTech (columna «oscuro»). La lima solo marca (cuadraditos, ítem activo); el verde es para actuar.
FONDO, PANEL, BANDA, LADO = "#0b0d0c", "#171a18", "#1e2521", "#0a0c0b"
TEXTO, TEXTO2, TEXTO3 = "#e7ebe8", "#a0a9a3", "#7e8882"
BORDE, BORDE_CAMPO, CAMPO = "#2e3732", "#3d4741", "#1b211e"
VERDE_BTN, VERDE_BTN2, VERDE, LIMA = "#1f7a41", "#2a8a50", "#3fb36b", "#7ac70a"
OK_FONDO, ERROR, ERROR_FONDO, AMBAR, AZUL = "#16291e", "#ff8f86", "#2f1a18", "#d9962b", "#3b82c4"

STYLE = f"""
* {{ font-family: 'Segoe UI Variable Text', 'Segoe UI'; font-size: 14px; color: {TEXTO}; }}
QMainWindow, QWidget#root, QDialog {{ background: {FONDO}; }}
QStatusBar {{ background: {FONDO}; color: {TEXTO2}; padding: 4px 16px 6px 16px; }}
QStatusBar::item {{ border: none; }}
QToolTip {{ background: {BANDA}; color: {TEXTO}; border: 1px solid {BORDE_CAMPO}; padding: 5px 8px; }}

/* barra lateral */
QFrame#sidebar {{ background: {LADO}; border-right: 1px solid {BORDE}; }}
QLabel#section {{ color: #93a098; font-size: 11px; font-weight: 700; letter-spacing: 1px; padding: 12px 8px 4px 8px; }}
QPushButton#nav {{ background: transparent; border: none; text-align: left; padding: 10px 12px; border-radius: 7px;
                   color: #aeb7b1; font-weight: 500; }}
QPushButton#nav:hover {{ background: #1a1d1b; color: #ffffff; }}
QPushButton#nav:checked {{ background: #19230b; color: #ffffff; font-weight: 600; }}
QScrollArea#tagsarea, QWidget#tags {{ background: transparent; border: none; }}
QPushButton#tag {{ background: {PANEL}; border: 1px solid {BORDE}; border-radius: 8px; padding: 6px 4px;
                   color: #c9d0cb; font-size: 13px; font-weight: 500; }}
QPushButton#tag:hover {{ background: {BANDA}; border-color: {BORDE_CAMPO}; color: #ffffff; }}
QPushButton#tag:checked {{ background: #19230b; border-color: {LIMA}; color: #ffffff; }}
QPushButton#acerca {{ background: transparent; border: none; color: {TEXTO3}; font-size: 11px; text-align: left;
                      padding: 8px 0 0 4px; }}
QPushButton#acerca:hover {{ color: {VERDE}; }}

/* botones: uno principal por pantalla, los demás discretos */
QPushButton {{ background: {CAMPO}; border: 1px solid {BORDE_CAMPO}; border-radius: 8px; padding: 9px 16px; }}
QPushButton:hover {{ background: #26302a; border-color: #526059; color: #ffffff; }}
QPushButton:pressed {{ background: {PANEL}; }}
QPushButton:disabled {{ background: {PANEL}; border-color: {BORDE}; color: #5d6660; }}
QPushButton#primary {{ background: {VERDE_BTN}; border: 1px solid {VERDE_BTN}; color: #ffffff; font-weight: 600; }}
QPushButton#primary:hover {{ background: {VERDE_BTN2}; border-color: {VERDE_BTN2}; }}
QPushButton#primary:pressed {{ background: #196636; }}
QPushButton#danger:hover {{ background: {ERROR_FONDO}; border-color: #6e3a35; color: {ERROR}; }}
QPushButton#toggle {{ padding: 9px 16px; }}
QPushButton#toggle:checked {{ background: {OK_FONDO}; border-color: {VERDE}; color: #ffffff; font-weight: 600; }}
QPushButton#icon {{ padding: 6px 0; min-width: 34px; max-width: 34px; }}

/* «En tu escritorio» */
QFrame#nowcard {{ background: {PANEL}; border: 1px solid {BORDE}; border-radius: 10px; }}
QFrame#nowcard QLabel {{ background: transparent; }}
QFrame#nowcard QLabel#section {{ padding: 0 2px; }}
QFrame#nowcard QPushButton {{ padding: 7px 8px; }}
QFrame#nowcard QPushButton#link {{ background: transparent; border: none; padding: 2px 4px; color: {VERDE};
                                   font-size: 12px; font-weight: 600; }}
QFrame#nowcard QPushButton#link:hover {{ color: #ffffff; }}
QFrame#nowcard QComboBox {{ padding: 6px 10px; min-width: 0; font-size: 12px; }}
QFrame#nowcard QComboBox#rotation[active="true"] {{ border-color: {VERDE}; background: {OK_FONDO}; }}
QFrame#nowcard QLabel#nowthumb {{ background: {FONDO}; border-radius: 8px; color: {TEXTO3}; }}
QLabel#nowtitle {{ color: #ffffff; font-weight: 600; padding: 0 2px; }}
QFrame#cardsep {{ background: {BORDE}; border: none; }}

QLabel#libinfo {{ color: {TEXTO2}; font-size: 12px; }}
QLabel#previewnote {{ color: {TEXTO2}; }}
QLabel#busy {{ color: {VERDE}; font-size: 13px; }}

/* campos */
QLineEdit, QComboBox {{ background: {CAMPO}; border: 1px solid {BORDE_CAMPO}; border-radius: 8px; padding: 9px 14px; }}
QLineEdit {{ selection-background-color: {VERDE_BTN}; }}
QComboBox {{ min-width: 150px; }}
QComboBox:hover {{ border-color: #526059; }}
QLineEdit:focus, QComboBox:focus, QComboBox:on {{ border-color: {VERDE}; }}
QComboBox::drop-down {{ border: none; width: 26px; }}
QComboBox::down-arrow {{ image: url("{_UI}/flecha.png"); width: 12px; height: 12px; }}
QComboBox QAbstractItemView {{ background: {PANEL}; border: 1px solid {BORDE_CAMPO}; border-radius: 8px; padding: 4px;
                               outline: none; selection-background-color: {VERDE_BTN}; }}

/* tarjetas */
QListWidget {{ background: transparent; border: none; outline: none; }}
QListWidget::item {{ background: {PANEL}; border: 1px solid {BORDE}; border-radius: 10px; padding: 8px; margin: 6px;
                     color: {TEXTO}; }}
QListWidget::item:hover {{ background: {BANDA}; border-color: #526059; color: #ffffff; }}
QListWidget::item:selected {{ background: {OK_FONDO}; border: 2px solid {VERDE}; color: #ffffff; }}

QProgressBar {{ background: {BORDE}; border: none; border-radius: 4px; height: 8px; text-align: center;
                color: transparent; }}
QProgressBar::chunk {{ background: {VERDE}; border-radius: 4px; }}

QCheckBox {{ spacing: 10px; color: #c9d0cb; padding: 6px 8px; }}
QCheckBox:hover {{ color: #ffffff; }}
QCheckBox::indicator {{ width: 36px; height: 20px; image: url("{_UI}/interruptor_no.png"); }}
QCheckBox::indicator:checked {{ image: url("{_UI}/interruptor_si.png"); }}

QScrollBar:vertical {{ background: transparent; width: 12px; margin: 4px 2px; }}
QScrollBar::handle:vertical {{ background: {BORDE_CAMPO}; border-radius: 4px; min-height: 40px; }}
QScrollBar::handle:vertical:hover {{ background: #526059; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: transparent; }}

QMenu {{ background: {PANEL}; border: 1px solid {BORDE_CAMPO}; border-radius: 8px; padding: 6px; }}
QMenu::item {{ padding: 8px 20px; border-radius: 6px; }}
QMenu::item:selected {{ background: {VERDE_BTN}; color: #ffffff; }}
QMenu::item:disabled {{ color: {TEXTO3}; }}
QMenu::separator {{ height: 1px; background: {BORDE}; margin: 5px 8px; }}
"""


# El cuadradito de cada etiqueta: distingue el sitio de un vistazo sin llenar la pantalla de colores
BADGE_COLORS = {"MoeWalls": "#e0508a", "DesktopHut": AZUL, "MotionBGS": AMBAR,
                "LiveWallpapers4Free": VERDE, "WallpaperWaifu": "#9b7fe0"}


def badge(pixmap, text, color=None):
    """Dibuja una etiqueta (el nombre del origen, o la calidad del video) en la esquina superior izquierda."""
    out = QPixmap(pixmap)
    p = QPainter(out)
    p.setRenderHint(QPainter.Antialiasing)
    font = p.font()
    font.setPixelSize(11)
    font.setBold(True)
    p.setFont(font)
    w = p.fontMetrics().horizontalAdvance(text) + 29
    rect = QRectF(8, 8, w, 20)
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(10, 12, 11, 225))
    p.drawRoundedRect(rect, 6, 6)
    p.setBrush(QColor(color or BADGE_COLORS.get(text, LIMA)))
    p.drawRoundedRect(QRectF(15, 14.5, 7, 7), 2, 2)
    p.setPen(QColor("white"))
    p.drawText(rect.adjusted(20, 0, -8, 0), Qt.AlignVCenter | Qt.AlignLeft, text)
    p.end()
    return out


def icono_fijo(pixmap):
    """QIcon que se ve igual con la tarjeta elegida (Qt, por su cuenta, tiñe la miniatura de azul)."""
    ic = QIcon()
    ic.addPixmap(pixmap, QIcon.Normal)
    ic.addPixmap(pixmap, QIcon.Selected)
    return ic


def icono_menu(nombre, lado=18):
    """Icono de línea del menú: gris, y lima cuando la pantalla está activa."""
    ic = QIcon()
    for estado, color in ((QIcon.Off, "#aeb7b1"), (QIcon.On, LIMA)):
        pm = QPixmap(lado * 3, lado * 3)
        pm.fill(Qt.transparent)
        p = QPainter(pm)
        p.setRenderHint(QPainter.Antialiasing)
        p.scale(lado * 3 / 24, lado * 3 / 24)
        p.setPen(QPen(QColor(color), 1.8, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        if nombre == "catalogo":  # globo
            p.drawEllipse(QRectF(3, 3, 18, 18))
            p.drawEllipse(QRectF(8, 3, 8, 18))
            p.drawLine(QPointF(3, 12), QPointF(21, 12))
        else:                     # cinta de video
            p.drawRoundedRect(QRectF(3, 4, 18, 16), 2, 2)
            for x in (7.5, 16.5):
                p.drawLine(QPointF(x, 4), QPointF(x, 20))
            for y in (9.3, 14.7):
                p.drawLine(QPointF(3, y), QPointF(7.5, y))
                p.drawLine(QPointF(16.5, y), QPointF(21, y))
        p.end()
        ic.addPixmap(pm, QIcon.Normal, estado)
    return ic


def rounded(pixmap, radius=10):
    """Devuelve el pixmap con las esquinas redondeadas."""
    out = QPixmap(pixmap.size())
    out.fill(Qt.transparent)
    p = QPainter(out)
    p.setRenderHint(QPainter.Antialiasing)
    path = QPainterPath()
    path.addRoundedRect(QRectF(out.rect()), radius, radius)
    p.setClipPath(path)
    p.drawPixmap(0, 0, pixmap)
    p.end()
    return out
