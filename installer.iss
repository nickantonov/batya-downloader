; Батя Downloader — Inno Setup Script
; Copyright © 2026 Borodachamba Studio by Nick Antonov.
; Licensed under the GNU General Public License v3. See LICENSE.

#define AppName "Батя Downloader"
#define AppVersion "3.1"
#define AppPublisher "Borodachamba Studio by Nick Antonov"
#define AppExeName "BatyaDownloader.exe"

[Setup]
AppId={{B4A7A-D0WN-L04D-BATY4-2024}}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
VersionInfoVersion=3.1.0
AppPublisherURL=https://github.com/nickantonov/batya-downloader
AppPublisher={#AppPublisher}
DefaultDirName={autopf64}\BatyaDownloader
ArchitecturesInstallIn64BitMode=x64compatible
; Всегда ставим в свежую папку Program Files (не переиспользуем путь старой версии)
UsePreviousAppDir=no
DefaultGroupName={#AppName}
OutputDir=dist
OutputBaseFilename=BatyaDownloader_Setup_V3.1_auto
SetupIconFile=img\icon.ico
WizardImageFile=img\installer_banner.bmp
WizardSmallImageFile=img\installer_small.bmp
WizardImageStretch=yes
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin
UninstallDisplayIcon={app}\{#AppExeName}
UninstallDisplayName={#AppName} {#AppVersion}
CloseApplications=yes
RestartApplications=yes

[InstallDelete]
; Гарантированно вычищаем старую версию из любых каталогов установки
Type: filesandordirs; Name: "{app}"
Type: filesandordirs; Name: "{autopf64}\BatyaDownloader"
Type: filesandordirs; Name: "{autopf32}\BatyaDownloader"

[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Создать ярлык на рабочем столе"; GroupDescription: "Дополнительные значки:"

[Files]
Source: "dist\{#AppExeName}"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#AppName}";        Filename: "{app}\{#AppExeName}"; IconFilename: "{app}\{#AppExeName}"
Name: "{group}\Удалить программу"; Filename: "{uninstallexe}"
Name: "{commondesktop}\{#AppName}"; Filename: "{app}\{#AppExeName}"; Tasks: desktopicon; IconFilename: "{app}\{#AppExeName}"

[Run]
; runascurrentuser — запускаем с правами обычного пользователя,
; иначе приложение стартует с админ-токеном и сеть (yt-dlp/превью) ломается
Filename: "{app}\{#AppExeName}"; Description: "Запустить Батя Downloader"; WorkingDir: "{app}"; Flags: nowait postinstall skipifsilent runascurrentuser
