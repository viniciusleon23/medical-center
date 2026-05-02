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
        # Bloque B: placeholders. Se reemplazan en bloques C-F.
        for clave, titulo in (
            ("inicio", "Inicio"),
            ("pacientes", "Pacientes"),
            ("antecedentes", "Antecedentes"),
            ("subsecuencias", "Subsecuencias"),
            ("recetas", "Recetas"),
            ("reportes", "Reportes"),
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
        self.sidebar.seleccionar(clave)
