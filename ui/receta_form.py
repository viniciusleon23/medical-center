"""Formulario de receta médica: solo guardar o guardar e imprimir."""

from __future__ import annotations

import os
import subprocess
import sys
from typing import Optional

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QHBoxLayout,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
)

from db.manager import DatabaseManager
from utils.validaciones import join_errores, validar_receta


class RecetaForm(QDialog):
    """Crea (paciente_id requerido) o edita una receta."""

    receta_guardada = pyqtSignal(int)

    def __init__(
        self,
        db: DatabaseManager,
        paciente_id: int,
        receta_id: Optional[int] = None,
        parent=None,
    ):
        super().__init__(parent)
        self.db = db
        self.paciente_id = paciente_id
        self.receta_id = receta_id
        self.setWindowTitle("Editar receta" if receta_id else "Nueva receta")
        self.setModal(True)
        self.setMinimumWidth(520)
        self._build()
        if receta_id:
            self._cargar(receta_id)

    def _build(self) -> None:
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.gramaje = QLineEdit()
        self.gramaje.setPlaceholderText("Ej: 500 mg")
        self.presentacion = QLineEdit()
        self.presentacion.setPlaceholderText("Ej: Tabletas, caja con 30")
        self.prescripcion = QTextEdit()
        self.prescripcion.setPlaceholderText("Indicaciones detalladas")

        form.addRow("Gramaje", self.gramaje)
        form.addRow("Presentación", self.presentacion)
        form.addRow("Prescripción*", self.prescripcion)
        layout.addLayout(form)

        botones = QDialogButtonBox()
        self.btn_cancelar = botones.addButton(
            "Cancelar", QDialogButtonBox.ButtonRole.RejectRole
        )
        self.btn_solo_guardar = botones.addButton(
            "Solo guardar", QDialogButtonBox.ButtonRole.AcceptRole
        )
        self.btn_guardar_imprimir = botones.addButton(
            "Guardar e imprimir", QDialogButtonBox.ButtonRole.AcceptRole
        )
        self.btn_solo_guardar.setProperty("secondary", True)
        self.btn_solo_guardar.clicked.connect(lambda: self._guardar(imprimir=False))
        self.btn_guardar_imprimir.clicked.connect(lambda: self._guardar(imprimir=True))
        self.btn_cancelar.clicked.connect(self.reject)
        layout.addWidget(botones)

    def _cargar(self, receta_id: int) -> None:
        r = self.db.obtener_receta(receta_id)
        if not r:
            QMessageBox.critical(self, "Error", "Receta no encontrada.")
            self.reject()
            return
        self.gramaje.setText(r.get("gramaje") or "")
        self.presentacion.setText(r.get("presentacion") or "")
        self.prescripcion.setPlainText(r.get("prescripcion") or "")

    def _datos(self) -> dict:
        return {
            "paciente_id": self.paciente_id,
            "gramaje": self.gramaje.text().strip(),
            "presentacion": self.presentacion.text().strip(),
            "prescripcion": self.prescripcion.toPlainText().strip(),
        }

    def _guardar(self, imprimir: bool) -> None:
        datos = self._datos()
        errores = validar_receta(datos)
        if errores:
            QMessageBox.warning(self, "Datos incompletos", join_errores(errores))
            return
        try:
            if self.receta_id is None:
                self.receta_id = self.db.crear_receta(datos)
            else:
                self.db.actualizar_receta(self.receta_id, datos)
        except Exception as exc:
            QMessageBox.critical(self, "Error al guardar", str(exc))
            return

        self.receta_guardada.emit(self.receta_id)

        if imprimir:
            self._imprimir()
        self.accept()

    def _imprimir(self) -> None:
        try:
            from utils.pdf_receta import generar_receta
        except ImportError:
            QMessageBox.information(
                self, "Pendiente",
                "El generador de PDF de recetas estará disponible próximamente.",
            )
            return
        try:
            ruta = generar_receta(self.receta_id, self.db)
        except Exception as exc:
            QMessageBox.critical(self, "Error al generar PDF", str(exc))
            return
        self._abrir_pdf(str(ruta))

    @staticmethod
    def _abrir_pdf(ruta: str) -> None:
        if sys.platform.startswith("win"):
            try:
                os.startfile(ruta, "print")  # type: ignore[attr-defined]
            except OSError:
                os.startfile(ruta)  # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            subprocess.run(["open", ruta], check=False)
        else:
            subprocess.run(["xdg-open", ruta], check=False)
