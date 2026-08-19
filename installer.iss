; Батя Downloader — Inno Setup Script
; Copyright © Borodachamba Studio by Nick Antonov. All rights reserved.

#define AppName "Батя Downloader"
#define AppVersion "3.0"
#define AppPublisher "Borodachamba Studio by Nick Antonov"
#define AppExeName "BatyaDownloader.exe"

[Setup]
AppId={{B4A7A-D0WN-L04D-BATY4-2024}}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisherURL=https://github.com
AppPublisher={#AppPublisher}
DefaultDirName={autopf64}\BatyaDownloader
ArchitecturesInstallIn64BitMode=x64compatible
DefaultGroupName={#AppName}
OutputDir=dist
OutputBaseFilename=BatyaDownloader_Setup_V3_auto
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
; При обновлении всегда ставим в ту же папку, где была прошлая версия
UsePreviousAppDir=yes

[InstallDelete]
; Полностью удаляем старую версию перед установкой новой
Type: filesandordirs; Name: "{app}"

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
