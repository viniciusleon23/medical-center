"""Formulario modal para crear o editar un paciente."""

from __future__ import annotations

from typing import Optional

from PyQt6.QtCore import QDate
from PyQt6.QtWidgets import (
    QComboBox,
    QDateEdit,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QVBoxLayout,
)

from db.manager import DatabaseManager
from utils.fechas import calcular_edad, date_to_qdate, qdate_to_date
from utils.validaciones import join_errores, validar_paciente


SEXO_OPCIONES = [("M", "Masculino"), ("F", "Femenino"), ("O", "Otro")]


class PacienteForm(QDialog):
    """Crear (paciente_id=None) o editar (paciente_id=int) un paciente."""

    def __init__(
        self,
        db: DatabaseManager,
        paciente_id: Optional[int] = None,
        parent=None,
    ):
        super().__init__(parent)
        self.db = db
        self.paciente_id = paciente_id
        self.setWindowTitle("Editar paciente" if paciente_id else "Nuevo paciente")
        self.setModal(True)
        self.setMinimumWidth(460)
        self._build()
        if paciente_id:
            self._cargar(paciente_id)
        else:
            self._actualizar_edad()

    def _build(self) -> None:
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.nombre = QLineEdit()
        self.nombre.setPlaceholderText("Apellidos y nombres")

        self.fecha_nac = QDateEdit()
        self.fecha_nac.setCalendarPopup(True)
        self.fecha_nac.setDisplayFormat("dd/MM/yyyy")
        self.fecha_nac.setMaximumDate(QDate.currentDate())
        self.fecha_nac.setDate(QDate.currentDate().addYears(-70))
        self.fecha_nac.dateChanged.connect(self._actualizar_edad)

        self.lbl_edad = QLabel("Edad: —")

        self.sexo = QComboBox()
        for codigo, etiqueta in SEXO_OPCIONES:
            self.sexo.addItem(etiqueta, codigo)

        self.direccion = QLineEdit()
        self.telefono = QLineEdit()
        self.email = QLineEdit()

        form.addRow("Nombre completo*", self.nombre)
        form.addRow("Fecha de nacimiento", self.fecha_nac)
        form.addRow("", self.lbl_edad)
        form.addRow("Sexo", self.sexo)
        form.addRow("Dirección", self.direccion)
        form.addRow("Teléfono", self.telefono)
        form.addRow("Email", self.email)
        layout.addLayout(form)

        botones = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        botones.button(QDialogButtonBox.StandardButton.Save).setText("Guardar")
        botones.button(QDialogButtonBox.StandardButton.Cancel).setText("Cancelar")
        botones.accepted.connect(self._guardar)
        botones.rejected.connect(self.reject)
        layout.addWidget(botones)

    def _actualizar_edad(self) -> None:
        d = qdate_to_date(self.fecha_nac.date())
        edad = calcular_edad(d)
        self.lbl_edad.setText(f"Edad: {edad} años" if edad is not None else "Edad: —")

    def _cargar(self, paciente_id: int) -> None:
        p = self.db.obtener_paciente(paciente_id)
        if not p:
            QMessageBox.critical(self, "Error", "Paciente no encontrado.")
            self.reject()
            return
        self.nombre.setText(p.get("nombre_completo", "") or "")
        if p.get("fecha_nacimiento"):
            self.fecha_nac.setDate(date_to_qdate(p["fecha_nacimiento"]))
        sexo = p.get("sexo")
        if sexo:
            for i in range(self.sexo.count()):
                if self.sexo.itemData(i) == sexo:
                    self.sexo.setCurrentIndex(i)
                    break
        self.direccion.setText(p.get("direccion", "") or "")
        self.telefono.setText(p.get("telefono", "") or "")
        self.email.setText(p.get("email", "") or "")
        self._actualizar_edad()

    def _datos(self) -> dict:
        return {
            "nombre_completo": self.nombre.text().strip(),
            "fecha_nacimiento": qdate_to_date(self.fecha_nac.date()),
            "sexo": self.sexo.currentData(),
            "direccion": self.direccion.text().strip(),
            "telefono": self.telefono.text().strip(),
            "email": self.email.text().strip() or None,
        }

    def _guardar(self) -> None:
        datos = self._datos()
        errores = validar_paciente(datos)
        if errores:
            QMessageBox.warning(self, "Datos incompletos", join_errores(errores))
            return
        try:
            if self.paciente_id is None:
                self.paciente_id = self.db.crear_paciente(datos)
            else:
                self.db.actualizar_paciente(self.paciente_id, datos)
        except Exception as exc:
            QMessageBox.critical(self, "Error al guardar", str(exc))
            return
        self.accept()
