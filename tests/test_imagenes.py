from pathlib import Path

import pytest

from utils import imagenes
from utils.imagenes import (
    copiar_imagen_estudio,
    deserializar_rutas,
    eliminar_imagen,
    serializar_rutas,
)


@pytest.fixture
def imagen_origen(tmp_path: Path) -> Path:
    f = tmp_path / "estudio.png"
    f.write_bytes(b"\x89PNG\r\n\x1a\n" + b"0" * 50)
    return f


def test_copiar_imagen(monkeypatch, tmp_path, imagen_origen):
    base = tmp_path / "datos"

    def fake_dir(paciente_id):
        d = base / "estudios" / str(paciente_id)
        d.mkdir(parents=True, exist_ok=True)
        return d

    monkeypatch.setattr(imagenes, "get_estudios_dir", fake_dir)
    ruta = copiar_imagen_estudio(imagen_origen, paciente_id=42)
    p = Path(ruta)
    assert p.exists()
    assert p.parent.name == "42"
    assert p.suffix == ".png"


def test_copiar_imagen_extension_invalida(monkeypatch, tmp_path):
    f = tmp_path / "doc.pdf"
    f.write_bytes(b"%PDF-1.4")
    monkeypatch.setattr(imagenes, "get_estudios_dir", lambda pid: tmp_path)
    with pytest.raises(ValueError):
        copiar_imagen_estudio(f, paciente_id=1)


def test_copiar_imagen_inexistente(tmp_path):
    with pytest.raises(FileNotFoundError):
        copiar_imagen_estudio(tmp_path / "no-existe.png", paciente_id=1)


def test_serializar_y_deserializar():
    rutas = ["/a/b.png", "/a/c.jpg"]
    s = serializar_rutas(rutas)
    assert deserializar_rutas(s) == rutas


def test_deserializar_vacio():
    assert deserializar_rutas("") == []
    assert deserializar_rutas(None) == []


def test_deserializar_string_suelto():
    assert deserializar_rutas("/ruta/legacy.png") == ["/ruta/legacy.png"]


def test_eliminar_imagen(tmp_path):
    f = tmp_path / "x.png"
    f.write_bytes(b"x")
    assert eliminar_imagen(f) is True
    assert not f.exists()
    assert eliminar_imagen(f) is False
