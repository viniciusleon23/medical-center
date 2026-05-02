# Consultorio Médico — Tareas para Claude Code

App de escritorio PyQt6 para consultorio médico geriátrico.
SQLite local, 1 sola PC, sin login, Windows.
4 modelos: Paciente, Antecedentes, Receta, Subsecuencia.

---

## TAREA 1 — Diseñar esquema SQLite
Fase: 1 | Semana: 1 | Módulo: Base de datos | Prioridad: Alta

Crea el esquema SQLite para una app de consultorio geriátrico en Python.
Modelos:
- Paciente: nombre_completo, direccion, telefono, email, fecha_nacimiento, fecha_registro, sexo (M/F/O)
- Antecedentes: FK Paciente, enfermedad_presente, fecha_inicio_enfermedad, tratamiento,
  cirugias_previas, motivo_consulta, exploracion, estudios_laboratorio (ruta de imagen), padecimiento
- Receta: FK Paciente, gramaje, presentacion, prescripcion
- Subsecuencia: FK Paciente, FK Receta (nullable), fecha_consulta, motivo,
  polifarmacia, valoracion_geriatrica, exploracion

Genera el archivo database.py con SQLite3, funciones de creación de tablas y conexión.

---

## TAREA 2 — Crear clase DatabaseManager con CRUD base
Fase: 1 | Semana: 1 | Módulo: Base de datos | Prioridad: Alta

Crea una clase DatabaseManager en Python con SQLite3 que implemente CRUD completo
para las tablas Paciente, Antecedentes, Receta y Subsecuencia.
Métodos: crear, obtener_por_id, listar_todos, actualizar, eliminar.
Usa context managers para conexiones. Archivo: db/manager.py

---

## TAREA 3 — Configurar estructura base del proyecto PyQt6
Fase: 1 | Semana: 1 | Módulo: UI principal | Prioridad: Alta

Crea la estructura de carpetas y archivos base:
  main.py, ui/, db/, assets/, utils/
Incluye QApplication con QSS global, QMainWindow con sidebar (QListWidget)
y área central con QStackedWidget.

---

## TAREA 4 — Implementar sidebar de navegación
Fase: 1 | Semana: 2 | Módulo: UI principal | Prioridad: Alta

En PyQt6, crea sidebar con secciones:
  Principal → Inicio
  Clínico → Pacientes, Antecedentes, Subsecuencias, Recetas
  Análisis → Reportes
Cada ítem cambia la vista en el QStackedWidget central.
Footer con nombre del médico (desde QSettings).

---

## TAREA 5 — Implementar pantalla de inicio (dashboard)
Fase: 1 | Semana: 2 | Módulo: UI principal | Prioridad: Media

Widget de inicio con:
- 4 tarjetas métricas: total pacientes, consultas hoy, recetas del mes, % expedientes completos
- Tabla de pacientes recientes: nombre, última consulta, edad, estado
- Panel de actividad reciente
Conecta con DatabaseManager para datos reales.

---

## TAREA 6 — Inicio sin login + configuración inicial del médico
Fase: 1 | Semana: 3 | Módulo: UI principal | Prioridad: Alta

La app es de 1 solo médico, sin login.
Al iniciar por primera vez, muestra QDialog pidiendo:
  nombre, especialidad, cédula, dirección, teléfono del médico.
Guarda en QSettings. Abre directamente MainWindow en sesiones siguientes.

---

## TAREA 7 — Pantalla de lista de pacientes con búsqueda
Fase: 2 | Semana: 4 | Módulo: Pacientes | Prioridad: Alta

Widget de lista de pacientes:
- Búsqueda en tiempo real con QLineEdit
- QTableWidget: nombre, edad, teléfono, sexo, fecha registro, botón 'Ver expediente'
- Botón 'Nuevo paciente' abre formulario modal
- Paginación si hay más de 50 registros
Conecta con DatabaseManager.

---

## TAREA 8 — Formulario de registro/edición de paciente
Fase: 2 | Semana: 4 | Módulo: Pacientes | Prioridad: Alta

QDialog modal para crear o editar paciente:
- nombre_completo (QLineEdit)
- fecha_nacimiento (QDateEdit) con cálculo de edad automático
- sexo (QComboBox: M/F/O)
- dirección, teléfono, email
Validación antes de guardar. Modo creación y modo edición (recibe id_paciente).

---

## TAREA 9 — Pantalla de expediente completo del paciente
Fase: 2 | Semana: 5 | Módulo: Pacientes | Prioridad: Alta

Widget con QTabWidget para:
  Tab 1: Antecedentes
  Tab 2: Subsecuencias
  Tab 3: Recetas
Encabezado con datos del paciente (nombre, edad, sexo).
Botones: editar paciente, nueva subsecuencia, nueva receta, exportar PDF.
Recibe id_paciente como parámetro.

---

## TAREA 10 — Formulario de antecedentes clínicos
Fase: 2 | Semana: 5 | Módulo: Antecedentes | Prioridad: Alta

QDialog con campos:
  enfermedad_presente, fecha_inicio_enfermedad (QDateEdit),
  tratamiento, cirugias_previas, motivo_consulta, exploracion, padecimiento (QTextEdit)
Estudios de laboratorio: botón 'Adjuntar imagen' con QFileDialog (JPG/PNG),
muestra miniatura con QLabel, guarda imagen en /datos/estudios/{paciente_id}/,
almacena solo la ruta en SQLite.

---

## TAREA 11 — Formulario de subsecuencia
Fase: 2 | Semana: 6 | Módulo: Subsecuencias | Prioridad: Alta

QDialog con:
  fecha_consulta (QDateEdit, default hoy), motivo, polifarmacia,
  valoracion_geriatrica, exploracion (QTextEdit)
  selector de receta existente o nueva (QComboBox)
Guarda con DatabaseManager.

---

## TAREA 12 — Formulario de receta médica
Fase: 2 | Semana: 6 | Módulo: Recetas | Prioridad: Alta

QDialog con: gramaje, presentacion, prescripcion.
Botón 'Guardar e Imprimir' → guarda en BD y llama a pdf_receta.py.
Botón 'Solo guardar'.

---

## TAREA 13 — PDF de receta (v1, sin estilo)
Fase: 3 | Semana: 8 | Módulo: Impresión | Prioridad: Alta

Crea utils/pdf_receta.py con ReportLab.
POR AHORA sin membrete ni estilo, solo datos funcionales:
  nombre completo del paciente, edad, sexo, fecha de hoy,
  separador, gramaje, presentación, prescripción.
Función: generar_receta(receta_id, db_manager) -> ruta_pdf
Guarda en /datos/recetas/{paciente_id}/receta_{id}_{fecha}.pdf
Abre con os.startfile() para imprimir en Windows.
El diseño se refinará cuando se reciba el ejemplo del membrete.

---

## TAREA 14 — Expediente completo en un solo PDF (v1, sin estilo)
Fase: 3 | Semana: 9 | Módulo: Reportes | Prioridad: Alta

Crea utils/pdf_expediente.py con ReportLab.
POR AHORA sin diseño gráfico, solo datos organizados en un solo PDF:
  1. Datos del paciente: nombre, edad, sexo, teléfono, email, dirección, fecha de registro
  2. Antecedentes: todos los campos
  3. Imágenes de estudios de laboratorio incrustadas (Pillow) desde /datos/estudios/{paciente_id}/
  4. Subsecuencias ordenadas por fecha descendente: fecha, motivo, polifarmacia,
     valoración geriátrica, exploración
  5. Listado de recetas
Encabezado y pie de página en cada hoja.
Función: exportar_expediente(paciente_id, db_manager) -> ruta_pdf

---

## TAREA 15 — Pantalla de reportes y estadísticas
Fase: 3 | Semana: 9 | Módulo: Reportes | Prioridad: Media

Widget con filtros por fecha y tipo de reporte.
Estadísticas: pacientes por mes, distribución por sexo,
diagnósticos frecuentes, pacientes con más subsecuencias.
Gráficas con matplotlib embebido. Botón exportar PDF.

---

## TAREA 16 — Backup automático de SQLite
Fase: 4 | Semana: 11 | Módulo: Empaquetado | Prioridad: Alta

Crea utils/backup.py:
  backup_manual() → copia .db a /backups con timestamp
  backup_automatico() → se ejecuta al iniciar si pasaron +24h
  Conserva los últimos 10 backups.
Notificación discreta con QSystemTrayIcon al completar.

---

## TAREA 17 — Empaquetar con PyInstaller
Fase: 4 | Semana: 12 | Módulo: Empaquetado | Prioridad: Alta

Crea consultorio.spec para PyInstaller.
Incluye: assets, QSS, ReportLab, PyQt6.
Genera build.bat. El .exe debe funcionar sin instalar Python.
Incluye ícono personalizado.

---

## TAREA 18 — Instalador con Inno Setup
Fase: 4 | Semana: 12 | Módulo: Empaquetado | Prioridad: Media

Crea instalador.iss para Inno Setup:
  Instala en Program Files
  Acceso directo en escritorio y menú inicio
  Carpeta de datos en AppData para BD y backups
  Solicita directorio al usuario

---

## TAREA 19 — QA y pruebas finales
Fase: 4 | Semana: 13 | Módulo: QA | Prioridad: Alta

Checklist de pruebas:
  flujo completo: registro → antecedentes → subsecuencia → receta → PDF
  búsqueda de pacientes, validación de campos, generación de PDFs,
  backup/restauración, prueba en Windows limpio con el instalador.
Tests unitarios con pytest para DatabaseManager.
