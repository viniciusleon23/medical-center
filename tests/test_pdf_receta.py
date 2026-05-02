from pathlib import Path

import pytest

from db.manager import DatabaseManager


@pytest.fixture(autouse=True)
def settings_y_paths(tmp_path: Path, monkeypatch):
    """Aísla QSettings y rutas de salida en tmp."""
    from PyQt6.QtCore import QCoreApplication, QSettings
    QCoreApplication.setOrganizationName("TestOrg")
    QCoreApplication.setApplicationName("TestPDF")
    s = QSettings()
    s.clear()
    s.setValue("medico/nombre", "Ana Médica")
    s.setValue("medico/especialidad", "Geriatría")
    s.setValue("medico/cedula", "12345678")
    s.sync()

    from utils import paths as _paths
    base = tmp_path / "datos"
    base.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(_paths, "get_data_dir", lambda: base)
    def _recetas(pid):
        d = base / "recetas" / str(pid)
        d.mkdir(parents=True, exist_ok=True)
        return d
    monkeypatch.setattr(_paths, "get_recetas_dir", _recetas)
    # Asegurar que pdf_receta usa la versión parcheada
    import utils.pdf_receta as _pr
    monkeypatch.setattr(_pr, "get_recetas_dir", _paths.get_recetas_dir)
    yield
    s.clear()


def test_generar_receta(db: DatabaseManager):
    pid = db.crear_paciente({"nombre_completo": "Carlos López", "sexo": "M", "fecha_nacimiento": "1940-01-01"})
    rid = db.crear_receta({"paciente_id": pid, "gramaje": "500 mg", "presentacion": "Tabletas", "prescripcion": "1 cada 8 h"})

    from utils.pdf_receta import generar_receta
    ruta = generar_receta(rid, db)
    assert ruta.exists()
    assert ruta.suffix == ".pdf"
    assert ruta.stat().st_size > 1500  # PDF mínimo razonable
    assert ruta.read_bytes().startswith(b"%PDF")


def test_receta_inexistente_lanza(db: DatabaseManager):
    from utils.pdf_receta import generar_receta
    with pytest.raises(ValueError):
        generar_receta(9999, db)
