"""Entry point: QApplication, QSettings, primer arranque y MainWindow."""

from __future__ import annotations

import sys
from pathlib import Path

from PyQt6.QtCore import QCoreApplication, QSettings
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QApplication

from db.manager import DatabaseManager
from ui.dialogo_medico import DialogoMedico
from ui.main_window import MainWindow
from utils.paths import get_assets_dir


def _configurar_app() -> None:
    QCoreApplication.setOrganizationName("ConsultorioGeriatrico")
    QCoreApplication.setApplicationName("ConsultorioApp")


def _cargar_estilos(app: QApplication) -> None:
    qss = get_assets_dir() / "styles.qss"
    if qss.exists():
        app.setStyleSheet(qss.read_text(encoding="utf-8"))


def _cargar_icono(app: QApplication) -> None:
    for nombre in ("icon.ico", "icon.png"):
        ruta = get_assets_dir() / nombre
        if ruta.exists():
            app.setWindowIcon(QIcon(str(ruta)))
            return


def _es_primer_arranque() -> bool:
    s = QSettings()
    if s.value("app/primera_ejecucion", True, type=bool):
        return True
    return not s.value("medico/nombre", "", type=str)


def main() -> int:
    _configurar_app()
    app = QApplication(sys.argv)
    _cargar_estilos(app)
    _cargar_icono(app)

    db = DatabaseManager()

    if _es_primer_arranque():
        dlg = DialogoMedico(primera_vez=True)
        if dlg.exec() != DialogoMedico.DialogCode.Accepted:
            return 0  # usuario canceló config inicial

    ventana = MainWindow(db)
    ventana.show()

    try:
        from utils.backup import backup_automatico, notificar_tray
        ruta = backup_automatico()
        if ruta is not None:
            notificar_tray(ventana, f"Backup creado: {ruta.name}")
    except Exception:
        pass  # backup nunca debe impedir el arranque

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
