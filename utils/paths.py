"""Resolución de rutas: dev (raíz del repo) vs producción (AppData)."""

from __future__ import annotations

import os
import sys
from pathlib import Path

APP_FOLDER = "ConsultorioGeriatrico"


def _is_frozen() -> bool:
    return getattr(sys, "frozen", False)


def get_data_dir() -> Path:
    """Carpeta raíz de datos (BD, estudios, recetas).

    Dev: <repo>/datos/
    Prod (PyInstaller en Windows): %APPDATA%/ConsultorioGeriatrico/datos/
    """
    if _is_frozen() and sys.platform.startswith("win"):
        base = Path(os.environ.get("APPDATA", Path.home())) / APP_FOLDER
    else:
        base = Path(__file__).resolve().parent.parent
    data = base / "datos"
    data.mkdir(parents=True, exist_ok=True)
    return data


def get_db_path() -> Path:
    return get_data_dir() / "consultorio.db"


def get_estudios_dir(paciente_id: int) -> Path:
    d = get_data_dir() / "estudios" / str(paciente_id)
    d.mkdir(parents=True, exist_ok=True)
    return d


def get_recetas_dir(paciente_id: int) -> Path:
    d = get_data_dir() / "recetas" / str(paciente_id)
    d.mkdir(parents=True, exist_ok=True)
    return d


def get_backups_dir() -> Path:
    if _is_frozen() and sys.platform.startswith("win"):
        base = Path(os.environ.get("APPDATA", Path.home())) / APP_FOLDER
    else:
        base = Path(__file__).resolve().parent.parent
    d = base / "backups"
    d.mkdir(parents=True, exist_ok=True)
    return d


def get_assets_dir() -> Path:
    if _is_frozen():
        base = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    else:
        base = Path(__file__).resolve().parent.parent
    return base / "assets"
