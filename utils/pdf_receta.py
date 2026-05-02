"""Generador de PDF de receta médica (v1, sin estilo gráfico).

El diseño se refinará cuando se reciba el ejemplo del membrete.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

from PyQt6.QtCore import QSettings
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    HRFlowable,
)

from db.manager import DatabaseManager
from utils.fechas import calcular_edad, formato_humano
from utils.paths import get_recetas_dir


SEXO_LABEL = {"M": "Masculino", "F": "Femenino", "O": "Otro"}


def _datos_medico() -> dict:
    s = QSettings()
    return {
        "nombre": s.value("medico/nombre", "", type=str),
        "especialidad": s.value("medico/especialidad", "", type=str),
        "cedula": s.value("medico/cedula", "", type=str),
        "direccion": s.value("medico/direccion", "", type=str),
        "telefono": s.value("medico/telefono", "", type=str),
    }


def generar_receta(receta_id: int, db: DatabaseManager) -> Path:
    """Genera el PDF de una receta. Devuelve la ruta del archivo."""
    receta = db.obtener_receta(receta_id)
    if not receta:
        raise ValueError(f"No existe la receta #{receta_id}")
    paciente = db.obtener_paciente(receta["paciente_id"])
    if not paciente:
        raise ValueError(f"No existe el paciente de la receta #{receta_id}")

    medico = _datos_medico()
    fecha_str = date.today().strftime("%Y%m%d")
    destino_dir = get_recetas_dir(paciente["id"])
    destino = destino_dir / f"receta_{receta_id}_{fecha_str}.pdf"

    doc = SimpleDocTemplate(
        str(destino),
        pagesize=letter,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        title=f"Receta {receta_id}",
        author=medico["nombre"] or "Médico",
    )
    styles = getSampleStyleSheet()
    h_style = styles["Heading2"]
    n_style = styles["BodyText"]
    s_style = styles["Italic"]

    story = []

    # Encabezado del médico (placeholder de membrete)
    if medico["nombre"]:
        story.append(Paragraph(f"<b>Dr(a). {medico['nombre']}</b>", h_style))
        sub = []
        if medico["especialidad"]:
            sub.append(medico["especialidad"])
        if medico["cedula"]:
            sub.append(f"Céd. Prof. {medico['cedula']}")
        if sub:
            story.append(Paragraph(" — ".join(sub), s_style))
        contacto = []
        if medico["telefono"]:
            contacto.append(f"Tel: {medico['telefono']}")
        if medico["direccion"]:
            contacto.append(medico["direccion"])
        if contacto:
            story.append(Paragraph(" · ".join(contacto), s_style))
        story.append(Spacer(1, 0.3 * cm))
    story.append(HRFlowable(width="100%", thickness=0.6, color="#1E3A5F"))
    story.append(Spacer(1, 0.3 * cm))

    # Datos del paciente
    edad = calcular_edad(paciente.get("fecha_nacimiento"))
    sexo = SEXO_LABEL.get(paciente.get("sexo"), "—")
    story.append(Paragraph("<b>Paciente</b>", h_style))
    story.append(Paragraph(paciente.get("nombre_completo", ""), n_style))
    story.append(
        Paragraph(
            f"Edad: {edad if edad is not None else '—'} años · Sexo: {sexo}",
            n_style,
        )
    )
    story.append(Paragraph(f"Fecha: {formato_humano(date.today())}", n_style))
    story.append(Spacer(1, 0.4 * cm))
    story.append(HRFlowable(width="100%", thickness=0.4, color="#C8D1DC"))
    story.append(Spacer(1, 0.4 * cm))

    # Receta
    story.append(Paragraph("<b>Receta</b>", h_style))
    if receta.get("gramaje"):
        story.append(Paragraph(f"<b>Gramaje:</b> {receta['gramaje']}", n_style))
    if receta.get("presentacion"):
        story.append(Paragraph(f"<b>Presentación:</b> {receta['presentacion']}", n_style))
    if receta.get("prescripcion"):
        story.append(Spacer(1, 0.2 * cm))
        story.append(Paragraph("<b>Prescripción:</b>", n_style))
        prescripcion = receta["prescripcion"].replace("\n", "<br/>")
        story.append(Paragraph(prescripcion, n_style))

    story.append(Spacer(1, 1.5 * cm))
    story.append(HRFlowable(width="60%", thickness=0.4, color="#1A1A1A", hAlign="CENTER"))
    firma = "Firma del médico"
    if medico["nombre"]:
        firma = f"Dr(a). {medico['nombre']}"
    story.append(Paragraph(firma, s_style))

    doc.build(story)
    return destino
