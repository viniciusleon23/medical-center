"""Validaciones de formularios. Devuelven listas de errores en español."""

from __future__ import annotations

import re
from datetime import date
from typing import Iterable

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
SEXOS_VALIDOS = {"M", "F", "O"}


def validar_email(email: str | None) -> bool:
    if not email:
        return True  # email es opcional
    return bool(EMAIL_RE.match(email.strip()))


def validar_paciente(datos: dict) -> list[str]:
    """Devuelve lista de errores. Lista vacía = válido."""
    errores: list[str] = []

    nombre = (datos.get("nombre_completo") or "").strip()
    if not nombre:
        errores.append("El nombre completo es obligatorio.")
    elif len(nombre) < 3:
        errores.append("El nombre completo debe tener al menos 3 caracteres.")

    fnac = datos.get("fecha_nacimiento")
    if fnac is not None:
        if isinstance(fnac, str):
            from utils.fechas import parse_iso
            fnac = parse_iso(fnac)
        if isinstance(fnac, date) and fnac > date.today():
            errores.append("La fecha de nacimiento no puede ser futura.")

    sexo = datos.get("sexo")
    if sexo is not None and sexo not in SEXOS_VALIDOS:
        errores.append(f"Sexo inválido (debe ser uno de: {', '.join(sorted(SEXOS_VALIDOS))}).")

    email = datos.get("email")
    if email and not validar_email(email):
        errores.append("El email no tiene un formato válido.")

    return errores


def validar_receta(datos: dict) -> list[str]:
    errores: list[str] = []
    if not datos.get("paciente_id"):
        errores.append("La receta debe estar asociada a un paciente.")
    if not (datos.get("prescripcion") or "").strip():
        errores.append("La prescripción no puede estar vacía.")
    return errores


def validar_subsecuencia(datos: dict) -> list[str]:
    errores: list[str] = []
    if not datos.get("paciente_id"):
        errores.append("La subsecuencia debe estar asociada a un paciente.")
    if not datos.get("fecha_consulta"):
        errores.append("La fecha de consulta es obligatoria.")
    return errores


def join_errores(errores: Iterable[str]) -> str:
    return "\n".join(f"• {e}" for e in errores)
