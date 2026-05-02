; Script Inno Setup para Consultorio Geriátrico
; Compilar con Inno Setup 6+ en Windows. Genera Output\consultorio_setup.exe

#define MyAppName "Consultorio Geriátrico"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "Consultorio Geriátrico"
#define MyAppExeName "consultorio.exe"
#define MyAppFolder "ConsultorioGeriatrico"

[Setup]
AppId={{B6A1F4E2-8C5D-4B3F-9A1E-7D2F6B4C9E10}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\{#MyAppFolder}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
OutputDir=Output
OutputBaseFilename=consultorio_setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin
ArchitecturesInstallIn64BitMode=x64
SetupIconFile=assets\icon.ico
UninstallDisplayIcon={app}\{#MyAppExeName}

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: "desktopicon"; Description: "Crear acceso directo en el escritorio"; GroupDescription: "Accesos directos:"; Flags: checkedonce
Name: "startupicon"; Description: "Iniciar al arrancar Windows"; GroupDescription: "Accesos directos:"; Flags: unchecked

[Files]
Source: "dist\consultorio.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "assets\*"; DestDir: "{app}\assets"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "README.md"; DestDir: "{app}"; Flags: ignoreversion isreadme

[Dirs]
; Carpetas de datos en %APPDATA% — escribibles para todos los usuarios
Name: "{userappdata}\{#MyAppFolder}\datos"; Flags: uninsneveruninstall
Name: "{userappdata}\{#MyAppFolder}\datos\estudios"; Flags: uninsneveruninstall
Name: "{userappdata}\{#MyAppFolder}\datos\recetas"; Flags: uninsneveruninstall
Name: "{userappdata}\{#MyAppFolder}\backups"; Flags: uninsneveruninstall

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\Carpeta de datos"; Filename: "{userappdata}\{#MyAppFolder}\datos"
Name: "{group}\Desinstalar {#MyAppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon
Name: "{userstartup}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: startupicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Iniciar {#MyAppName}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; No borrar datos del usuario al desinstalar — el usuario debe hacerlo manualmente
Type: filesandordirs; Name: "{app}"
