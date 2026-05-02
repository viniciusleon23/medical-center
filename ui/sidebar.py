"""Sidebar: navegación entre pantallas del QStackedWidget central."""

from __future__ import annotations

from PyQt6.QtCore import QSettings, Qt, pyqtSignal
from PyQt6.QtWidgets import QLabel, QListWidget, QListWidgetItem, QVBoxLayout, QWidget


SECCIONES = [
    ("__header__", "PRINCIPAL"),
    ("inicio", "Inicio"),
    ("__header__", "CLÍNICO"),
    ("pacientes", "Pacientes"),
    ("antecedentes", "Antecedentes"),
    ("subsecuencias", "Subsecuencias"),
    ("recetas", "Recetas"),
    ("__header__", "ANÁLISIS"),
    ("reportes", "Reportes"),
]


class Sidebar(QWidget):
    """QListWidget agrupado con headers deshabilitados + footer con médico."""

    seccion_seleccionada = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(220)
        self._claves: list[str] = []
        self._build()
        self._populate()
        self.refrescar_footer()

    def _build(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.lista = QListWidget()
        self.lista.setObjectName("sidebar")
        self.lista.setSelectionMode(QListWidget.SelectionMode.SingleSelection)
        self.lista.itemClicked.connect(self._on_item_clicked)
        layout.addWidget(self.lista, 1)

        self.footer = QLabel("Sin médico configurado")
        self.footer.setObjectName("sidebarFooter")
        self.footer.setWordWrap(True)
        layout.addWidget(self.footer)

    def _populate(self) -> None:
        for clave, titulo in SECCIONES:
            item = QListWidgetItem(titulo)
            if clave == "__header__":
                item.setFlags(Qt.ItemFlag.NoItemFlags)
            else:
                item.setData(Qt.ItemDataRole.UserRole, clave)
            self.lista.addItem(item)
            self._claves.append(clave)

        # Selecciona "Inicio" por defecto
        for i, c in enumerate(self._claves):
            if c == "inicio":
                self.lista.setCurrentRow(i)
                break

    def _on_item_clicked(self, item: QListWidgetItem) -> None:
        clave = item.data(Qt.ItemDataRole.UserRole)
        if clave:
            self.seccion_seleccionada.emit(str(clave))

    def seleccionar(self, clave: str) -> None:
        for i, c in enumerate(self._claves):
            if c == clave:
                self.lista.setCurrentRow(i)
                return

    def refrescar_footer(self) -> None:
        s = QSettings()
        nombre = s.value("medico/nombre", "", type=str)
        especialidad = s.value("medico/especialidad", "", type=str)
        if nombre:
            texto = f"Dr(a). {nombre}"
            if especialidad:
                texto += f"\n{especialidad}"
        else:
            texto = "Sin médico configurado"
        self.footer.setText(texto)
