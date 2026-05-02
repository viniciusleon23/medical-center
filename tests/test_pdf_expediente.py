from pathlib import Path

import pytest
from PIL import Image

from db.manager import DatabaseManager


@pytest.fixture(autouse=True)
def settings_y_paths(tmp_path: Path, monkeypatch):
    from PyQt6.QtCore import QCoreApplication, QSettings
    QCoreApplication.setOrganizationName("TestOrg")
    QCoreApplication.setApplicationName("TestPDFExpediente")
    s = QSettings()
    s.clear()
    s.setValue("medico/nombre", "Ana Médica")
    s.setValue("medico/cedula", "12345")
    s.sync()

    from utils import paths as _paths
    base = tmp_path / "datos"
    base.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(_paths, "get_data_dir", lambda: base)
    def _recetas(pid):
        d = base / "recetas" / str(pid)
        d.mkdir(parents=True, exist_ok=True)
        return d

    def _estudios(pid):
        d = base / "estudios" / str(pid)
        d.mkdir(parents=True, exist_ok=True)
        return d
    monkeypatch.setattr(_paths, "get_recetas_dir", _recetas)
    monkeypatch.setattr(_paths, "get_estudios_dir", _estudios)
    import utils.pdf_expediente as _pe
    monkeypatch.setattr(_pe, "get_recetas_dir", _paths.get_recetas_dir)
    yield
    s.clear()


def test_expediente_completo_con_imagen(db: DatabaseManager, tmp_path: Path):
    pid = db.crear_paciente({
        "nombre_completo": "María Núñez",
        "sexo": "F",
        "fecha_nacimiento": "1942-06-15",
        "telefono": "5550",
        "email": "m@x.com",
        "direccion": "Av Test 1",
    })

    img = tmp_path / "estudio.png"
    Image.new("RGB", (300, 200), "blue").save(img)

    db.crear_antecedentes({
        "paciente_id": pid,
        "enfermedad_presente": "Diabetes",
        "padecimiento": "Glucosa elevada",
        "tratamiento": "Metformina 500mg",
        "estudios_laboratorio": f'["{img}"]',
    })
    db.crear_subsecuencia({
        "paciente_id": pid,
        "fecha_consulta": "2024-03-10",
        "motivo": "Control",
        "polifarmacia": "2 fármacos",
    })
    db.crear_subsecuencia({
        "paciente_id": pid,
        "fecha_consulta": "2024-01-15",
        "motivo": "Inicial",
    })
    db.crear_receta({
        "paciente_id": pid,
        "gramaje": "500 mg",
        "presentacion": "Tabletas",
        "prescripcion": "1 cada 12h",
    })

    from utils.pdf_expediente import exportar_expediente
    ruta = exportar_expediente(pid, db)
    assert ruta.exists()
    assert ruta.suffix == ".pdf"
    assert ruta.read_bytes().startswith(b"%PDF")
    assert ruta.stat().st_size > 3000


def test_expediente_paciente_sin_datos(db: DatabaseManager):
    pid = db.crear_paciente({"nombre_completo": "Sin Datos", "sexo": "M"})
    from utils.pdf_expediente import exportar_expediente
    ruta = exportar_expediente(pid, db)
    assert ruta.exists()
    assert ruta.read_bytes().startswith(b"%PDF")


def test_expediente_inexistente_lanza(db: DatabaseManager):
    from utils.pdf_expediente import exportar_expediente
    with pytest.raises(ValueError):
        exportar_expediente(9999, db)
