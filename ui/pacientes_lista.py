"""Lista de pacientes con búsqueda en tiempo real y paginación."""

from __future__ import annotations

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from db.manager import DatabaseManager
from ui.paciente_form import PacienteForm
from utils.fechas import calcular_edad, formato_humano

PAGINA_TAM = 50

SEXO_LABEL = {"M": "Masculino", "F": "Femenino", "O": "Otro"}


class PacientesLista(QWidget):
    expediente_solicitado = pyqtSignal(int)

    def __init__(self, db: DatabaseManager, parent=None):
        super().__init__(parent)
        self.db = db
        self.filtro: str = ""
        self.pagina: int = 0
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self.recargar)
        self._build()
        self.recargar()

    def _build(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(12)

        titulo = QLabel("Pacientes")
        titulo.setProperty("heading", True)
        layout.addWidget(titulo)

        barra = QHBoxLayout()
        self.busqueda = QLineEdit()
        self.busqueda.setPlaceholderText("Buscar por nombre, teléfono o email…")
        self.busqueda.textChanged.connect(self._on_busqueda_cambiada)
        barra.addWidget(self.busqueda, 1)

        self.btn_nuevo = QPushButton("+ Nuevo paciente")
        self.btn_nuevo.clicked.connect(self.nuevo_paciente)
        barra.addWidget(self.btn_nuevo)
        layout.addLayout(barra)

        self.tabla = QTableWidget(0, 6)
        self.tabla.setHorizontalHeaderLabels(
            ["Nombre", "Edad", "Teléfono", "Sexo", "Fecha registro", "Acciones"]
        )
        self.tabla.verticalHeader().setVisible(False)
        self.tabla.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tabla.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabla.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.tabla.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for col in (1, 2, 3, 4, 5):
            self.tabla.horizontalHeader().setSectionResizeMode(
                col, QHeaderView.ResizeMode.ResizeToContents
            )
        self.tabla.cellDoubleClicked.connect(self._on_doble_click)
        layout.addWidget(self.tabla, 1)

        # Paginación
        pag = QHBoxLayout()
        self.lbl_estado = QLabel("")
        pag.addWidget(self.lbl_estado, 1)
        self.btn_prev = QPushButton("← Anterior")
        self.btn_prev.setProperty("secondary", True)
        self.btn_prev.clicked.connect(self._pagina_anterior)
        self.btn_next = QPushButton("Siguiente →")
        self.btn_next.setProperty("secondary", True)
        self.btn_next.clicked.connect(self._pagina_siguiente)
        pag.addWidget(self.btn_prev)
        pag.addWidget(self.btn_next)
        layout.addLayout(pag)

    def _on_busqueda_cambiada(self, texto: str) -> None:
        self.filtro = texto.strip()
        self.pagina = 0
        self._timer.start(250)

    def recargar(self) -> None:
        total = self.db.contar_pacientes(self.filtro or None)
        if total > PAGINA_TAM:
            offset = self.pagina * PAGINA_TAM
            pacientes = self.db.listar_pacientes(
                self.filtro or None, limit=PAGINA_TAM, offset=offset
            )
            self.btn_prev.setVisible(True)
            self.btn_next.setVisible(True)
            self.btn_prev.setEnabled(self.pagina > 0)
            self.btn_next.setEnabled(offset + PAGINA_TAM < total)
            paginas = (total + PAGINA_TAM - 1) // PAGINA_TAM
            self.lbl_estado.setText(
                f"Página {self.pagina + 1} de {paginas} — {total} pacientes"
            )
        else:
            pacientes = self.db.listar_pacientes(self.filtro or None)
            self.btn_prev.setVisible(False)
            self.btn_next.setVisible(False)
            self.lbl_estado.setText(f"{total} paciente{'s' if total != 1 else ''}")

        self._poblar(pacientes)

    def _poblar(self, pacientes: list[dict]) -> None:
        self.tabla.setRowCount(len(pacientes))
        for fila, p in enumerate(pacientes):
            nombre_item = QTableWidgetItem(p.get("nombre_completo", ""))
            nombre_item.setData(Qt.ItemDataRole.UserRole, p["id"])
            self.tabla.setItem(fila, 0, nombre_item)

            edad = calcular_edad(p.get("fecha_nacimiento"))
            self.tabla.setItem(fila, 1, QTableWidgetItem("—" if edad is None else str(edad)))
            self.tabla.setItem(fila, 2, QTableWidgetItem(p.get("telefono") or "—"))
            self.tabla.setItem(fila, 3, QTableWidgetItem(SEXO_LABEL.get(p.get("sexo"), "—")))
            self.tabla.setItem(fila, 4, QTableWidgetItem(formato_humano(p.get("fecha_registro"))))

            btn = QPushButton("Ver expediente")
            btn.clicked.connect(lambda _=False, pid=p["id"]: self.expediente_solicitado.emit(pid))
            self.tabla.setCellWidget(fila, 5, btn)

    def _on_doble_click(self, fila: int, _col: int) -> None:
        item = self.tabla.item(fila, 0)
        if item is None:
            return
        pid = item.data(Qt.ItemDataRole.UserRole)
        if pid:
            self.expediente_solicitado.emit(int(pid))

    def _pagina_anterior(self) -> None:
        if self.pagina > 0:
            self.pagina -= 1
            self.recargar()

    def _pagina_siguiente(self) -> None:
        self.pagina += 1
        self.recargar()

    def nuevo_paciente(self) -> None:
        dlg = PacienteForm(self.db, parent=self)
        if dlg.exec() == PacienteForm.DialogCode.Accepted:
            self.recargar()
            QMessageBox.information(self, "Listo", "Paciente registrado correctamente.")
