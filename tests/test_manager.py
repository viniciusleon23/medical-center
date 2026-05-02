from datetime import date

import pytest

from db.manager import DatabaseManager


def test_crear_y_obtener_paciente(db: DatabaseManager):
    pid = db.crear_paciente({
        "nombre_completo": "Test Uno",
        "fecha_nacimiento": "1940-05-10",
        "sexo": "M",
    })
    assert pid > 0
    p = db.obtener_paciente(pid)
    assert p["nombre_completo"] == "Test Uno"
    assert p["sexo"] == "M"
    assert p["fecha_registro"] is not None


def test_listar_pacientes_busqueda(db: DatabaseManager):
    db.crear_paciente({"nombre_completo": "Ana López", "sexo": "F"})
    db.crear_paciente({"nombre_completo": "Bruno Méndez", "sexo": "M"})
    db.crear_paciente({"nombre_completo": "Ana Soler", "sexo": "F"})
    todos = db.listar_pacientes()
    assert len(todos) == 3
    filtrados = db.listar_pacientes(filtro="ana")
    assert len(filtrados) == 2
    assert all("ana" in p["nombre_completo"].lower() for p in filtrados)


def test_paginacion(db: DatabaseManager):
    for i in range(120):
        db.crear_paciente({"nombre_completo": f"Paciente {i:03d}", "sexo": "M"})
    pagina1 = db.listar_pacientes(limit=50, offset=0)
    pagina2 = db.listar_pacientes(limit=50, offset=50)
    pagina3 = db.listar_pacientes(limit=50, offset=100)
    assert len(pagina1) == 50
    assert len(pagina2) == 50
    assert len(pagina3) == 20
    assert db.contar_pacientes() == 120


def test_actualizar_paciente(db: DatabaseManager, paciente_demo: int):
    ok = db.actualizar_paciente(paciente_demo, {"telefono": "999", "direccion": "Otra"})
    assert ok
    p = db.obtener_paciente(paciente_demo)
    assert p["telefono"] == "999"
    assert p["direccion"] == "Otra"


def test_eliminar_paciente_cascade(db: DatabaseManager, paciente_demo: int):
    ant_id = db.crear_antecedentes({
        "paciente_id": paciente_demo,
        "enfermedad_presente": "Diabetes",
    })
    rec_id = db.crear_receta({
        "paciente_id": paciente_demo,
        "prescripcion": "Metformina",
    })
    sub_id = db.crear_subsecuencia({
        "paciente_id": paciente_demo,
        "fecha_consulta": "2024-01-15",
        "motivo": "Control",
    })
    assert db.obtener_antecedentes(ant_id) is not None
    assert db.obtener_receta(rec_id) is not None
    assert db.obtener_subsecuencia(sub_id) is not None

    db.eliminar_paciente(paciente_demo)

    assert db.obtener_paciente(paciente_demo) is None
    assert db.obtener_antecedentes(ant_id) is None
    assert db.obtener_receta(rec_id) is None
    assert db.obtener_subsecuencia(sub_id) is None


def test_eliminar_receta_set_null_en_subsecuencia(db: DatabaseManager, paciente_demo: int):
    rec_id = db.crear_receta({"paciente_id": paciente_demo, "prescripcion": "X"})
    sub_id = db.crear_subsecuencia({
        "paciente_id": paciente_demo,
        "receta_id": rec_id,
        "fecha_consulta": "2024-01-15",
    })
    assert db.obtener_subsecuencia(sub_id)["receta_id"] == rec_id

    db.eliminar_receta(rec_id)

    sub = db.obtener_subsecuencia(sub_id)
    assert sub is not None
    assert sub["receta_id"] is None


def test_antecedentes_upsert(db: DatabaseManager, paciente_demo: int):
    id1 = db.upsert_antecedentes(paciente_demo, {"enfermedad_presente": "Hipertensión"})
    id2 = db.upsert_antecedentes(paciente_demo, {"enfermedad_presente": "Diabetes tipo 2"})
    assert id1 == id2
    actual = db.antecedentes_principal(paciente_demo)
    assert actual["enfermedad_presente"] == "Diabetes tipo 2"


def test_subsecuencias_de_paciente_orden(db: DatabaseManager, paciente_demo: int):
    db.crear_subsecuencia({"paciente_id": paciente_demo, "fecha_consulta": "2024-01-15"})
    db.crear_subsecuencia({"paciente_id": paciente_demo, "fecha_consulta": "2024-03-01"})
    db.crear_subsecuencia({"paciente_id": paciente_demo, "fecha_consulta": "2024-02-10"})
    desc = db.subsecuencias_de_paciente(paciente_demo, orden="desc")
    assert [str(s["fecha_consulta"]) for s in desc] == ["2024-03-01", "2024-02-10", "2024-01-15"]
    asc = db.subsecuencias_de_paciente(paciente_demo, orden="asc")
    assert [str(s["fecha_consulta"]) for s in asc] == ["2024-01-15", "2024-02-10", "2024-03-01"]


def test_recetas_de_paciente_aislamiento(db: DatabaseManager):
    p1 = db.crear_paciente({"nombre_completo": "Uno", "sexo": "M"})
    p2 = db.crear_paciente({"nombre_completo": "Dos", "sexo": "F"})
    db.crear_receta({"paciente_id": p1, "prescripcion": "A"})
    db.crear_receta({"paciente_id": p1, "prescripcion": "B"})
    db.crear_receta({"paciente_id": p2, "prescripcion": "C"})
    assert len(db.recetas_de_paciente(p1)) == 2
    assert len(db.recetas_de_paciente(p2)) == 1


def test_consultas_de_hoy(db: DatabaseManager, paciente_demo: int):
    hoy = date.today().isoformat()
    db.crear_subsecuencia({"paciente_id": paciente_demo, "fecha_consulta": hoy})
    db.crear_subsecuencia({"paciente_id": paciente_demo, "fecha_consulta": hoy})
    db.crear_subsecuencia({"paciente_id": paciente_demo, "fecha_consulta": "2020-01-01"})
    assert db.consultas_de_hoy() == 2


def test_recetas_del_mes(db: DatabaseManager, paciente_demo: int):
    db.crear_receta({"paciente_id": paciente_demo, "prescripcion": "X"})
    db.crear_receta({"paciente_id": paciente_demo, "prescripcion": "Y"})
    hoy = date.today()
    assert db.recetas_del_mes(hoy.year, hoy.month) == 2
    assert db.recetas_del_mes(2000, 1) == 0


def test_pct_expedientes_completos(db: DatabaseManager):
    p1 = db.crear_paciente({"nombre_completo": "Uno", "sexo": "M"})
    p2 = db.crear_paciente({"nombre_completo": "Dos", "sexo": "F"})
    db.crear_paciente({"nombre_completo": "Tres", "sexo": "F"})
    # p1 tiene antecedentes y subsecuencia => completo
    db.crear_antecedentes({"paciente_id": p1, "enfermedad_presente": "Algo"})
    db.crear_subsecuencia({"paciente_id": p1, "fecha_consulta": "2024-01-01"})
    # p2 solo antecedentes => incompleto
    db.crear_antecedentes({"paciente_id": p2, "enfermedad_presente": "Algo"})
    pct = db.pct_expedientes_completos()
    assert pct == round(100 / 3, 1)


def test_distribucion_sexo(db: DatabaseManager):
    db.crear_paciente({"nombre_completo": "M1", "sexo": "M"})
    db.crear_paciente({"nombre_completo": "M2", "sexo": "M"})
    db.crear_paciente({"nombre_completo": "F1", "sexo": "F"})
    d = db.distribucion_sexo()
    assert d["M"] == 2
    assert d["F"] == 1
    assert d["O"] == 0


def test_diagnosticos_frecuentes(db: DatabaseManager):
    p = db.crear_paciente({"nombre_completo": "X", "sexo": "M"})
    for _ in range(3):
        db.crear_antecedentes({"paciente_id": p, "enfermedad_presente": "Diabetes"})
    db.crear_antecedentes({"paciente_id": p, "enfermedad_presente": "Hipertensión"})
    top = db.diagnosticos_frecuentes(top=5)
    assert top[0] == ("diabetes", 3)
    assert ("hipertensión", 1) in top


def test_pct_sin_pacientes(db: DatabaseManager):
    assert db.pct_expedientes_completos() == 0.0


def test_caracter_especial_busqueda(db: DatabaseManager):
    db.crear_paciente({"nombre_completo": "José Núñez", "sexo": "M"})
    res = db.listar_pacientes(filtro="ñ")
    assert len(res) == 1
