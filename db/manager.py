"""DatabaseManager: CRUD y consultas agregadas para las 4 entidades."""

from __future__ import annotations

import sqlite3
from datetime import date, datetime
from pathlib import Path
from typing import Any, Optional

from db.database import conexion, inicializar_bd
from utils.paths import get_db_path


def _to_iso(valor: Any) -> Any:
    """Convierte date/datetime a string ISO; deja el resto intacto."""
    if isinstance(valor, datetime):
        return valor.date().isoformat()
    if isinstance(valor, date):
        return valor.isoformat()
    return valor


def _row_to_dict(row: sqlite3.Row | None) -> Optional[dict]:
    return dict(row) if row is not None else None


def _rows_to_list(rows) -> list[dict]:
    return [dict(r) for r in rows]


class DatabaseManager:
    """Gestor único para todas las operaciones SQLite del consultorio.

    Usa context managers (`conexion()` de db.database) para abrir/cerrar la BD
    en cada operación, garantizando commit/rollback automático.
    """

    def __init__(self, db_path: Path | str | None = None):
        self.db_path = Path(db_path) if db_path else get_db_path()
        inicializar_bd(self.db_path)

    # ------------------------------------------------------------------
    # PACIENTE
    # ------------------------------------------------------------------
    def crear_paciente(self, datos: dict) -> int:
        campos = (
            "nombre_completo", "direccion", "telefono", "email",
            "fecha_nacimiento", "sexo",
        )
        valores = tuple(_to_iso(datos.get(c)) for c in campos)
        with conexion(self.db_path) as conn:
            cur = conn.execute(
                f"INSERT INTO paciente ({', '.join(campos)}) VALUES (?,?,?,?,?,?)",
                valores,
            )
            return int(cur.lastrowid)

    def obtener_paciente(self, paciente_id: int) -> Optional[dict]:
        with conexion(self.db_path) as conn:
            row = conn.execute(
                "SELECT * FROM paciente WHERE id = ?", (paciente_id,)
            ).fetchone()
        return _row_to_dict(row)

    def listar_pacientes(
        self,
        filtro: str | None = None,
        limit: int | None = None,
        offset: int = 0,
    ) -> list[dict]:
        sql = "SELECT * FROM paciente"
        params: list[Any] = []
        if filtro:
            sql += " WHERE nombre_completo LIKE ? OR telefono LIKE ? OR email LIKE ?"
            patron = f"%{filtro.strip()}%"
            params.extend([patron, patron, patron])
        sql += " ORDER BY nombre_completo COLLATE NOCASE"
        if limit is not None:
            sql += " LIMIT ? OFFSET ?"
            params.extend([limit, offset])
        with conexion(self.db_path) as conn:
            rows = conn.execute(sql, params).fetchall()
        return _rows_to_list(rows)

    def contar_pacientes(self, filtro: str | None = None) -> int:
        sql = "SELECT COUNT(*) FROM paciente"
        params: list[Any] = []
        if filtro:
            sql += " WHERE nombre_completo LIKE ? OR telefono LIKE ? OR email LIKE ?"
            patron = f"%{filtro.strip()}%"
            params.extend([patron, patron, patron])
        with conexion(self.db_path) as conn:
            return int(conn.execute(sql, params).fetchone()[0])

    def actualizar_paciente(self, paciente_id: int, datos: dict) -> bool:
        permitidos = (
            "nombre_completo", "direccion", "telefono", "email",
            "fecha_nacimiento", "sexo",
        )
        cambios = {k: _to_iso(v) for k, v in datos.items() if k in permitidos}
        if not cambios:
            return False
        sets = ", ".join(f"{k} = ?" for k in cambios)
        with conexion(self.db_path) as conn:
            cur = conn.execute(
                f"UPDATE paciente SET {sets} WHERE id = ?",
                (*cambios.values(), paciente_id),
            )
            return cur.rowcount > 0

    def eliminar_paciente(self, paciente_id: int) -> bool:
        with conexion(self.db_path) as conn:
            cur = conn.execute("DELETE FROM paciente WHERE id = ?", (paciente_id,))
            return cur.rowcount > 0

    def pacientes_recientes(self, n: int = 10) -> list[dict]:
        with conexion(self.db_path) as conn:
            rows = conn.execute(
                "SELECT * FROM paciente ORDER BY fecha_registro DESC, id DESC LIMIT ?",
                (n,),
            ).fetchall()
        return _rows_to_list(rows)

    # ------------------------------------------------------------------
    # ANTECEDENTES
    # ------------------------------------------------------------------
    def crear_antecedentes(self, datos: dict) -> int:
        campos = (
            "paciente_id", "enfermedad_presente", "fecha_inicio_enfermedad",
            "tratamiento", "cirugias_previas", "motivo_consulta",
            "exploracion", "estudios_laboratorio", "padecimiento",
        )
        valores = tuple(_to_iso(datos.get(c)) for c in campos)
        with conexion(self.db_path) as conn:
            cur = conn.execute(
                f"INSERT INTO antecedentes ({', '.join(campos)}) VALUES ({','.join('?' * len(campos))})",
                valores,
            )
            return int(cur.lastrowid)

    def obtener_antecedentes(self, antecedentes_id: int) -> Optional[dict]:
        with conexion(self.db_path) as conn:
            row = conn.execute(
                "SELECT * FROM antecedentes WHERE id = ?", (antecedentes_id,)
            ).fetchone()
        return _row_to_dict(row)

    def antecedentes_de_paciente(self, paciente_id: int) -> list[dict]:
        with conexion(self.db_path) as conn:
            rows = conn.execute(
                "SELECT * FROM antecedentes WHERE paciente_id = ? ORDER BY id DESC",
                (paciente_id,),
            ).fetchall()
        return _rows_to_list(rows)

    def antecedentes_principal(self, paciente_id: int) -> Optional[dict]:
        """El registro principal (más reciente) de antecedentes del paciente."""
        with conexion(self.db_path) as conn:
            row = conn.execute(
                "SELECT * FROM antecedentes WHERE paciente_id = ? ORDER BY id DESC LIMIT 1",
                (paciente_id,),
            ).fetchone()
        return _row_to_dict(row)

    def listar_antecedentes(self) -> list[dict]:
        with conexion(self.db_path) as conn:
            rows = conn.execute("SELECT * FROM antecedentes ORDER BY id DESC").fetchall()
        return _rows_to_list(rows)

    def actualizar_antecedentes(self, antecedentes_id: int, datos: dict) -> bool:
        permitidos = (
            "enfermedad_presente", "fecha_inicio_enfermedad", "tratamiento",
            "cirugias_previas", "motivo_consulta", "exploracion",
            "estudios_laboratorio", "padecimiento",
        )
        cambios = {k: _to_iso(v) for k, v in datos.items() if k in permitidos}
        if not cambios:
            return False
        sets = ", ".join(f"{k} = ?" for k in cambios)
        with conexion(self.db_path) as conn:
            cur = conn.execute(
                f"UPDATE antecedentes SET {sets} WHERE id = ?",
                (*cambios.values(), antecedentes_id),
            )
            return cur.rowcount > 0

    def upsert_antecedentes(self, paciente_id: int, datos: dict) -> int:
        """Crea o actualiza el antecedente principal del paciente."""
        actual = self.antecedentes_principal(paciente_id)
        if actual:
            self.actualizar_antecedentes(actual["id"], datos)
            return int(actual["id"])
        nuevo = {**datos, "paciente_id": paciente_id}
        return self.crear_antecedentes(nuevo)

    def eliminar_antecedentes(self, antecedentes_id: int) -> bool:
        with conexion(self.db_path) as conn:
            cur = conn.execute("DELETE FROM antecedentes WHERE id = ?", (antecedentes_id,))
            return cur.rowcount > 0

    # ------------------------------------------------------------------
    # RECETA
    # ------------------------------------------------------------------
    def crear_receta(self, datos: dict) -> int:
        campos = ("paciente_id", "gramaje", "presentacion", "prescripcion")
        valores = tuple(_to_iso(datos.get(c)) for c in campos)
        with conexion(self.db_path) as conn:
            cur = conn.execute(
                f"INSERT INTO receta ({', '.join(campos)}) VALUES (?,?,?,?)",
                valores,
            )
            return int(cur.lastrowid)

    def obtener_receta(self, receta_id: int) -> Optional[dict]:
        with conexion(self.db_path) as conn:
            row = conn.execute(
                "SELECT * FROM receta WHERE id = ?", (receta_id,)
            ).fetchone()
        return _row_to_dict(row)

    def listar_recetas(self) -> list[dict]:
        with conexion(self.db_path) as conn:
            rows = conn.execute(
                "SELECT * FROM receta ORDER BY fecha_creacion DESC, id DESC"
            ).fetchall()
        return _rows_to_list(rows)

    def recetas_de_paciente(self, paciente_id: int) -> list[dict]:
        with conexion(self.db_path) as conn:
            rows = conn.execute(
                "SELECT * FROM receta WHERE paciente_id = ? "
                "ORDER BY fecha_creacion DESC, id DESC",
                (paciente_id,),
            ).fetchall()
        return _rows_to_list(rows)

    def actualizar_receta(self, receta_id: int, datos: dict) -> bool:
        permitidos = ("gramaje", "presentacion", "prescripcion")
        cambios = {k: datos[k] for k in permitidos if k in datos}
        if not cambios:
            return False
        sets = ", ".join(f"{k} = ?" for k in cambios)
        with conexion(self.db_path) as conn:
            cur = conn.execute(
                f"UPDATE receta SET {sets} WHERE id = ?",
                (*cambios.values(), receta_id),
            )
            return cur.rowcount > 0

    def eliminar_receta(self, receta_id: int) -> bool:
        with conexion(self.db_path) as conn:
            cur = conn.execute("DELETE FROM receta WHERE id = ?", (receta_id,))
            return cur.rowcount > 0

    # ------------------------------------------------------------------
    # SUBSECUENCIA
    # ------------------------------------------------------------------
    def crear_subsecuencia(self, datos: dict) -> int:
        campos = (
            "paciente_id", "receta_id", "fecha_consulta", "motivo",
            "polifarmacia", "valoracion_geriatrica", "exploracion",
        )
        valores = tuple(_to_iso(datos.get(c)) for c in campos)
        with conexion(self.db_path) as conn:
            cur = conn.execute(
                f"INSERT INTO subsecuencia ({', '.join(campos)}) "
                f"VALUES ({','.join('?' * len(campos))})",
                valores,
            )
            return int(cur.lastrowid)

    def obtener_subsecuencia(self, subsecuencia_id: int) -> Optional[dict]:
        with conexion(self.db_path) as conn:
            row = conn.execute(
                "SELECT * FROM subsecuencia WHERE id = ?", (subsecuencia_id,)
            ).fetchone()
        return _row_to_dict(row)

    def listar_subsecuencias(self) -> list[dict]:
        with conexion(self.db_path) as conn:
            rows = conn.execute(
                "SELECT * FROM subsecuencia ORDER BY fecha_consulta DESC, id DESC"
            ).fetchall()
        return _rows_to_list(rows)

    def subsecuencias_de_paciente(
        self, paciente_id: int, orden: str = "desc"
    ) -> list[dict]:
        direccion = "DESC" if orden.lower() == "desc" else "ASC"
        with conexion(self.db_path) as conn:
            rows = conn.execute(
                f"SELECT * FROM subsecuencia WHERE paciente_id = ? "
                f"ORDER BY fecha_consulta {direccion}, id {direccion}",
                (paciente_id,),
            ).fetchall()
        return _rows_to_list(rows)

    def actualizar_subsecuencia(self, subsecuencia_id: int, datos: dict) -> bool:
        permitidos = (
            "receta_id", "fecha_consulta", "motivo", "polifarmacia",
            "valoracion_geriatrica", "exploracion",
        )
        cambios = {k: _to_iso(datos[k]) for k in permitidos if k in datos}
        if not cambios:
            return False
        sets = ", ".join(f"{k} = ?" for k in cambios)
        with conexion(self.db_path) as conn:
            cur = conn.execute(
                f"UPDATE subsecuencia SET {sets} WHERE id = ?",
                (*cambios.values(), subsecuencia_id),
            )
            return cur.rowcount > 0

    def eliminar_subsecuencia(self, subsecuencia_id: int) -> bool:
        with conexion(self.db_path) as conn:
            cur = conn.execute(
                "DELETE FROM subsecuencia WHERE id = ?", (subsecuencia_id,)
            )
            return cur.rowcount > 0

    # ------------------------------------------------------------------
    # AGREGADOS PARA DASHBOARD Y REPORTES
    # ------------------------------------------------------------------
    def consultas_de_hoy(self) -> int:
        hoy = date.today().isoformat()
        with conexion(self.db_path) as conn:
            return int(
                conn.execute(
                    "SELECT COUNT(*) FROM subsecuencia WHERE fecha_consulta = ?",
                    (hoy,),
                ).fetchone()[0]
            )

    def recetas_del_mes(self, año: int | None = None, mes: int | None = None) -> int:
        hoy = date.today()
        año = año or hoy.year
        mes = mes or hoy.month
        prefijo = f"{año:04d}-{mes:02d}"
        with conexion(self.db_path) as conn:
            return int(
                conn.execute(
                    "SELECT COUNT(*) FROM receta WHERE fecha_creacion LIKE ?",
                    (f"{prefijo}%",),
                ).fetchone()[0]
            )

    def pct_expedientes_completos(self) -> float:
        """% de pacientes con al menos 1 antecedente y 1 subsecuencia."""
        with conexion(self.db_path) as conn:
            total = int(conn.execute("SELECT COUNT(*) FROM paciente").fetchone()[0])
            if total == 0:
                return 0.0
            completos = int(
                conn.execute(
                    "SELECT COUNT(*) FROM paciente p "
                    "WHERE EXISTS (SELECT 1 FROM antecedentes a WHERE a.paciente_id = p.id) "
                    "AND EXISTS (SELECT 1 FROM subsecuencia s WHERE s.paciente_id = p.id)"
                ).fetchone()[0]
            )
        return round(completos * 100.0 / total, 1)

    def pacientes_por_mes(self, meses: int = 12) -> list[tuple[str, int]]:
        with conexion(self.db_path) as conn:
            rows = conn.execute(
                "SELECT substr(fecha_registro,1,7) AS ym, COUNT(*) AS n "
                "FROM paciente GROUP BY ym ORDER BY ym DESC LIMIT ?",
                (meses,),
            ).fetchall()
        return [(r["ym"], r["n"]) for r in reversed(rows)]

    def distribucion_sexo(self) -> dict[str, int]:
        with conexion(self.db_path) as conn:
            rows = conn.execute(
                "SELECT sexo, COUNT(*) FROM paciente GROUP BY sexo"
            ).fetchall()
        out = {"M": 0, "F": 0, "O": 0}
        for r in rows:
            sexo = r[0] or "O"
            out[sexo] = out.get(sexo, 0) + r[1]
        return out

    def diagnosticos_frecuentes(self, top: int = 10) -> list[tuple[str, int]]:
        with conexion(self.db_path) as conn:
            rows = conn.execute(
                "SELECT TRIM(LOWER(enfermedad_presente)) AS dx, COUNT(*) AS n "
                "FROM antecedentes "
                "WHERE enfermedad_presente IS NOT NULL AND TRIM(enfermedad_presente) != '' "
                "GROUP BY dx ORDER BY n DESC LIMIT ?",
                (top,),
            ).fetchall()
        return [(r["dx"], r["n"]) for r in rows]

    def pacientes_top_subsecuencias(self, top: int = 10) -> list[dict]:
        with conexion(self.db_path) as conn:
            rows = conn.execute(
                "SELECT p.id, p.nombre_completo, COUNT(s.id) AS total "
                "FROM paciente p LEFT JOIN subsecuencia s ON s.paciente_id = p.id "
                "GROUP BY p.id ORDER BY total DESC, p.nombre_completo LIMIT ?",
                (top,),
            ).fetchall()
        return _rows_to_list(rows)

    def actividad_reciente(self, n: int = 10) -> list[dict]:
        """Últimas subsecuencias con nombre del paciente."""
        with conexion(self.db_path) as conn:
            rows = conn.execute(
                "SELECT s.id, s.fecha_consulta, s.motivo, "
                "       p.id AS paciente_id, p.nombre_completo "
                "FROM subsecuencia s JOIN paciente p ON p.id = s.paciente_id "
                "ORDER BY s.fecha_consulta DESC, s.id DESC LIMIT ?",
                (n,),
            ).fetchall()
        return _rows_to_list(rows)
