"""Fixtures compartidas para la suite pytest."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from db.manager import DatabaseManager  # noqa: E402


@pytest.fixture
def bd_temporal(tmp_path: Path) -> Path:
    return tmp_path / "test.db"


@pytest.fixture
def db(bd_temporal: Path) -> DatabaseManager:
    return DatabaseManager(bd_temporal)


@pytest.fixture
def paciente_demo(db: DatabaseManager) -> int:
    return db.crear_paciente({
        "nombre_completo": "Ana Pérez Soler",
        "direccion": "Calle 1 #2",
        "telefono": "5551234567",
        "email": "ana@example.com",
        "fecha_nacimiento": "1945-03-15",
        "sexo": "F",
    })
