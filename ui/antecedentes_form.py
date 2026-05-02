"""Formulario de antecedentes clínicos con adjuntos de imágenes (estudios)."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from PyQt6.QtCore import QSize, Qt
from PyQt6.QtGui import QIcon, QPixmap
from PyQt6.QtWidgets import (
    QDateEdit,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
)

from db.manager import DatabaseManager
from utils.fechas import date_to_qdate, qdate_to_date
from utils.imagenes import (
    EXTENSIONES_VALIDAS,
    copiar_imagen_estudio,
    deserializar_rutas,
    eliminar_imagen,
    serializar_rutas,
)


class AntecedentesForm(QDialog):
    """Edita el antecedente principal del paciente (UPSERT)."""

    def __init__(self, db: DatabaseManager, paciente_id: int, parent=None):
        super().__init__(parent)
        self.db = db
        self.paciente_id = paciente_id
        self.imagenes: list[str] = []
        self._imagenes_iniciales: list[str] = []
        self.setWindowTitle("Antecedentes clínicos")
        self.setModal(True)
        self.resize(680, 720)
        self._build()
        self._cargar()

    def _build(self) -> None:
        outer = QVBoxLayout(self)
        form = QFormLayout()

        self.enfermedad = QLineEdit()
        self.fecha_inicio = QDateEdit()
        self.fecha_inicio.setCalendarPopup(True)
        self.fecha_inicio.setDisplayFormat("dd/MM/yyyy")
        self.fecha_inicio.setSpecialValueText("Sin fecha")
        self.fecha_inicio.setMinimumDate(self.fecha_inicio.minimumDate())
        self.fecha_inicio.setDate(self.fecha_inicio.minimumDate())

        self.tratamiento = QTextEdit()
        self.tratamiento.setMaximumHeight(80)
        self.cirugias = QTextEdit()
        self.cirugias.setMaximumHeight(80)
        self.motivo = QTextEdit()
        self.motivo.setMaximumHeight(80)
        self.exploracion = QTextEdit()
        self.exploracion.setMaximumHeight(80)
        self.padecimiento = QTextEdit()
        self.padecimiento.setMaximumHeight(100)

        form.addRow("Enfermedad presente", self.enfermedad)
        form.addRow("Inicio de la enfermedad", self.fecha_inicio)
        form.addRow("Padecimiento actual", self.padecimiento)
        form.addRow("Tratamiento", self.tratamiento)
        form.addRow("Cirugías previas", self.cirugias)
        form.addRow("Motivo de consulta", self.motivo)
        form.addRow("Exploración física", self.exploracion)
        outer.addLayout(form)

        # Estudios de laboratorio (imágenes)
        gb = QGroupBox("Estudios de laboratorio (imágenes)")
        gv = QVBoxLayout(gb)

        botones_img = QHBoxLayout()
        self.btn_adjuntar = QPushButton("+ Adjuntar imagen")
        self.btn_adjuntar.setProperty("secondary", True)
        self.btn_adjuntar.clicked.connect(self._adjuntar)
        self.btn_quitar = QPushButton("Quitar seleccionada")
        self.btn_quitar.setProperty("secondary", True)
        self.btn_quitar.clicked.connect(self._quitar)
        botones_img.addWidget(self.btn_adjuntar)
        botones_img.addWidget(self.btn_quitar)
        botones_img.addStretch(1)
        gv.addLayout(botones_img)

        self.lista_imgs = QListWidget()
        self.lista_imgs.setViewMode(QListWidget.ViewMode.IconMode)
        self.lista_imgs.setIconSize(QSize(120, 120))
        self.lista_imgs.setResizeMode(QListWidget.ResizeMode.Adjust)
        self.lista_imgs.setSpacing(8)
        self.lista_imgs.setFixedHeight(180)
        gv.addWidget(self.lista_imgs)
        outer.addWidget(gb)

        self.lbl_info = QLabel(
            f"Formatos soportados: {', '.join(sorted(EXTENSIONES_VALIDAS))}"
        )
        self.lbl_info.setStyleSheet("color:#6F7B89;")
        outer.addWidget(self.lbl_info)

        bb = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        bb.button(QDialogButtonBox.StandardButton.Save).setText("Guardar")
        bb.button(QDialogButtonBox.StandardButton.Cancel).setText("Cancelar")
        bb.accepted.connect(self._guardar)
        bb.rejected.connect(self.reject)
        outer.addWidget(bb)

    def _cargar(self) -> None:
        a = self.db.antecedentes_principal(self.paciente_id)
        if not a:
            return
        self.enfermedad.setText(a.get("enfermedad_presente") or "")
        if a.get("fecha_inicio_enfermedad"):
            self.fecha_inicio.setDate(date_to_qdate(a["fecha_inicio_enfermedad"]))
        self.tratamiento.setPlainText(a.get("tratamiento") or "")
        self.cirugias.setPlainText(a.get("cirugias_previas") or "")
        self.motivo.setPlainText(a.get("motivo_consulta") or "")
        self.exploracion.setPlainText(a.get("exploracion") or "")
        self.padecimiento.setPlainText(a.get("padecimiento") or "")
        self.imagenes = list(deserializar_rutas(a.get("estudios_laboratorio")))
        self._imagenes_iniciales = list(self.imagenes)
        self._refrescar_thumbnails()

    def _refrescar_thumbnails(self) -> None:
        self.lista_imgs.clear()
        for ruta in self.imagenes:
            item = QListWidgetItem(Path(ruta).name)
            pix = QPixmap(ruta)
            if not pix.isNull():
                pix = pix.scaled(
                    120, 120,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
                item.setIcon(QIcon(pix))
            item.setData(Qt.ItemDataRole.UserRole, ruta)
            self.lista_imgs.addItem(item)

    def _adjuntar(self) -> None:
        rutas, _ = QFileDialog.getOpenFileNames(
            self,
            "Seleccionar imagen(es)",
            "",
            "Imágenes (*.jpg *.jpeg *.png)",
        )
        if not rutas:
            return
        for ruta in rutas:
            try:
                destino = copiar_imagen_estudio(ruta, self.paciente_id)
            except (ValueError, FileNotFoundError) as exc:
                QMessageBox.warning(self, "No se pudo adjuntar", str(exc))
                continue
            self.imagenes.append(destino)
        self._refrescar_thumbnails()

    def _quitar(self) -> None:
        item = self.lista_imgs.currentItem()
        if not item:
            return
        ruta = item.data(Qt.ItemDataRole.UserRole)
        confirmar = QMessageBox.question(
            self, "Quitar imagen",
            f"¿Eliminar «{Path(ruta).name}»? El archivo se borra al guardar.",
        )
        if confirmar == QMessageBox.StandardButton.Yes:
            if ruta in self.imagenes:
                self.imagenes.remove(ruta)
            self._refrescar_thumbnails()

    def _datos(self) -> dict:
        fecha = qdate_to_date(self.fecha_inicio.date())
        if fecha == qdate_to_date(self.fecha_inicio.minimumDate()):
            fecha = None
        return {
            "enfermedad_presente": self.enfermedad.text().strip() or None,
            "fecha_inicio_enfermedad": fecha,
            "tratamiento": self.tratamiento.toPlainText().strip() or None,
            "cirugias_previas": self.cirugias.toPlainText().strip() or None,
            "motivo_consulta": self.motivo.toPlainText().strip() or None,
            "exploracion": self.exploracion.toPlainText().strip() or None,
            "padecimiento": self.padecimiento.toPlainText().strip() or None,
            "estudios_laboratorio": serializar_rutas(self.imagenes) if self.imagenes else None,
        }

    def _guardar(self) -> None:
        try:
            self.db.upsert_antecedentes(self.paciente_id, self._datos())
        except Exception as exc:
            QMessageBox.critical(self, "Error al guardar", str(exc))
            return
        # Limpia archivos físicos eliminados
        for r in self._imagenes_iniciales:
            if r not in self.imagenes:
                eliminar_imagen(r)
        self.accept()
