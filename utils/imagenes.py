"""Manejo de imágenes adjuntas a estudios de laboratorio."""

from __future__ import annotations

import json
import shutil
import uuid
from pathlib import Path

from utils.paths import get_estudios_dir

EXTENSIONES_VALIDAS = {".jpg", ".jpeg", ".png"}


def copiar_imagen_estudio(origen: str | Path, paciente_id: int) -> str:
    """Copia la imagen al directorio del paciente con nombre uuid.

    Devuelve la ruta absoluta como string (almacenable en SQLite).
    Lanza ValueError si la extensión no es válida.
    """
    src = Path(origen)
    if not src.exists() or not src.is_file():
        raise FileNotFoundError(f"No existe el archivo: {src}")
    ext = src.suffix.lower()
    if ext not in EXTENSIONES_VALIDAS:
        raise ValueError(
            f"Extensión no soportada: {ext}. Usa: {', '.join(sorted(EXTENSIONES_VALIDAS))}"
        )

    destino_dir = get_estudios_dir(paciente_id)
    nombre = f"{uuid.uuid4().hex}{ext}"
    destino = destino_dir / nombre
    shutil.copy2(src, destino)
    return str(destino)


def serializar_rutas(rutas: list[str]) -> str:
    """Convierte lista de rutas a JSON para almacenar en TEXT."""
    return json.dumps(rutas, ensure_ascii=False)


def deserializar_rutas(valor: str | None) -> list[str]:
    """Parsea JSON o string suelto. Tolera valores antiguos no-JSON."""
    if not valor:
        return []
    valor = valor.strip()
    if not valor:
        return []
    try:
        data = json.loads(valor)
        if isinstance(data, list):
            return [str(x) for x in data]
        if isinstance(data, str):
            return [data]
    except (json.JSONDecodeError, TypeError):
        pass
    # Fallback: ruta única en texto plano
    return [valor]


def eliminar_imagen(ruta: str | Path) -> bool:
    """Elimina archivo si existe. Devuelve True si lo borró."""
    p = Path(ruta)
    if p.exists() and p.is_file():
        p.unlink()
        return True
    return False
