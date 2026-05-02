"""Formulario de subsecuencia: consulta de seguimiento."""

from __future__ import annotations

from typing import Optional

from PyQt6.QtCore import QDate
from PyQt6.QtWidgets import (
    QComboBox,
    QDateEdit,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QMessageBox,
    QTextEdit,
    QVBoxLayout,
)

from db.manager import DatabaseManager
from ui.receta_form import RecetaForm
from utils.fechas import date_to_qdate, qdate_to_date
from utils.validaciones import join_errores, validar_subsecuencia


class SubsecuenciaForm(QDialog):
    """Crear o editar una subsecuencia. Permite vincular receta existente o nueva."""

    def __init__(
        self,
        db: DatabaseManager,
        paciente_id: int,
        subsecuencia_id: Optional[int] = None,
        parent=None,
    ):
        super().__init__(parent)
        self.db = db
        self.paciente_id = paciente_id
        self.subsecuencia_id = subsecuencia_id
        self.setWindowTitle("Editar subsecuencia" if subsecuencia_id else "Nueva subsecuencia")
        self.setModal(True)
        self.setMinimumWidth(560)
        self._build()
        self._cargar_recetas()
        if subsecuencia_id:
            self._cargar(subsecuencia_id)

    def _build(self) -> None:
        outer = QVBoxLayout(self)
        form = QFormLayout()

        self.fecha = QDateEdit()
        self.fecha.setCalendarPopup(True)
        self.fecha.setDisplayFormat("dd/MM/yyyy")
        self.fecha.setDate(QDate.currentDate())
        self.fecha.setMaximumDate(QDate.currentDate())

        self.motivo = QLineEdit()

        self.polifarmacia = QTextEdit()
        self.polifarmacia.setMaximumHeight(80)
        self.valoracion = QTextEdit()
        self.valoracion.setMaximumHeight(100)
        self.exploracion = QTextEdit()
        self.exploracion.setMaximumHeight(100)

        self.combo_receta = QComboBox()
        self.combo_receta.addItem("— Sin receta —", None)
        self.combo_receta.addItem("+ Crear nueva receta…", "__nueva__")
        self.combo_receta.currentIndexChanged.connect(self._on_receta_cambia)

        form.addRow("Fecha de consulta*", self.fecha)
        form.addRow("Motivo", self.motivo)
        form.addRow("Polifarmacia", self.polifarmacia)
        form.addRow("Valoración geriátrica", self.valoracion)
        form.addRow("Exploración", self.exploracion)
        form.addRow("Receta vinculada", self.combo_receta)
        outer.addLayout(form)

        bb = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        bb.button(QDialogButtonBox.StandardButton.Save).setText("Guardar")
        bb.button(QDialogButtonBox.StandardButton.Cancel).setText("Cancelar")
        bb.accepted.connect(self._guardar)
        bb.rejected.connect(self.reject)
        outer.addWidget(bb)

    def _cargar_recetas(self, seleccionar_id: Optional[int] = None) -> None:
        # Limpiar todo salvo "Sin receta" y "Crear nueva"
        while self.combo_receta.count() > 2:
            self.combo_receta.removeItem(2)

        for r in self.db.recetas_de_paciente(self.paciente_id):
            etiqueta = (r.get("prescripcion") or "")[:50]
            if r.get("gramaje"):
                etiqueta = f"[{r['gramaje']}] {etiqueta}"
            etiqueta = f"#{r['id']} — {etiqueta or 'Receta'}"
            self.combo_receta.addItem(etiqueta, r["id"])
            if seleccionar_id == r["id"]:
                self.combo_receta.setCurrentIndex(self.combo_receta.count() - 1)

    def _on_receta_cambia(self, _idx: int) -> None:
        valor = self.combo_receta.currentData()
        if valor == "__nueva__":
            dlg = RecetaForm(self.db, self.paciente_id, parent=self)
            nuevo_id = {"id": None}
            dlg.receta_guardada.connect(lambda rid: nuevo_id.update({"id": rid}))
            if dlg.exec() == RecetaForm.DialogCode.Accepted and nuevo_id["id"]:
                self._cargar_recetas(seleccionar_id=nuevo_id["id"])
            else:
                # vuelve a "Sin receta"
                self.combo_receta.setCurrentIndex(0)

    def _cargar(self, subsec_id: int) -> None:
        s = self.db.obtener_subsecuencia(subsec_id)
        if not s:
            QMessageBox.critical(self, "Error", "Subsecuencia no encontrada.")
            self.reject()
            return
        if s.get("fecha_consulta"):
            self.fecha.setDate(date_to_qdate(s["fecha_consulta"]))
        self.motivo.setText(s.get("motivo") or "")
        self.polifarmacia.setPlainText(s.get("polifarmacia") or "")
        self.valoracion.setPlainText(s.get("valoracion_geriatrica") or "")
        self.exploracion.setPlainText(s.get("exploracion") or "")
        if s.get("receta_id"):
            for i in range(self.combo_receta.count()):
                if self.combo_receta.itemData(i) == s["receta_id"]:
                    self.combo_receta.setCurrentIndex(i)
                    break

    def _datos(self) -> dict:
        receta = self.combo_receta.currentData()
        receta_id = receta if isinstance(receta, int) else None
        return {
            "paciente_id": self.paciente_id,
            "receta_id": receta_id,
            "fecha_consulta": qdate_to_date(self.fecha.date()),
            "motivo": self.motivo.text().strip() or None,
            "polifarmacia": self.polifarmacia.toPlainText().strip() or None,
            "valoracion_geriatrica": self.valoracion.toPlainText().strip() or None,
            "exploracion": self.exploracion.toPlainText().strip() or None,
        }

    def _guardar(self) -> None:
        datos = self._datos()
        errores = validar_subsecuencia(datos)
        if errores:
            QMessageBox.warning(self, "Datos incompletos", join_errores(errores))
            return
        try:
            if self.subsecuencia_id is None:
                self.subsecuencia_id = self.db.crear_subsecuencia(datos)
            else:
                self.db.actualizar_subsecuencia(self.subsecuencia_id, datos)
        except Exception as exc:
            QMessageBox.critical(self, "Error al guardar", str(exc))
            return
        self.accept()
