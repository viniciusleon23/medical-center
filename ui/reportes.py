"""Pantalla de reportes con filtros y 4 gráficas matplotlib embebidas."""

from __future__ import annotations

from datetime import date

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PyQt6.QtWidgets import (
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from db.manager import DatabaseManager


class _Grafica(QWidget):
    """Wrapper widget = título + FigureCanvas matplotlib."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.fig = Figure(figsize=(5, 3.2), tight_layout=True)
        self.canvas = FigureCanvasQTAgg(self.fig)
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.addWidget(self.canvas)

    def limpiar(self) -> None:
        self.fig.clear()
        self.ax = self.fig.add_subplot(111)


class Reportes(QWidget):
    def __init__(self, db: DatabaseManager, parent=None):
        super().__init__(parent)
        self.db = db
        self._build()
        self.recargar()

    def _build(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(12)

        encabezado = QHBoxLayout()
        titulo = QLabel("Reportes y estadísticas")
        titulo.setProperty("heading", True)
        encabezado.addWidget(titulo, 1)
        self.btn_refrescar = QPushButton("Actualizar")
        self.btn_refrescar.setProperty("secondary", True)
        self.btn_refrescar.clicked.connect(self.recargar)
        self.btn_pdf = QPushButton("Exportar PDF")
        self.btn_pdf.clicked.connect(self.exportar_pdf)
        encabezado.addWidget(self.btn_refrescar)
        encabezado.addWidget(self.btn_pdf)
        layout.addLayout(encabezado)

        # Grid 2x2 con 4 gráficas
        grid = QGridLayout()
        self.g_pacientes_mes = self._gb("Pacientes por mes")
        self.g_sexo = self._gb("Distribución por sexo")
        self.g_dx = self._gb("Diagnósticos frecuentes")
        self.g_top_subs = self._gb("Pacientes con más consultas")
        grid.addWidget(self.g_pacientes_mes["box"], 0, 0)
        grid.addWidget(self.g_sexo["box"], 0, 1)
        grid.addWidget(self.g_dx["box"], 1, 0)
        grid.addWidget(self.g_top_subs["box"], 1, 1)
        layout.addLayout(grid, 1)

        # Tabla resumen
        gb = QGroupBox("Resumen numérico")
        v = QVBoxLayout(gb)
        self.tabla_resumen = QTableWidget(0, 2)
        self.tabla_resumen.setHorizontalHeaderLabels(["Métrica", "Valor"])
        self.tabla_resumen.verticalHeader().setVisible(False)
        self.tabla_resumen.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tabla_resumen.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.Stretch
        )
        v.addWidget(self.tabla_resumen)
        layout.addWidget(gb)

    def _gb(self, titulo: str) -> dict:
        box = QGroupBox(titulo)
        gv = QVBoxLayout(box)
        gv.setContentsMargins(8, 12, 8, 8)
        graf = _Grafica()
        gv.addWidget(graf)
        return {"box": box, "graf": graf}

    # ------------------------------------------------------------------
    def recargar(self) -> None:
        self._dibujar_pacientes_mes()
        self._dibujar_sexo()
        self._dibujar_dx()
        self._dibujar_top_subs()
        self._cargar_resumen()

    def _dibujar_pacientes_mes(self) -> None:
        graf = self.g_pacientes_mes["graf"]
        graf.limpiar()
        datos = self.db.pacientes_por_mes(meses=12)
        if datos:
            etiquetas = [m for m, _ in datos]
            valores = [n for _, n in datos]
            graf.ax.bar(etiquetas, valores, color="#2E7BB8")
            graf.ax.set_ylabel("Nuevos pacientes")
            graf.ax.tick_params(axis="x", rotation=45, labelsize=8)
        else:
            graf.ax.text(0.5, 0.5, "Sin datos", ha="center", va="center")
            graf.ax.set_axis_off()
        graf.canvas.draw_idle()

    def _dibujar_sexo(self) -> None:
        graf = self.g_sexo["graf"]
        graf.limpiar()
        d = self.db.distribucion_sexo()
        labels, values = [], []
        for k, lbl in (("M", "Masculino"), ("F", "Femenino"), ("O", "Otro")):
            v = d.get(k, 0)
            if v:
                labels.append(f"{lbl} ({v})")
                values.append(v)
        if values:
            graf.ax.pie(values, labels=labels, autopct="%1.0f%%",
                        colors=["#2E7BB8", "#C0392B", "#27AE60"])
        else:
            graf.ax.text(0.5, 0.5, "Sin datos", ha="center", va="center")
            graf.ax.set_axis_off()
        graf.canvas.draw_idle()

    def _dibujar_dx(self) -> None:
        graf = self.g_dx["graf"]
        graf.limpiar()
        datos = self.db.diagnosticos_frecuentes(top=8)
        if datos:
            etiquetas = [d[:25] for d, _ in datos][::-1]
            valores = [n for _, n in datos][::-1]
            graf.ax.barh(etiquetas, valores, color="#1E3A5F")
            graf.ax.set_xlabel("Pacientes")
        else:
            graf.ax.text(0.5, 0.5, "Sin diagnósticos", ha="center", va="center")
            graf.ax.set_axis_off()
        graf.canvas.draw_idle()

    def _dibujar_top_subs(self) -> None:
        graf = self.g_top_subs["graf"]
        graf.limpiar()
        datos = self.db.pacientes_top_subsecuencias(top=8)
        datos = [d for d in datos if d.get("total", 0) > 0]
        if datos:
            etiquetas = [d["nombre_completo"][:25] for d in datos][::-1]
            valores = [d["total"] for d in datos][::-1]
            graf.ax.barh(etiquetas, valores, color="#27AE60")
            graf.ax.set_xlabel("Subsecuencias")
        else:
            graf.ax.text(0.5, 0.5, "Sin subsecuencias", ha="center", va="center")
            graf.ax.set_axis_off()
        graf.canvas.draw_idle()

    def _cargar_resumen(self) -> None:
        filas = [
            ("Total pacientes", self.db.contar_pacientes()),
            ("Consultas hoy", self.db.consultas_de_hoy()),
            ("Recetas del mes", self.db.recetas_del_mes()),
            ("Expedientes completos %", f"{self.db.pct_expedientes_completos()}%"),
        ]
        self.tabla_resumen.setRowCount(len(filas))
        for i, (k, v) in enumerate(filas):
            self.tabla_resumen.setItem(i, 0, QTableWidgetItem(str(k)))
            self.tabla_resumen.setItem(i, 1, QTableWidgetItem(str(v)))

    # ------------------------------------------------------------------
    def exportar_pdf(self) -> None:
        try:
            from utils.pdf_reportes import exportar_reportes
            figuras = {
                "Pacientes por mes (últimos 12)": self.g_pacientes_mes["graf"].fig,
                "Distribución por sexo": self.g_sexo["graf"].fig,
                "Diagnósticos frecuentes": self.g_dx["graf"].fig,
                "Pacientes con más subsecuencias": self.g_top_subs["graf"].fig,
            }
            resumen_filas: list[tuple] = [("Métrica", "Valor")]
            for i in range(self.tabla_resumen.rowCount()):
                resumen_filas.append((
                    self.tabla_resumen.item(i, 0).text(),
                    self.tabla_resumen.item(i, 1).text(),
                ))
            ruta = exportar_reportes(figuras, {"Resumen": resumen_filas})
            QMessageBox.information(self, "Reporte generado", f"Guardado en:\n{ruta}")
        except Exception as exc:
            QMessageBox.critical(self, "Error al exportar", str(exc))
