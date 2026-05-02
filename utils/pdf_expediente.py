"""Generador del expediente completo en PDF (v1, sin diseño gráfico)."""

from __future__ import annotations

from datetime import date, datetime
from pathlib import Path

from PIL import Image as PILImage
from PyQt6.QtCore import QSettings
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    HRFlowable,
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.lib import colors

from db.manager import DatabaseManager
from utils.fechas import calcular_edad, formato_humano
from utils.imagenes import deserializar_rutas
from utils.paths import get_recetas_dir

SEXO_LABEL = {"M": "Masculino", "F": "Femenino", "O": "Otro"}


def _datos_medico() -> dict:
    s = QSettings()
    return {
        "nombre": s.value("medico/nombre", "", type=str),
        "especialidad": s.value("medico/especialidad", "", type=str),
        "cedula": s.value("medico/cedula", "", type=str),
    }


def _header_footer(canvas, doc, *, medico: dict, paciente_nombre: str) -> None:
    canvas.saveState()
    canvas.setFont("Helvetica", 9)
    canvas.setFillColor(colors.HexColor("#6F7B89"))
    encabezado = f"Expediente: {paciente_nombre}"
    canvas.drawString(2 * cm, letter[1] - 1.2 * cm, encabezado)
    pie_izq = f"Dr(a). {medico['nombre']}" if medico.get("nombre") else "Consultorio"
    canvas.drawString(2 * cm, 1 * cm, pie_izq)
    canvas.drawRightString(
        letter[0] - 2 * cm, 1 * cm,
        f"Página {canvas.getPageNumber()} · {datetime.now().strftime('%d/%m/%Y %H:%M')}",
    )
    canvas.restoreState()


def _imagen_ajustada(ruta: str, max_w_cm: float = 16, max_h_cm: float = 18) -> Image | None:
    """Devuelve un Image de ReportLab ajustado a max_w/h preservando aspecto."""
    try:
        with PILImage.open(ruta) as im:
            w, h = im.size
    except Exception:
        return None
    if w == 0 or h == 0:
        return None
    max_w = max_w_cm * cm
    max_h = max_h_cm * cm
    ratio = min(max_w / w, max_h / h, 1.0)
    return Image(ruta, width=w * ratio, height=h * ratio)


def exportar_expediente(paciente_id: int, db: DatabaseManager) -> Path:
    paciente = db.obtener_paciente(paciente_id)
    if not paciente:
        raise ValueError(f"No existe el paciente #{paciente_id}")

    medico = _datos_medico()
    fecha_str = date.today().strftime("%Y%m%d")
    destino_dir = get_recetas_dir(paciente_id).parent.parent / "expedientes" / str(paciente_id)
    destino_dir.mkdir(parents=True, exist_ok=True)
    destino = destino_dir / f"expediente_{paciente_id}_{fecha_str}.pdf"

    nombre = paciente.get("nombre_completo", "")
    doc = SimpleDocTemplate(
        str(destino),
        pagesize=letter,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=2.5 * cm,
        bottomMargin=2 * cm,
        title=f"Expediente {nombre}",
        author=medico.get("nombre") or "Médico",
    )

    styles = getSampleStyleSheet()
    h1 = styles["Heading1"]
    h2 = styles["Heading2"]
    h3 = styles["Heading3"]
    n = styles["BodyText"]
    label = ParagraphStyle("label", parent=n, textColor=colors.HexColor("#6F7B89"))

    story = []

    # 1. Datos del paciente
    story.append(Paragraph(f"Expediente clínico — {nombre}", h1))
    story.append(Spacer(1, 0.3 * cm))
    edad = calcular_edad(paciente.get("fecha_nacimiento"))
    filas = [
        ("Nombre", paciente.get("nombre_completo", "")),
        ("Edad", f"{edad} años" if edad is not None else "—"),
        ("Sexo", SEXO_LABEL.get(paciente.get("sexo"), "—")),
        ("Fecha de nacimiento", formato_humano(paciente.get("fecha_nacimiento"))),
        ("Teléfono", paciente.get("telefono") or "—"),
        ("Email", paciente.get("email") or "—"),
        ("Dirección", paciente.get("direccion") or "—"),
        ("Fecha de registro", formato_humano(paciente.get("fecha_registro"))),
    ]
    tabla = Table(filas, colWidths=[5 * cm, 11 * cm])
    tabla.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#F0F3F7")),
        ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#1E3A5F")),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#E1E7EE")),
    ]))
    story.append(tabla)
    story.append(Spacer(1, 0.6 * cm))

    # 2. Antecedentes
    story.append(Paragraph("Antecedentes clínicos", h2))
    a = db.antecedentes_principal(paciente_id)
    if a:
        for label_txt, valor in [
            ("Padecimiento actual", a.get("padecimiento")),
            ("Enfermedad presente", a.get("enfermedad_presente")),
            ("Inicio de la enfermedad", formato_humano(a.get("fecha_inicio_enfermedad"))),
            ("Tratamiento", a.get("tratamiento")),
            ("Cirugías previas", a.get("cirugias_previas")),
            ("Motivo de consulta", a.get("motivo_consulta")),
            ("Exploración física", a.get("exploracion")),
        ]:
            if valor:
                story.append(Paragraph(f"<b>{label_txt}:</b>", label))
                story.append(Paragraph(str(valor).replace("\n", "<br/>"), n))
                story.append(Spacer(1, 0.15 * cm))

        # 3. Imágenes de estudios
        rutas = [r for r in deserializar_rutas(a.get("estudios_laboratorio")) if Path(r).exists()]
        if rutas:
            story.append(Spacer(1, 0.3 * cm))
            story.append(Paragraph("Estudios de laboratorio", h3))
            for r in rutas:
                im = _imagen_ajustada(r)
                if im is not None:
                    story.append(Spacer(1, 0.2 * cm))
                    story.append(im)
                    story.append(Paragraph(Path(r).name, label))
    else:
        story.append(Paragraph("Sin antecedentes registrados.", label))

    story.append(PageBreak())

    # 4. Subsecuencias
    story.append(Paragraph("Subsecuencias", h2))
    subs = db.subsecuencias_de_paciente(paciente_id, orden="desc")
    if not subs:
        story.append(Paragraph("Sin subsecuencias registradas.", label))
    for s in subs:
        story.append(Paragraph(f"<b>Consulta — {formato_humano(s.get('fecha_consulta'))}</b>", h3))
        for k_label, k in [
            ("Motivo", "motivo"),
            ("Polifarmacia", "polifarmacia"),
            ("Valoración geriátrica", "valoracion_geriatrica"),
            ("Exploración", "exploracion"),
        ]:
            v = s.get(k)
            if v:
                story.append(Paragraph(f"<b>{k_label}:</b>", label))
                story.append(Paragraph(str(v).replace("\n", "<br/>"), n))
                story.append(Spacer(1, 0.1 * cm))
        if s.get("receta_id"):
            story.append(Paragraph(f"Receta vinculada: #{s['receta_id']}", label))
        story.append(HRFlowable(width="100%", thickness=0.3, color="#E1E7EE"))
        story.append(Spacer(1, 0.3 * cm))

    # 5. Recetas
    story.append(Spacer(1, 0.4 * cm))
    story.append(Paragraph("Recetas", h2))
    recetas = db.recetas_de_paciente(paciente_id)
    if not recetas:
        story.append(Paragraph("Sin recetas registradas.", label))
    for r in recetas:
        encabezado = f"#{r['id']} — {formato_humano(r.get('fecha_creacion'))}"
        story.append(Paragraph(f"<b>{encabezado}</b>", h3))
        if r.get("gramaje"):
            story.append(Paragraph(f"<b>Gramaje:</b> {r['gramaje']}", n))
        if r.get("presentacion"):
            story.append(Paragraph(f"<b>Presentación:</b> {r['presentacion']}", n))
        if r.get("prescripcion"):
            story.append(Paragraph("<b>Prescripción:</b>", label))
            story.append(Paragraph(str(r["prescripcion"]).replace("\n", "<br/>"), n))
        story.append(Spacer(1, 0.3 * cm))

    on_page = lambda c, d: _header_footer(c, d, medico=medico, paciente_nombre=nombre)
    doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
    return destino
