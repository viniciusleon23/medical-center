"""Expediente completo del paciente: header + 3 tabs (antecedentes/subsec/receta)."""

from __future__ import annotations

from typing import Optional

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from db.manager import DatabaseManager
from ui.paciente_form import PacienteForm
from utils.fechas import calcular_edad, formato_humano
from utils.imagenes import deserializar_rutas


SEXO_LABEL = {"M": "Masculino", "F": "Femenino", "O": "Otro"}


class PacienteExpediente(QWidget):
    """Vista de expediente. Recibe paciente_id y refresca al setearse."""

    volver_solicitado = pyqtSignal()

    def __init__(self, db: DatabaseManager, parent=None):
        super().__init__(parent)
        self.db = db
        self.paciente_id: Optional[int] = None
        self._build()

    # --------------------------------------------------------------
    # UI
    # --------------------------------------------------------------
    def _build(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(12)

        # Header
        header_row = QHBoxLayout()
        cabecera = QVBoxLayout()
        self.lbl_nombre = QLabel("—")
        self.lbl_nombre.setProperty("heading", True)
        self.lbl_meta = QLabel("")
        self.lbl_meta.setProperty("subheading", True)
        cabecera.addWidget(self.lbl_nombre)
        cabecera.addWidget(self.lbl_meta)
        self.lbl_contacto = QLabel("")
        cabecera.addWidget(self.lbl_contacto)
        header_row.addLayout(cabecera, 1)

        botones = QVBoxLayout()
        botones.setSpacing(6)
        self.btn_volver = QPushButton("← Volver")
        self.btn_volver.setProperty("secondary", True)
        self.btn_volver.clicked.connect(self.volver_solicitado.emit)
        self.btn_editar = QPushButton("Editar paciente")
        self.btn_editar.setProperty("secondary", True)
        self.btn_editar.clicked.connect(self._editar_paciente)
        self.btn_nueva_subsec = QPushButton("Nueva subsecuencia")
        self.btn_nueva_subsec.clicked.connect(self._nueva_subsecuencia)
        self.btn_nueva_receta = QPushButton("Nueva receta")
        self.btn_nueva_receta.clicked.connect(self._nueva_receta)
        self.btn_pdf = QPushButton("Exportar expediente PDF")
        self.btn_pdf.clicked.connect(self._exportar_pdf)
        self.btn_eliminar = QPushButton("Eliminar paciente")
        self.btn_eliminar.setProperty("danger", True)
        self.btn_eliminar.clicked.connect(self._eliminar)

        for b in (
            self.btn_volver, self.btn_editar, self.btn_nueva_subsec,
            self.btn_nueva_receta, self.btn_pdf, self.btn_eliminar,
        ):
            botones.addWidget(b)
        botones.addStretch(1)
        header_row.addLayout(botones)
        layout.addLayout(header_row)

        # Tabs
        self.tabs = QTabWidget()
        self.tab_antecedentes = self._build_tab_antecedentes()
        self.tab_subsecuencias = self._build_tab_subsecuencias()
        self.tab_recetas = self._build_tab_recetas()
        self.tabs.addTab(self.tab_antecedentes, "Antecedentes")
        self.tabs.addTab(self.tab_subsecuencias, "Subsecuencias")
        self.tabs.addTab(self.tab_recetas, "Recetas")
        layout.addWidget(self.tabs, 1)

    def _build_tab_antecedentes(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        self.btn_editar_antec = QPushButton("Editar antecedentes")
        self.btn_editar_antec.setProperty("secondary", True)
        self.btn_editar_antec.clicked.connect(self._editar_antecedentes)
        v.addWidget(self.btn_editar_antec, 0, Qt.AlignmentFlag.AlignLeft)

        self.txt_antecedentes = QTextBrowser()
        self.txt_antecedentes.setOpenExternalLinks(True)
        v.addWidget(self.txt_antecedentes, 1)
        return w

    def _build_tab_subsecuencias(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        self.tabla_subsec = QTableWidget(0, 4)
        self.tabla_subsec.setHorizontalHeaderLabels(
            ["Fecha", "Motivo", "Polifarmacia", "Receta vinculada"]
        )
        self.tabla_subsec.verticalHeader().setVisible(False)
        self.tabla_subsec.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tabla_subsec.horizontalHeader().setSectionResizeMode(
            1, QHeaderView.ResizeMode.Stretch
        )
        v.addWidget(self.tabla_subsec)
        return w

    def _build_tab_recetas(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        self.tabla_recetas = QTableWidget(0, 4)
        self.tabla_recetas.setHorizontalHeaderLabels(
            ["Fecha", "Gramaje", "Presentación", "Prescripción"]
        )
        self.tabla_recetas.verticalHeader().setVisible(False)
        self.tabla_recetas.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tabla_recetas.horizontalHeader().setSectionResizeMode(
            3, QHeaderView.ResizeMode.Stretch
        )
        v.addWidget(self.tabla_recetas)
        return w

    # --------------------------------------------------------------
    # Carga / refresco
    # --------------------------------------------------------------
    def set_paciente(self, paciente_id: int) -> None:
        self.paciente_id = paciente_id
        self.recargar()

    def recargar(self) -> None:
        if not self.paciente_id:
            return
        p = self.db.obtener_paciente(self.paciente_id)
        if not p:
            QMessageBox.warning(self, "No encontrado", "El paciente fue eliminado.")
            self.volver_solicitado.emit()
            return

        self.lbl_nombre.setText(p.get("nombre_completo", ""))
        edad = calcular_edad(p.get("fecha_nacimiento"))
        sexo = SEXO_LABEL.get(p.get("sexo"), "—")
        meta = []
        if edad is not None:
            meta.append(f"{edad} años")
        meta.append(sexo)
        if p.get("fecha_registro"):
            meta.append(f"Registrado: {formato_humano(p['fecha_registro'])}")
        self.lbl_meta.setText("  •  ".join(meta))
        contacto = []
        if p.get("telefono"):
            contacto.append(f"Tel: {p['telefono']}")
        if p.get("email"):
            contacto.append(f"Email: {p['email']}")
        if p.get("direccion"):
            contacto.append(p["direccion"])
        self.lbl_contacto.setText("  •  ".join(contacto) if contacto else "")

        self._cargar_antecedentes()
        self._cargar_subsecuencias()
        self._cargar_recetas()

    def _cargar_antecedentes(self) -> None:
        a = self.db.antecedentes_principal(self.paciente_id)
        if not a:
            self.txt_antecedentes.setHtml(
                "<p style='color:#6F7B89'>Sin antecedentes registrados. Use el botón "
                "<b>Editar antecedentes</b> para capturar la información.</p>"
            )
            return
        partes: list[str] = []

        def fila(label: str, valor) -> None:
            if valor:
                partes.append(f"<b>{label}:</b> {valor}<br>")

        fila("Padecimiento actual", a.get("padecimiento"))
        fila("Enfermedad presente", a.get("enfermedad_presente"))
        fila("Inicio de la enfermedad", formato_humano(a.get("fecha_inicio_enfermedad")))
        fila("Tratamiento", a.get("tratamiento"))
        fila("Cirugías previas", a.get("cirugias_previas"))
        fila("Motivo de consulta", a.get("motivo_consulta"))
        fila("Exploración", a.get("exploracion"))
        rutas = deserializar_rutas(a.get("estudios_laboratorio"))
        if rutas:
            partes.append("<br><b>Estudios de laboratorio:</b><br>")
            for r in rutas:
                partes.append(f'<a href="file://{r}">{r}</a><br>')
        self.txt_antecedentes.setHtml("".join(partes) or "<p>Sin datos.</p>")

    def _cargar_subsecuencias(self) -> None:
        subs = self.db.subsecuencias_de_paciente(self.paciente_id, orden="desc")
        self.tabla_subsec.setRowCount(len(subs))
        for fila, s in enumerate(subs):
            self.tabla_subsec.setItem(fila, 0, QTableWidgetItem(formato_humano(s.get("fecha_consulta"))))
            self.tabla_subsec.setItem(fila, 1, QTableWidgetItem(s.get("motivo") or ""))
            self.tabla_subsec.setItem(fila, 2, QTableWidgetItem(s.get("polifarmacia") or ""))
            rec_id = s.get("receta_id")
            self.tabla_subsec.setItem(fila, 3, QTableWidgetItem(f"#{rec_id}" if rec_id else "—"))

    def _cargar_recetas(self) -> None:
        rec = self.db.recetas_de_paciente(self.paciente_id)
        self.tabla_recetas.setRowCount(len(rec))
        for fila, r in enumerate(rec):
            self.tabla_recetas.setItem(fila, 0, QTableWidgetItem(formato_humano(r.get("fecha_creacion"))))
            self.tabla_recetas.setItem(fila, 1, QTableWidgetItem(r.get("gramaje") or ""))
            self.tabla_recetas.setItem(fila, 2, QTableWidgetItem(r.get("presentacion") or ""))
            self.tabla_recetas.setItem(fila, 3, QTableWidgetItem(r.get("prescripcion") or ""))

    # --------------------------------------------------------------
    # Acciones (algunas se completan en bloques D / E)
    # --------------------------------------------------------------
    def _editar_paciente(self) -> None:
        if not self.paciente_id:
            return
        dlg = PacienteForm(self.db, paciente_id=self.paciente_id, parent=self)
        if dlg.exec() == PacienteForm.DialogCode.Accepted:
            self.recargar()

    def _editar_antecedentes(self) -> None:
        # Conectado en Bloque D al import-time de AntecedentesForm
        try:
            from ui.antecedentes_form import AntecedentesForm
        except ImportError:
            QMessageBox.information(self, "Pendiente", "Formulario disponible en la próxima fase.")
            return
        dlg = AntecedentesForm(self.db, self.paciente_id, parent=self)
        if dlg.exec() == AntecedentesForm.DialogCode.Accepted:
            self.recargar()

    def _nueva_subsecuencia(self) -> None:
        try:
            from ui.subsecuencia_form import SubsecuenciaForm
        except ImportError:
            QMessageBox.information(self, "Pendiente", "Formulario disponible en la próxima fase.")
            return
        dlg = SubsecuenciaForm(self.db, self.paciente_id, parent=self)
        if dlg.exec() == SubsecuenciaForm.DialogCode.Accepted:
            self.recargar()

    def _nueva_receta(self) -> None:
        try:
            from ui.receta_form import RecetaForm
        except ImportError:
            QMessageBox.information(self, "Pendiente", "Formulario disponible en la próxima fase.")
            return
        dlg = RecetaForm(self.db, self.paciente_id, parent=self)
        if dlg.exec() == RecetaForm.DialogCode.Accepted:
            self.recargar()

    def _exportar_pdf(self) -> None:
        try:
            from utils.pdf_expediente import exportar_expediente
        except ImportError:
            QMessageBox.information(self, "Pendiente", "Exportador de PDF disponible en la próxima fase.")
            return
        try:
            ruta = exportar_expediente(self.paciente_id, self.db)
            self._abrir_pdf(ruta)
            QMessageBox.information(self, "Listo", f"PDF generado en:\n{ruta}")
        except Exception as exc:
            QMessageBox.critical(self, "Error al exportar", str(exc))

    def _abrir_pdf(self, ruta) -> None:
        import os
        import subprocess
        import sys as _sys

        ruta_str = str(ruta)
        if _sys.platform.startswith("win"):
            os.startfile(ruta_str)  # type: ignore[attr-defined]
        elif _sys.platform == "darwin":
            subprocess.run(["open", ruta_str], check=False)
        else:
            subprocess.run(["xdg-open", ruta_str], check=False)

    def _eliminar(self) -> None:
        if not self.paciente_id:
            return
        p = self.db.obtener_paciente(self.paciente_id)
        if not p:
            return
        nombre = p.get("nombre_completo", "")
        r1 = QMessageBox.question(
            self,
            "Eliminar paciente",
            f"¿Eliminar a «{nombre}»?\nSe borrarán también sus antecedentes, recetas y subsecuencias.",
        )
        if r1 != QMessageBox.StandardButton.Yes:
            return
        r2 = QMessageBox.warning(
            self,
            "Confirmación final",
            "Esta acción NO se puede deshacer. ¿Continuar?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if r2 != QMessageBox.StandardButton.Yes:
            return
        if self.db.eliminar_paciente(self.paciente_id):
            self.paciente_id = None
            self.volver_solicitado.emit()
