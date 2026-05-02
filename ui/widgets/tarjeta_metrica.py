"""Tarjeta de métrica reutilizable para el dashboard."""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QFrame, QLabel, QVBoxLayout


class TarjetaMetrica(QFrame):
    """Card con número grande + etiqueta + (opcional) sub-texto."""

    def __init__(self, etiqueta: str, parent=None):
        super().__init__(parent)
        self.setProperty("card", True)
        self.setMinimumHeight(120)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(4)

        self.lbl_etiqueta = QLabel(etiqueta)
        self.lbl_etiqueta.setProperty("metricLabel", True)
        layout.addWidget(self.lbl_etiqueta, 0, Qt.AlignmentFlag.AlignTop)

        self.lbl_numero = QLabel("—")
        self.lbl_numero.setProperty("metricNumber", True)
        layout.addWidget(self.lbl_numero, 1)

        self.lbl_extra = QLabel("")
        self.lbl_extra.setStyleSheet("color:#6F7B89;")
        layout.addWidget(self.lbl_extra, 0, Qt.AlignmentFlag.AlignBottom)

    def set_valor(self, valor, extra: str = "") -> None:
        self.lbl_numero.setText(str(valor))
        self.lbl_extra.setText(extra)
