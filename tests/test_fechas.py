from datetime import date, timedelta

from utils.fechas import calcular_edad, formato_humano, parse_iso


def test_edad_basica():
    nacimiento = date(date.today().year - 30, 1, 1)
    assert calcular_edad(nacimiento) == 30 if (date.today().month, date.today().day) >= (1, 1) else 29


def test_edad_string_iso():
    assert calcular_edad("1945-03-15") >= 79


def test_edad_recien_nacido():
    assert calcular_edad(date.today()) == 0


def test_edad_cumpleaños_aun_no_llega():
    hoy = date.today()
    futuro_mes = (hoy.month % 12) + 1
    año = hoy.year - 30
    nacimiento = date(año, futuro_mes, min(hoy.day, 28))
    if futuro_mes <= hoy.month:
        return
    assert calcular_edad(nacimiento) == 29


def test_edad_invalida_devuelve_none():
    assert calcular_edad(None) is None
    assert calcular_edad("no-es-fecha") is None


def test_edad_no_negativa_si_fecha_futura():
    futuro = date.today() + timedelta(days=365)
    assert calcular_edad(futuro) == 0


def test_parse_iso_valido():
    assert parse_iso("2024-12-31") == date(2024, 12, 31)


def test_parse_iso_invalido():
    assert parse_iso("31/12/2024") is None
    assert parse_iso(None) is None


def test_formato_humano():
    assert formato_humano(date(2024, 12, 31)) == "31/12/2024"
    assert formato_humano("2024-01-05") == "05/01/2024"
    assert formato_humano(None) == ""
