"""Esquema y conexión SQLite para el consultorio geriátrico.

Define las 4 tablas (paciente, antecedentes, receta, subsecuencia) y expone
utilidades para abrir conexiones con foreign keys activas e inicializar la
base. Pensado para uso local en una sola PC con Windows.
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

DB_PATH = Path(__file__).resolve().parent.parent / "datos" / "consultorio.db"


SCHEMA_PACIENTE = """
CREATE TABLE IF NOT EXISTS paciente (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre_completo  TEXT    NOT NULL,
    direccion        TEXT,
    telefono         TEXT,
    email            TEXT,
    fecha_nacimiento DATE,
    fecha_registro   DATE    NOT NULL DEFAULT (DATE('now','localtime')),
    sexo             TEXT    CHECK (sexo IN ('M', 'F', 'O'))
);
"""

SCHEMA_ANTECEDENTES = """
CREATE TABLE IF NOT EXISTS antecedentes (
    id                       INTEGER PRIMARY KEY AUTOINCREMENT,
    paciente_id              INTEGER NOT NULL,
    enfermedad_presente      TEXT,
    fecha_inicio_enfermedad  DATE,
    tratamiento              TEXT,
    cirugias_previas         TEXT,
    motivo_consulta          TEXT,
    exploracion              TEXT,
    estudios_laboratorio     TEXT,
    padecimiento             TEXT,
    FOREIGN KEY (paciente_id) REFERENCES paciente (id) ON DELETE CASCADE
);
"""

SCHEMA_RECETA = """
CREATE TABLE IF NOT EXISTS receta (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    paciente_id     INTEGER NOT NULL,
    gramaje         TEXT,
    presentacion    TEXT,
    prescripcion    TEXT,
    fecha_creacion  DATE    NOT NULL DEFAULT (DATE('now','localtime')),
    FOREIGN KEY (paciente_id) REFERENCES paciente (id) ON DELETE CASCADE
);
"""

SCHEMA_SUBSECUENCIA = """
CREATE TABLE IF NOT EXISTS subsecuencia (
    id                     INTEGER PRIMARY KEY AUTOINCREMENT,
    paciente_id            INTEGER NOT NULL,
    receta_id              INTEGER,
    fecha_consulta         DATE    NOT NULL DEFAULT (DATE('now','localtime')),
    motivo                 TEXT,
    polifarmacia           TEXT,
    valoracion_geriatrica  TEXT,
    exploracion            TEXT,
    FOREIGN KEY (paciente_id) REFERENCES paciente (id) ON DELETE CASCADE,
    FOREIGN KEY (receta_id)   REFERENCES receta   (id) ON DELETE SET NULL
);
"""

INDICES = [
    "CREATE INDEX IF NOT EXISTS idx_antecedentes_paciente   ON antecedentes  (paciente_id);",
    "CREATE INDEX IF NOT EXISTS idx_receta_paciente         ON receta        (paciente_id);",
    "CREATE INDEX IF NOT EXISTS idx_subsecuencia_paciente   ON subsecuencia  (paciente_id);",
    "CREATE INDEX IF NOT EXISTS idx_subsecuencia_receta     ON subsecuencia  (receta_id);",
    "CREATE INDEX IF NOT EXISTS idx_subsecuencia_fecha      ON subsecuencia  (fecha_consulta);",
    "CREATE INDEX IF NOT EXISTS idx_paciente_nombre         ON paciente      (nombre_completo);",
]

ALL_SCHEMAS = (
    SCHEMA_PACIENTE,
    SCHEMA_ANTECEDENTES,
    SCHEMA_RECETA,
    SCHEMA_SUBSECUENCIA,
)


def get_connection(db_path: Path | str = DB_PATH) -> sqlite3.Connection:
    """Abre una conexión SQLite con foreign keys activas y filas tipo dict."""
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(
        path,
        detect_types=sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES,
    )
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    return conn


@contextmanager
def conexion(db_path: Path | str = DB_PATH) -> Iterator[sqlite3.Connection]:
    """Context manager: commit al salir sin error, rollback si excepción."""
    conn = get_connection(db_path)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def crear_tablas(conn: sqlite3.Connection) -> None:
    """Crea las 4 tablas e índices si no existen."""
    cur = conn.cursor()
    for ddl in ALL_SCHEMAS:
        cur.execute(ddl)
    for ddl in INDICES:
        cur.execute(ddl)
    conn.commit()


def inicializar_bd(db_path: Path | str = DB_PATH) -> Path:
    """Crea el archivo de BD y todas las tablas si aún no existen."""
    path = Path(db_path)
    with conexion(path) as conn:
        crear_tablas(conn)
    return path


if __name__ == "__main__":
    ruta = inicializar_bd()
    print(f"Base de datos lista en: {ruta}")
