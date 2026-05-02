from datetime import datetime, timedelta
from pathlib import Path

import pytest

from db.manager import DatabaseManager


@pytest.fixture(autouse=True)
def aislar_paths(tmp_path: Path, monkeypatch):
    from PyQt6.QtCore import QCoreApplication, QSettings
    QCoreApplication.setOrganizationName("TestOrg")
    QCoreApplication.setApplicationName("TestBackup")
    QSettings().clear()
    QSettings().sync()

    from utils import paths as _paths
    monkeypatch.setattr(_paths, "get_data_dir", lambda: tmp_path / "datos")
    (tmp_path / "datos").mkdir(parents=True, exist_ok=True)
    backups = tmp_path / "backups"
    backups.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(_paths, "get_backups_dir", lambda: backups)

    import utils.backup as _b
    monkeypatch.setattr(_b, "get_backups_dir", _paths.get_backups_dir)
    yield
    QSettings().clear()


def test_backup_manual_crea_archivo(tmp_path: Path):
    bd = tmp_path / "datos" / "fuente.db"
    DatabaseManager(bd)  # crea esquema
    from utils.backup import backup_manual, listar_backups

    ruta = backup_manual(bd)
    assert ruta.exists()
    assert ruta.suffix == ".db"
    assert ruta.stat().st_size > 0
    assert len(listar_backups()) == 1


def test_backup_manual_bd_inexistente(tmp_path: Path):
    from utils.backup import backup_manual
    with pytest.raises(FileNotFoundError):
        backup_manual(tmp_path / "no-existe.db")


def test_backup_automatico_respeta_intervalo(tmp_path: Path):
    bd = tmp_path / "datos" / "x.db"
    DatabaseManager(bd)
    from PyQt6.QtCore import QSettings
    from utils.backup import backup_automatico, listar_backups

    # Primera vez: debe crear
    r1 = backup_automatico(bd, intervalo_horas=24)
    assert r1 is not None and r1.exists()

    # Segunda vez inmediata: no debe crear
    r2 = backup_automatico(bd, intervalo_horas=24)
    assert r2 is None

    # Forzar última fecha = hace 25 horas → debe crear
    QSettings().setValue(
        "backup/ultima_fecha",
        (datetime.now() - timedelta(hours=25)).isoformat(timespec="seconds"),
    )
    r3 = backup_automatico(bd, intervalo_horas=24)
    assert r3 is not None
    assert len(listar_backups()) == 2


def test_limpieza_conserva_max(tmp_path: Path):
    bd = tmp_path / "datos" / "x.db"
    DatabaseManager(bd)
    from utils.backup import backup_manual, limpiar_backups_antiguos, listar_backups
    import time

    for _ in range(12):
        backup_manual(bd)
        time.sleep(0.005)  # garantiza timestamp único
    # backup_manual ya invoca limpiar_backups_antiguos(MAX_BACKUPS=10)
    assert len(listar_backups()) == 10

    # Llamar limpiar_backups_antiguos manualmente con max=5
    limpiar_backups_antiguos(max_backups=5)
    assert len(listar_backups()) == 5
