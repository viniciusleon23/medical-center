@echo off
REM Build script para Windows. Requiere venv activado con requirements.txt.
SETLOCAL

IF NOT EXIST .venv (
    echo [ERROR] No existe .venv\. Crear con: python -m venv .venv
    echo         Luego: .venv\Scripts\activate ^&^& pip install -r requirements.txt
    EXIT /B 1
)

CALL .venv\Scripts\activate.bat

echo [1/3] Limpiando build anterior...
IF EXIST build rmdir /S /Q build
IF EXIST dist rmdir /S /Q dist

echo [2/3] Ejecutando PyInstaller...
pyinstaller --clean --noconfirm consultorio.spec
IF ERRORLEVEL 1 (
    echo [ERROR] PyInstaller fallo.
    EXIT /B 1
)

echo [3/3] Listo.
echo Ejecutable en: dist\consultorio.exe
echo Siguiente paso: compilar instalador.iss con Inno Setup.

ENDLOCAL
