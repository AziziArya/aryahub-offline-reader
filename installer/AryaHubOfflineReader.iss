; AryaHub Offline Reader — Inno Setup 6 script
; Copyright (c) 2026 Arya Azizi | AryaHub — https://aryahub.ir — All Rights Reserved.
; Compile via:  python build.py --installer   (passes AppVersion / SourceDir / OutDir)
#ifndef AppVersion
  #define AppVersion "1.0.0"
#endif
#ifndef SourceDir
  #define SourceDir "..\release\portable\AryaHubOfflineReader"
#endif
#ifndef OutDir
  #define OutDir "..\release"
#endif

[Setup]
AppId={{6F1B2A7C-4D2E-4B7A-9C55-A27A1B0F2026}
AppName=AryaHub Offline Reader
AppVersion={#AppVersion}
AppVerName=AryaHub Offline Reader {#AppVersion}
AppPublisher=AryaHub
AppPublisherURL=https://aryahub.ir
AppSupportURL=https://aryahub.ir
AppCopyright=© 2026 Arya Azizi | AryaHub — All Rights Reserved.
DefaultDirName={autopf}\AryaHub\Offline Reader
DefaultGroupName=AryaHub
UninstallDisplayIcon={app}\AryaHubOfflineReader.exe
UninstallDisplayName=AryaHub Offline Reader
SetupIconFile=..\assets\icons\app.ico
OutputDir={#OutDir}
OutputBaseFilename=AryaHubOfflineReader-Setup
VersionInfoVersion={#AppVersion}
VersionInfoCompany=AryaHub
VersionInfoDescription=AryaHub Offline Reader Setup
VersionInfoProductName=AryaHub Offline Reader
VersionInfoCopyright=© 2026 Arya Azizi | AryaHub
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
Compression=lzma2/fast
SolidCompression=no
WizardStyle=modern
DisableProgramGroupPage=yes
LicenseFile=..\COPYRIGHT.txt

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a &desktop shortcut"; Flags: unchecked

[Files]
Source: "{#SourceDir}\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{autoprograms}\AryaHub Offline Reader"; Filename: "{app}\AryaHubOfflineReader.exe"; IconFilename: "{app}\AryaHubOfflineReader.exe"
Name: "{autodesktop}\AryaHub Offline Reader"; Filename: "{app}\AryaHubOfflineReader.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\AryaHubOfflineReader.exe"; Description: "Launch AryaHub Offline Reader"; Flags: nowait postinstall skipifsilent

[UninstallRun]
; the app removes nothing hidden; the optional "Start with Windows" Run-key value is cleaned here
Filename: "{cmd}"; Parameters: "/C reg delete HKCU\Software\Microsoft\Windows\CurrentVersion\Run /v AryaHubOfflineReader /f"; Flags: runhidden
