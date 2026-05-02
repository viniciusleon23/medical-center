"""Exportador de PDF de reportes (gráficas + tablas)."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from matplotlib.figure import Figure
from PyQt6.QtCore import QSettings
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.lib import colors

from utils.paths import get_data_dir


def _figura_a_png(fig: Figure, destino: Path) -> Path:
    fig.savefig(destino, dpi=120, bbox_inches="tight")
    return destino


def exportar_reportes(figuras: dict[str, Figure], tablas: dict[str, list[tuple]]) -> Path:
    """Genera un PDF con todas las gráficas y tablas pasadas.

    figuras: dict {titulo: Figure} — se incrustan en orden.
    tablas:  dict {titulo: list[tuple(filas)]} — primer tuple = encabezados.
    """
    medico_nombre = QSettings().value("medico/nombre", "", type=str) or "Consultorio"

    out_dir = get_data_dir() / "reportes"
    out_dir.mkdir(parents=True, exist_ok=True)
    fecha_str = date.today().strftime("%Y%m%d")
    destino = out_dir / f"reporte_{fecha_str}.pdf"

    doc = SimpleDocTemplate(
        str(destino),
        pagesize=letter,
        leftMargin=2 * cm, rightMargin=2 * cm,
        topMargin=2 * cm, bottomMargin=2 * cm,
        title="Reporte estadístico",
        author=medico_nombre,
    )
    styles = getSampleStyleSheet()
    story = []
    story.append(Paragraph("Reporte estadístico", styles["Heading1"]))
    story.append(Paragraph(f"Generado el {date.today().strftime('%d/%m/%Y')}", styles["Italic"]))
    story.append(Spacer(1, 0.4 * cm))

    tmp_files: list[Path] = []
    for titulo, fig in figuras.items():
        story.append(Paragraph(titulo, styles["Heading2"]))
        png = out_dir / f"_tmp_{abs(hash(titulo))}.png"
        _figura_a_png(fig, png)
        tmp_files.append(png)
        story.append(Image(str(png), width=15 * cm, height=8 * cm))
        story.append(Spacer(1, 0.3 * cm))

    for titulo, filas in tablas.items():
        if not filas:
            continue
        story.append(Paragraph(titulo, styles["Heading2"]))
        t = Table(filas, hAlign="LEFT")
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A5F")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#C8D1DC")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F5F7FA")]),
        ]))
        story.append(t)
        story.append(Spacer(1, 0.3 * cm))

    doc.build(story)
    for png in tmp_files:
        png.unlink(missing_ok=True)
    return destino
