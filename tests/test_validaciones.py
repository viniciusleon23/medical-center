from datetime import date, timedelta

from utils.validaciones import (
    join_errores,
    validar_email,
    validar_paciente,
    validar_receta,
    validar_subsecuencia,
)


def test_paciente_valido():
    errores = validar_paciente({
        "nombre_completo": "Juan López",
        "fecha_nacimiento": date(1950, 1, 1),
        "sexo": "M",
        "email": "juan@correo.com",
    })
    assert errores == []


def test_paciente_sin_nombre():
    errores = validar_paciente({"nombre_completo": "", "sexo": "F"})
    assert any("nombre" in e.lower() for e in errores)


def test_paciente_nombre_corto():
    errores = validar_paciente({"nombre_completo": "Jo", "sexo": "F"})
    assert any("3 caracteres" in e for e in errores)


def test_paciente_fecha_futura():
    errores = validar_paciente({
        "nombre_completo": "Test Test",
        "fecha_nacimiento": date.today() + timedelta(days=10),
        "sexo": "F",
    })
    assert any("futura" in e.lower() for e in errores)


def test_paciente_sexo_invalido():
    errores = validar_paciente({
        "nombre_completo": "Test Test",
        "sexo": "X",
    })
    assert any("sexo" in e.lower() for e in errores)


def test_paciente_email_invalido():
    errores = validar_paciente({
        "nombre_completo": "Test Test",
        "sexo": "F",
        "email": "no-es-email",
    })
    assert any("email" in e.lower() for e in errores)


def test_email_opcional():
    assert validar_email("") is True
    assert validar_email(None) is True
    assert validar_email("ok@dominio.com") is True
    assert validar_email("malo") is False


def test_receta_valida():
    assert validar_receta({"paciente_id": 1, "prescripcion": "Tomar 1 al día"}) == []


def test_receta_sin_prescripcion():
    errores = validar_receta({"paciente_id": 1, "prescripcion": "  "})
    assert any("prescripción" in e.lower() for e in errores)


def test_subsecuencia_valida():
    assert validar_subsecuencia({"paciente_id": 1, "fecha_consulta": "2024-01-01"}) == []


def test_subsecuencia_sin_fecha():
    errores = validar_subsecuencia({"paciente_id": 1, "fecha_consulta": None})
    assert any("fecha" in e.lower() for e in errores)


def test_join_errores():
    s = join_errores(["a", "b"])
    assert "• a" in s and "• b" in s
