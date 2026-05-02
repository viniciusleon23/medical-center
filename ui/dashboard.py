"""Pantalla de inicio: 4 tarjetas + tabla pacientes recientes + actividad."""

from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from db.manager import DatabaseManager
from ui.widgets.tarjeta_metrica import TarjetaMetrica
from utils.fechas import calcular_edad, formato_humano


class Dashboard(QWidget):
    """Vista de inicio con métricas reales del DatabaseManager."""

    paciente_solicitado = pyqtSignal(int)

    def __init__(self, db: DatabaseManager, parent=None):
        super().__init__(parent)
        self.db = db
        self._build()

    def _build(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        encabezado = QHBoxLayout()
        titulo = QLabel("Inicio")
        titulo.setProperty("heading", True)
        encabezado.addWidget(titulo, 1)
        self.btn_refrescar = QPushButton("Actualizar")
        self.btn_refrescar.setProperty("secondary", True)
        self.btn_refrescar.clicked.connect(self.recargar)
        encabezado.addWidget(self.btn_refrescar)
        layout.addLayout(encabezado)

        # 4 tarjetas
        grid = QGridLayout()
        grid.setSpacing(12)
        self.t_total = TarjetaMetrica("Total pacientes")
        self.t_hoy = TarjetaMetrica("Consultas hoy")
        self.t_recetas = TarjetaMetrica("Recetas del mes")
        self.t_completos = TarjetaMetrica("Expedientes completos")
        grid.addWidget(self.t_total, 0, 0)
        grid.addWidget(self.t_hoy, 0, 1)
        grid.addWidget(self.t_recetas, 0, 2)
        grid.addWidget(self.t_completos, 0, 3)
        layout.addLayout(grid)

        # Sección inferior: pacientes recientes + actividad
        inferior = QHBoxLayout()
        inferior.setSpacing(12)

        gb_pac = QGroupBox("Pacientes recientes")
        v1 = QVBoxLayout(gb_pac)
        self.tabla_pac = QTableWidget(0, 4)
        self.tabla_pac.setHorizontalHeaderLabels(
            ["Nombre", "Edad", "Última consulta", "Estado"]
        )
        self.tabla_pac.verticalHeader().setVisible(False)
        self.tabla_pac.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tabla_pac.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabla_pac.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.tabla_pac.cellDoubleClicked.connect(self._abrir_paciente)
        v1.addWidget(self.tabla_pac)
        inferior.addWidget(gb_pac, 2)

        gb_act = QGroupBox("Actividad reciente")
        v2 = QVBoxLayout(gb_act)
        self.lista_act = QListWidget()
        self.lista_act.itemDoubleClicked.connect(self._abrir_actividad)
        v2.addWidget(self.lista_act)
        inferior.addWidget(gb_act, 1)
        layout.addLayout(inferior, 1)

    def recargar(self) -> None:
        total = self.db.contar_pacientes()
        consultas_hoy = self.db.consultas_de_hoy()
        recetas = self.db.recetas_del_mes()
        pct = self.db.pct_expedientes_completos()

        self.t_total.set_valor(total)
        self.t_hoy.set_valor(consultas_hoy)
        self.t_recetas.set_valor(recetas)
        self.t_completos.set_valor(f"{pct}%")

        # Pacientes recientes (con última consulta)
        recientes = self.db.pacientes_recientes(n=10)
        self.tabla_pac.setRowCount(len(recientes))
        for fila, p in enumerate(recientes):
            nombre_item = QTableWidgetItem(p.get("nombre_completo", ""))
            nombre_item.setData(Qt.ItemDataRole.UserRole, p["id"])
            self.tabla_pac.setItem(fila, 0, nombre_item)
            edad = calcular_edad(p.get("fecha_nacimiento"))
            self.tabla_pac.setItem(fila, 1, QTableWidgetItem("—" if edad is None else str(edad)))
            subs = self.db.subsecuencias_de_paciente(p["id"], orden="desc")
            ultima = formato_humano(subs[0]["fecha_consulta"]) if subs else "—"
            self.tabla_pac.setItem(fila, 2, QTableWidgetItem(ultima))
            ant = self.db.antecedentes_principal(p["id"])
            estado = "Completo" if (ant and subs) else ("Parcial" if (ant or subs) else "Pendiente")
            self.tabla_pac.setItem(fila, 3, QTableWidgetItem(estado))

        # Actividad reciente
        self.lista_act.clear()
        for ev in self.db.actividad_reciente(n=10):
            texto = f"{formato_humano(ev['fecha_consulta'])} — {ev['nombre_completo']}"
            if ev.get("motivo"):
                texto += f": {ev['motivo']}"
            item = QListWidgetItem(texto)
            item.setData(Qt.ItemDataRole.UserRole, ev["paciente_id"])
            self.lista_act.addItem(item)

        if not recientes:
            self._placeholder_si_vacio()

    def _placeholder_si_vacio(self) -> None:
        if self.tabla_pac.rowCount() == 0:
            self.tabla_pac.setRowCount(1)
            empty = QTableWidgetItem("Sin pacientes aún. Use Pacientes → Nuevo paciente.")
            empty.setFlags(Qt.ItemFlag.ItemIsEnabled)
            self.tabla_pac.setSpan(0, 0, 1, 4)
            self.tabla_pac.setItem(0, 0, empty)

    def _abrir_paciente(self, fila: int, _col: int) -> None:
        item = self.tabla_pac.item(fila, 0)
        if item is None:
            return
        pid = item.data(Qt.ItemDataRole.UserRole)
        if pid:
            self.paciente_solicitado.emit(int(pid))

    def _abrir_actividad(self, item: QListWidgetItem) -> None:
        pid = item.data(Qt.ItemDataRole.UserRole)
        if pid:
            self.paciente_solicitado.emit(int(pid))
