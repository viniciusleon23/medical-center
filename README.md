# Consultorio Geriátrico

App de escritorio (PyQt6) para gestión de consultorio médico geriátrico:
pacientes, antecedentes, subsecuencias, recetas, expedientes en PDF y
reportes con gráficas.

- **Target**: 1 PC Windows (instalador) — desarrollo en macOS también
  funcional.
- **Sin login**, monousuario.
- **Datos locales**: SQLite (`consultorio.db`) en
  `%APPDATA%/ConsultorioGeriatrico/datos/` (Windows) o `<repo>/datos/`
  (dev).

---

## Stack

- Python 3.11+
- PyQt6, ReportLab, Pillow, matplotlib
- pytest + pytest-qt para la suite de tests
- PyInstaller (.spec) + Inno Setup (.iss) para distribuir en Windows

---

## Estructura

```
medical-center/
├── main.py                # Entry point
├── consultorio.spec       # PyInstaller
├── build.bat              # Atajo Windows: pyinstaller consultorio.spec
├── instalador.iss         # Script Inno Setup
├── requirements.txt
├── db/
│   ├── database.py        # Esquema SQLite + conexión
│   └── manager.py         # CRUD + agregados
├── ui/                    # Widgets PyQt6
├── utils/                 # paths, fechas, validaciones, imágenes,
│                          # pdf_receta, pdf_expediente, pdf_reportes,
│                          # backup
├── assets/                # styles.qss, iconos
├── datos/                 # BD, estudios, recetas (dev)
├── backups/
└── tests/                 # pytest
```

---

## Desarrollo (macOS / Linux)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -q                 # ejecutar suite
python main.py            # arranque
```

Primera ejecución: pide datos del médico (guardados en QSettings).

---

## Build en Windows

Requisitos: Python 3.11+, Inno Setup 6+.

```bat
:: 1. Crear y activar venv
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

:: 2. Compilar ejecutable
build.bat
:: → genera dist\consultorio.exe (one-file)

:: 3. Compilar instalador (Inno Setup)
:: Abrir instalador.iss con Inno Setup Compiler y "Compile",
:: o bien:
"C:\Program Files (x86)\Inno Setup 6\ISCC.exe" instalador.iss
:: → genera Output\consultorio_setup.exe
```

El instalador:

- Coloca `consultorio.exe` y `assets/` en `%ProgramFiles%\ConsultorioGeriatrico\`.
- Crea las carpetas `datos/`, `datos/estudios/`, `datos/recetas/` y
  `backups/` en `%APPDATA%\ConsultorioGeriatrico\`.
- Crea acceso directo en menú Inicio (siempre) y escritorio (opcional).
- No borra los datos del usuario al desinstalar.

---

## Tests

```bash
pytest -q          # suite completa
pytest -q tests/test_manager.py
```

53 tests cubren: DatabaseManager (CRUD, CASCADE, agregados), validaciones,
fechas, imágenes, PDFs (receta, expediente) y backup.

---

## Checklist QA — flujo manual completo

Ejecutar en una máquina Windows limpia tras instalar con
`consultorio_setup.exe`. Todas las casillas deben quedar marcadas.

### Primer arranque

- [ ] Abre la app desde el acceso directo del escritorio.
- [ ] Aparece el diálogo "Datos del médico" obligatorio.
- [ ] Si se cancela → la app se cierra (no abre la ventana principal).
- [ ] Tras llenar y aceptar → se ve el dashboard con sidebar a la izquierda.
- [ ] El nombre del médico aparece en el pie del sidebar.

### Pacientes

- [ ] Sección "Pacientes" → tabla vacía.
- [ ] "Nuevo paciente" → diálogo se abre, edad se calcula al cambiar la
      fecha de nacimiento.
- [ ] Validación: campos obligatorios bloquean guardar.
- [ ] Tras guardar → paciente aparece en la lista.
- [ ] Crear ≥ 51 pacientes → aparece la barra de paginación y filtra
      correctamente.
- [ ] Búsqueda por nombre/teléfono/email → filtra en ~250 ms.
- [ ] Doble clic / botón "Abrir" → entra al expediente.
- [ ] Editar paciente → cambios persisten al reabrir.
- [ ] Eliminar paciente → pide doble confirmación → CASCADE elimina
      antecedentes/subsecuencias/recetas asociadas.

### Expediente

- [ ] Header muestra nombre, edad, sexo, contacto.
- [ ] Tab "Antecedentes" → "Editar" abre el formulario.
- [ ] Adjuntar 2 imágenes JPG/PNG → miniaturas visibles → guardar →
      al reabrir reaparecen.
- [ ] Imágenes copiadas a `datos/estudios/{paciente_id}/<uuid>.<ext>`.
- [ ] Tab "Subsecuencias" → "Nueva subsecuencia" → permite asociar
      receta existente, crear nueva o dejar sin receta.
- [ ] Si elige "+ Crear nueva receta" → se abre el formulario de receta
      en cascada → al cerrar queda asociada.
- [ ] Tab "Recetas" → lista todas las recetas → "Imprimir" abre el PDF y
      lanza diálogo de impresión (Windows: `os.startfile(pdf, "print")`).
- [ ] "Exportar expediente PDF" → genera PDF con paciente +
      antecedentes + imágenes embebidas + subsecuencias + recetas.

### Receta

- [ ] "Solo guardar" → guarda sin abrir PDF.
- [ ] "Guardar e imprimir" → genera PDF en
      `%APPDATA%\ConsultorioGeriatrico\datos\recetas\{paciente_id}\` y
      lanza impresión.
- [ ] El PDF incluye nombre, cédula y especialidad del médico (desde
      QSettings).

### Dashboard

- [ ] 4 tarjetas con métricas (pacientes, consultas hoy, recetas mes, %
      expedientes completos).
- [ ] Tabla "Pacientes recientes" muestra los últimos creados.
- [ ] Lista "Actividad reciente" muestra subsecuencias y recetas.
- [ ] Doble clic en un paciente reciente → abre su expediente.

### Reportes

- [ ] 4 gráficas matplotlib visibles: pacientes/mes, sexo (pie),
      diagnósticos frecuentes (barh), top subsecuencias (barh).
- [ ] Tabla resumen poblada.
- [ ] "Actualizar" recarga.
- [ ] "Exportar PDF" → genera PDF con las 4 gráficas + tabla.

### Backup

- [ ] Cerrar y reabrir tras > 24 h → se crea backup automático en
      `%APPDATA%\ConsultorioGeriatrico\backups\` con nombre
      `consultorio_YYYYMMDD_HHMMSS_ffffff.db`.
- [ ] Notificación en system tray "Backup creado: …".
- [ ] Tras 11 backups → solo quedan los 10 más recientes.

### Persistencia

- [ ] Cerrar la app y reabrir → toda la información persiste.
- [ ] La BD vive en `%APPDATA%\ConsultorioGeriatrico\datos\consultorio.db`.
- [ ] Desinstalar y reinstalar → los datos del usuario siguen
      disponibles (el instalador no borra `%APPDATA%`).

---

## Decisiones de diseño documentadas

| Tema | Decisión |
|---|---|
| QSettings | `Org="ConsultorioGeriatrico"`, `App="ConsultorioApp"` |
| Fechas | TEXT ISO `YYYY-MM-DD` en SQLite, helpers en `utils/fechas.py` |
| Imágenes estudios | UUID, copiadas a `datos/estudios/{pid}/`, JSON en columna |
| Antecedentes | Un único registro por paciente (UPSERT) |
| Eliminación | CASCADE con doble confirmación |
| Impresión | `os.startfile(pdf, "print")` Windows; `open`/`xdg-open` fallback |
| Datos en prod | `%APPDATA%/ConsultorioGeriatrico/datos/` |

---

## Licencia

Uso interno del consultorio.
