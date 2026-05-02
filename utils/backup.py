"""Backup automático/manual de la base de datos SQLite."""

from __future__ import annotations

import shutil
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

from utils.paths import get_backups_dir, get_db_path

MAX_BACKUPS = 10


def _timestamp() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S_%f")


def backup_manual(db_path: Optional[Path | str] = None) -> Path:
    """Copia la BD al directorio de backups con timestamp. Devuelve la ruta."""
    src = Path(db_path) if db_path else get_db_path()
    if not src.exists():
        raise FileNotFoundError(f"BD no encontrada: {src}")
    out = get_backups_dir() / f"consultorio_{_timestamp()}.db"
    shutil.copy2(src, out)
    limpiar_backups_antiguos()
    return out


def backup_automatico(
    db_path: Optional[Path | str] = None, intervalo_horas: int = 24
) -> Optional[Path]:
    """Crea un backup si pasaron más de `intervalo_horas` desde el último.

    Devuelve la ruta del nuevo backup, o None si no era necesario.
    Lee/escribe la última fecha en QSettings (clave backup/ultima_fecha).
    """
    from PyQt6.QtCore import QSettings  # lazy: backup también puede usarse en CLI tests

    s = QSettings()
    ultima = s.value("backup/ultima_fecha", "", type=str)
    ahora = datetime.now()
    if ultima:
        try:
            t = datetime.fromisoformat(ultima)
            if ahora - t < timedelta(hours=intervalo_horas):
                return None
        except ValueError:
            pass

    ruta = backup_manual(db_path)
    s.setValue("backup/ultima_fecha", ahora.isoformat(timespec="seconds"))
    s.sync()
    return ruta


def limpiar_backups_antiguos(max_backups: int = MAX_BACKUPS) -> int:
    """Conserva sólo los `max_backups` más recientes. Devuelve cuántos borró."""
    d = get_backups_dir()
    archivos = sorted(d.glob("consultorio_*.db"), key=lambda p: p.stat().st_mtime, reverse=True)
    a_borrar = archivos[max_backups:]
    for f in a_borrar:
        try:
            f.unlink()
        except OSError:
            pass
    return len(a_borrar)


def listar_backups() -> list[Path]:
    d = get_backups_dir()
    return sorted(d.glob("consultorio_*.db"), key=lambda p: p.stat().st_mtime, reverse=True)


def notificar_tray(parent, mensaje: str) -> None:
    """Muestra notificación discreta vía QSystemTrayIcon si está disponible."""
    try:
        from PyQt6.QtGui import QIcon
        from PyQt6.QtWidgets import QSystemTrayIcon
    except ImportError:
        return
    if not QSystemTrayIcon.isSystemTrayAvailable():
        return
    tray = getattr(parent, "_tray_icon", None)
    if tray is None:
        tray = QSystemTrayIcon(QIcon(), parent)
        tray.setToolTip("Consultorio Geriátrico")
        if hasattr(parent, "windowIcon"):
            tray.setIcon(parent.windowIcon())
        parent._tray_icon = tray
    tray.show()
    tray.showMessage(
        "Consultorio",
        mensaje,
        QSystemTrayIcon.MessageIcon.Information,
        4000,
    )
