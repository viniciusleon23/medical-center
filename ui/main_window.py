"""Ventana principal: sidebar + QStackedWidget con todas las pantallas."""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from db.manager import DatabaseManager
from ui.dashboard import Dashboard
from ui.paciente_expediente import PacienteExpediente
from ui.pacientes_lista import PacientesLista
from ui.reportes import Reportes
from ui.sidebar import Sidebar


class _Placeholder(QWidget):
    """Pantalla en blanco con título — reemplazada en bloques C/D/E/F."""

    def __init__(self, titulo: str, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        lbl = QLabel(titulo)
        lbl.setProperty("heading", True)
        layout.addWidget(lbl, 0, Qt.AlignmentFlag.AlignTop)
        sub = QLabel("Pantalla en construcción.")
        sub.setProperty("subheading", True)
        layout.addWidget(sub, 0, Qt.AlignmentFlag.AlignTop)
        layout.addStretch(1)


class MainWindow(QMainWindow):
    def __init__(self, db: DatabaseManager):
        super().__init__()
        self.db = db
        self.setWindowTitle("Consultorio Geriátrico")
        self.resize(1200, 760)
        self._panes: dict[str, QWidget] = {}
        self._build()

    def _build(self) -> None:
        central = QWidget()
        h = QHBoxLayout(central)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(0)

        self.sidebar = Sidebar()
        self.sidebar.seccion_seleccionada.connect(self.cambiar_pantalla)
        h.addWidget(self.sidebar)

        self.stack = QStackedWidget()
        h.addWidget(self.stack, 1)

        self._registrar_panes()
        self.setCentralWidget(central)

        self.statusBar().showMessage("Listo")
        self.cambiar_pantalla("inicio")

    def _registrar_panes(self) -> None:
        # Inicio (dashboard) — Bloque E
        self.dashboard_widget = Dashboard(self.db)
        self.dashboard_widget.paciente_solicitado.connect(self.mostrar_expediente)
        self._registrar("inicio", self.dashboard_widget)

        # Pacientes (Bloque C)
        self.pacientes_widget = PacientesLista(self.db)
        self.pacientes_widget.expediente_solicitado.connect(self.mostrar_expediente)
        self._registrar("pacientes", self.pacientes_widget)

        self.expediente_widget = PacienteExpediente(self.db)
        self.expediente_widget.volver_solicitado.connect(self._volver_a_pacientes)
        self._registrar("expediente", self.expediente_widget)

        # Reportes (Bloque F)
        self.reportes_widget = Reportes(self.db)
        self._registrar("reportes", self.reportes_widget)

        # Las secciones "antecedentes", "subsecuencias" y "recetas" del sidebar
        # son atajos: redirigen a la pantalla de pacientes (donde se gestionan
        # vía expediente). Mantenemos placeholders por si en una v2 se separan.
        for clave, titulo in (
            ("antecedentes", "Antecedentes"),
            ("subsecuencias", "Subsecuencias"),
            ("recetas", "Recetas"),
        ):
            self._registrar(clave, _Placeholder(titulo))

    def _registrar(self, clave: str, widget: QWidget) -> None:
        if clave in self._panes:
            old = self._panes[clave]
            idx = self.stack.indexOf(old)
            if idx != -1:
                self.stack.removeWidget(old)
            old.deleteLater()
        self._panes[clave] = widget
        self.stack.addWidget(widget)

    def cambiar_pantalla(self, clave: str) -> None:
        widget = self._panes.get(clave)
        if widget is None:
            return
        self.stack.setCurrentWidget(widget)
        # "expediente" no está en el sidebar; no actualices selección.
        if clave != "expediente":
            self.sidebar.seleccionar(clave)
        if clave == "pacientes" and hasattr(self, "pacientes_widget"):
            self.pacientes_widget.recargar()
        elif clave == "inicio" and hasattr(self, "dashboard_widget"):
            self.dashboard_widget.recargar()
        elif clave == "reportes" and hasattr(self, "reportes_widget"):
            self.reportes_widget.recargar()

    def mostrar_expediente(self, paciente_id: int) -> None:
        self.expediente_widget.set_paciente(paciente_id)
        self.cambiar_pantalla("expediente")

    def _volver_a_pacientes(self) -> None:
        self.cambiar_pantalla("pacientes")
