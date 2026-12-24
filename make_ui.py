"""Genera assets/ui: el nombre de la app con la letra de GigaTech, los interruptores y la flecha de las listas.

La letra (Quadrillion / Arboria) no se incluye en el proyecto, que es público: solo viaja la imagen ya dibujada.
Uso: python make_ui.py [carpeta con las fuentes]   (solo hace falta si cambia el diseño)
"""
import os
import sys

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QFontDatabase, QFontMetricsF, QGuiApplication, QImage, QPainter, QPen

UI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "ui")
FUENTES = os.path.join(os.path.expanduser("~"), ".claude", "skills", "gigatech-ui", "assets", "fonts")
ESCALA = 3


def lienzo(ancho, alto):
    img = QImage(int(ancho * ESCALA), int(alto * ESCALA), QImage.Format_ARGB32)
    img.fill(Qt.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    p.scale(ESCALA, ESCALA)
    return img, p


def fuente(archivo, px):
    n = QFontDatabase.addApplicationFont(os.path.join(sys.argv[1] if len(sys.argv) > 1 else FUENTES, archivo))
    if n < 0:
        raise SystemExit(f"Falta la fuente {archivo}")
    f = QFont(QFontDatabase.applicationFontFamilies(n)[0])
    f.setPixelSize(px)
    return f


def main():
    app = QGuiApplication(sys.argv)  # noqa: F841
    os.makedirs(UI, exist_ok=True)
    titulo, lema = fuente("Quadrillion-Sb.otf", 22), fuente("Arboria-Medium.otf", 11)
    img, p = lienzo(176, 40)
    p.setFont(titulo)
    p.setPen(QColor("#ffffff"))
    p.drawText(QPointF(1, 20), "GIGA")
    p.setPen(QColor("#5fd13d"))
    p.drawText(QPointF(1 + QFontMetricsF(titulo).horizontalAdvance("GIGA"), 20), "WALLS")
    p.setFont(lema)
    p.setPen(QColor("#7ac70a"))
    p.drawText(QPointF(1, 36), "Fondos de escritorio animados")
    p.end()
    img.save(os.path.join(UI, "marca.png"))
    for nombre, fondo, x, bola in (("interruptor_no", "#3d4741", 3, "#c9d0cb"), ("interruptor_si", "#2a8a50", 19, "#ffffff")):
        img, p = lienzo(36, 20)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(fondo))
        p.drawRoundedRect(QRectF(0, 0, 36, 20), 10, 10)
        p.setBrush(QColor(bola))
        p.drawEllipse(QRectF(x, 3, 14, 14))
        p.end()
        img.save(os.path.join(UI, nombre + ".png"))
    img, p = lienzo(12, 12)
    p.setPen(QPen(QColor("#a0a9a3"), 1.6, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.drawPolyline([QPointF(2.5, 4.5), QPointF(6, 8), QPointF(9.5, 4.5)])
    p.end()
    img.save(os.path.join(UI, "flecha.png"))
    print("OK:", UI)


if __name__ == "__main__":
    main()
