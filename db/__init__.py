"""Capa de datos: esquema SQLite y gestor CRUD."""

from db.database import (
    DB_PATH,
    conexion,
    crear_tablas,
    get_connection,
    inicializar_bd,
)
from db.manager import DatabaseManager

__all__ = [
    "DB_PATH",
    "DatabaseManager",
    "conexion",
    "crear_tablas",
    "get_connection",
    "inicializar_bd",
]
