"""Diálogo de configuración inicial del médico (primer arranque + edición)."""

from __future__ import annotations

from PyQt6.QtCore import QSettings
from PyQt6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QMessageBox,
    QVBoxLayout,
)


class DialogoMedico(QDialog):
    """Captura/edita datos del médico y los persiste en QSettings."""

    def __init__(self, parent=None, primera_vez: bool = False):
        super().__init__(parent)
        self.setWindowTitle("Configuración del médico" if not primera_vez else "Bienvenido — Configuración inicial")
        self.setModal(True)
        self.setMinimumWidth(420)
        self._build()
        self._cargar()

    def _build(self) -> None:
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.nombre = QLineEdit()
        self.nombre.setPlaceholderText("Ej: María Fernández")
        self.especialidad = QLineEdit()
        self.especialidad.setPlaceholderText("Ej: Geriatría")
        self.cedula = QLineEdit()
        self.cedula.setPlaceholderText("Cédula profesional")
        self.direccion = QLineEdit()
        self.direccion.setPlaceholderText("Dirección del consultorio")
        self.telefono = QLineEdit()
        self.telefono.setPlaceholderText("Teléfono")

        form.addRow("Nombre completo*", self.nombre)
        form.addRow("Especialidad", self.especialidad)
        form.addRow("Cédula profesional*", self.cedula)
        form.addRow("Dirección", self.direccion)
        form.addRow("Teléfono", self.telefono)
        layout.addLayout(form)

        botones = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        botones.button(QDialogButtonBox.StandardButton.Save).setText("Guardar")
        botones.button(QDialogButtonBox.StandardButton.Cancel).setText("Cancelar")
        botones.accepted.connect(self._guardar)
        botones.rejected.connect(self.reject)
        layout.addWidget(botones)

    def _cargar(self) -> None:
        s = QSettings()
        self.nombre.setText(s.value("medico/nombre", "", type=str))
        self.especialidad.setText(s.value("medico/especialidad", "", type=str))
        self.cedula.setText(s.value("medico/cedula", "", type=str))
        self.direccion.setText(s.value("medico/direccion", "", type=str))
        self.telefono.setText(s.value("medico/telefono", "", type=str))

    def _guardar(self) -> None:
        nombre = self.nombre.text().strip()
        cedula = self.cedula.text().strip()
        if not nombre:
            QMessageBox.warning(self, "Falta información", "El nombre del médico es obligatorio.")
            return
        if not cedula:
            QMessageBox.warning(self, "Falta información", "La cédula profesional es obligatoria.")
            return

        s = QSettings()
        s.setValue("medico/nombre", nombre)
        s.setValue("medico/especialidad", self.especialidad.text().strip())
        s.setValue("medico/cedula", cedula)
        s.setValue("medico/direccion", self.direccion.text().strip())
        s.setValue("medico/telefono", self.telefono.text().strip())
        s.setValue("app/primera_ejecucion", False)
        s.sync()
        self.accept()
