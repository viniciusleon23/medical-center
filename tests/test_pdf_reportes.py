from pathlib import Path

import pytest
from matplotlib.figure import Figure


@pytest.fixture(autouse=True)
def aislar_paths(tmp_path: Path, monkeypatch):
    from PyQt6.QtCore import QCoreApplication, QSettings
    QCoreApplication.setOrganizationName("TestOrg")
    QCoreApplication.setApplicationName("TestPdfReportes")
    QSettings().clear()
    QSettings().setValue("medico/nombre", "Dra. Test")

    from utils import paths as _paths
    monkeypatch.setattr(_paths, "get_data_dir", lambda: tmp_path / "datos")
    (tmp_path / "datos").mkdir(parents=True, exist_ok=True)

    import utils.pdf_reportes as _pr
    monkeypatch.setattr(_pr, "get_data_dir", _paths.get_data_dir)
    yield
    QSettings().clear()


def _figura_dummy() -> Figure:
    fig = Figure(figsize=(4, 2))
    ax = fig.add_subplot(111)
    ax.bar(["a", "b", "c"], [1, 2, 3])
    return fig


def test_exportar_reportes_crea_pdf(tmp_path: Path):
    from utils.pdf_reportes import exportar_reportes

    figuras = {
        "Pacientes por mes": _figura_dummy(),
        "Distribución por sexo": _figura_dummy(),
    }
    tablas = {
        "Resumen": [
            ("Métrica", "Valor"),
            ("Total pacientes", "10"),
            ("Consultas hoy", "3"),
        ]
    }
    ruta = exportar_reportes(figuras, tablas)
    assert ruta.exists()
    assert ruta.suffix == ".pdf"
    assert ruta.stat().st_size > 1500


def test_exportar_reportes_sin_tablas(tmp_path: Path):
    from utils.pdf_reportes import exportar_reportes

    figuras = {"Solo gráfica": _figura_dummy()}
    ruta = exportar_reportes(figuras, {})
    assert ruta.exists()
    assert ruta.stat().st_size > 1000
