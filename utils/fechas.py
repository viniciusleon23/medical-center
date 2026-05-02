"""Helpers de fechas: edad, conversión QDate↔date, formato humano."""

from __future__ import annotations

from datetime import date, datetime
from typing import Optional


def calcular_edad(fecha_nacimiento: Optional[date | str]) -> Optional[int]:
    """Edad en años cumplidos. Acepta date o string ISO YYYY-MM-DD."""
    if fecha_nacimiento is None:
        return None
    if isinstance(fecha_nacimiento, str):
        try:
            fecha_nacimiento = datetime.strptime(fecha_nacimiento, "%Y-%m-%d").date()
        except ValueError:
            return None
    hoy = date.today()
    años = hoy.year - fecha_nacimiento.year
    if (hoy.month, hoy.day) < (fecha_nacimiento.month, fecha_nacimiento.day):
        años -= 1
    return max(0, años)


def parse_iso(s: Optional[str]) -> Optional[date]:
    if not s:
        return None
    try:
        return datetime.strptime(s, "%Y-%m-%d").date()
    except ValueError:
        return None


def formato_humano(d: Optional[date | str]) -> str:
    """Devuelve 'DD/MM/YYYY' o cadena vacía."""
    if d is None:
        return ""
    if isinstance(d, str):
        d = parse_iso(d)
        if d is None:
            return ""
    return d.strftime("%d/%m/%Y")


def qdate_to_date(qdate) -> Optional[date]:
    """Convierte QDate a datetime.date sin importar PyQt6 hasta tiempo de uso."""
    if qdate is None or not qdate.isValid():
        return None
    return date(qdate.year(), qdate.month(), qdate.day())


def date_to_qdate(d: Optional[date | str]):
    """Convierte date/string a QDate. Importa PyQt6 lazy."""
    from PyQt6.QtCore import QDate

    if d is None:
        return QDate.currentDate()
    if isinstance(d, str):
        d = parse_iso(d) or date.today()
    return QDate(d.year, d.month, d.day)
