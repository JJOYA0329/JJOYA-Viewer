#define MyAppName "JJOYA Viewer"
#define MyAppVersion "4.1"
#define MyAppPublisher "JJOYA"
#define MyAppExeName "JV.exe"
#define MyAppIcon "jv3.ico"
#define MyAppAssocKey "JJOYAViewer"

[Setup]
AppId={{9F82A1B3-4C5D-6E7F-8A9B-0C1D2E3F4A5B}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
UsePreviousAppDir=no
OutputDir=installer
OutputBaseFilename=JJOYA_Viewer_Setup_v{#MyAppVersion}
SetupIconFile={#MyAppIcon}
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin
ChangesAssociations=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
ShowLanguageDialog=auto

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "korean"; MessagesFile: "compiler:Languages\Korean.isl"

[CustomMessages]
AssocTasks=File associations:
AssocPdf=Associate PDF files (.pdf)
AssocZip=Associate ZIP/CBZ archives (.zip, .cbz)
AssocImg=Associate image files (.jpg, .png, .webp, .heic, ...)
LaunchApp=Launch {#MyAppName}
UninstallApp=Uninstall {#MyAppName}

korean.AssocTasks=파일 연결:
korean.AssocPdf=PDF 파일 (.pdf) 연결
korean.AssocZip=ZIP/CBZ 압축 파일 (.zip, .cbz) 연결
korean.AssocImg=이미지 파일 (.jpg, .png, .webp, .heic 등) 연결
korean.LaunchApp={#MyAppName} 실행
korean.UninstallApp={#MyAppName} 제거

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"
Name: "assoc_pdf"; Description: "{cm:AssocPdf}"; GroupDescription: "{cm:AssocTasks}"
Name: "assoc_zip"; Description: "{cm:AssocZip}"; GroupDescription: "{cm:AssocTasks}"
Name: "assoc_img"; Description: "{cm:AssocImg}"; GroupDescription: "{cm:AssocTasks}"

[Dirs]
Name: "{app}\Data"; Permissions: users-modify

[InstallDelete]
Type: filesandordirs; Name: "{app}\PIL"
Type: filesandordirs; Name: "{app}\PySide6"
Type: filesandordirs; Name: "{app}\pymupdf"
Type: filesandordirs; Name: "{app}\pypdfium2"
Type: filesandordirs; Name: "{app}\shiboken6"
Type: files; Name: "{app}\{#MyAppExeName}"

[Files]
Source: "jv.dist\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "{#MyAppIcon}"; DestDir: "{app}"; Flags: ignoreversion skipifsourcedoesntexist
Source: "THIRD_PARTY_NOTICES.txt"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\{#MyAppIcon}"; Tasks: desktopicon
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\{#MyAppIcon}"
Name: "{group}\{cm:UninstallApp}"; Filename: "{uninstallexe}"

[Registry]
Root: HKCU; Subkey: "Software\{#MyAppPublisher}\{#MyAppName}"; Flags: uninsdeletekeyifempty

Root: HKCR; Subkey: ".pdf"; ValueType: string; ValueName: ""; ValueData: "{#MyAppAssocKey}.PDF"; Flags: uninsdeletevalue; Tasks: assoc_pdf
Root: HKCR; Subkey: "{#MyAppAssocKey}.PDF"; ValueType: string; ValueName: ""; ValueData: "JJOYA PDF Document"; Flags: uninsdeletekey; Tasks: assoc_pdf
Root: HKCR; Subkey: "{#MyAppAssocKey}.PDF\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\{#MyAppIcon}"; Tasks: assoc_pdf
Root: HKCR; Subkey: "{#MyAppAssocKey}.PDF\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\{#MyAppExeName}"" ""%1"""; Tasks: assoc_pdf

Root: HKCR; Subkey: ".zip"; ValueType: string; ValueName: ""; ValueData: "{#MyAppAssocKey}.ZIP"; Flags: uninsdeletevalue; Tasks: assoc_zip
Root: HKCR; Subkey: ".cbz"; ValueType: string; ValueName: ""; ValueData: "{#MyAppAssocKey}.ZIP"; Flags: uninsdeletevalue; Tasks: assoc_zip
Root: HKCR; Subkey: "{#MyAppAssocKey}.ZIP"; ValueType: string; ValueName: ""; ValueData: "JJOYA Comic Archive"; Flags: uninsdeletekey; Tasks: assoc_zip
Root: HKCR; Subkey: "{#MyAppAssocKey}.ZIP\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\{#MyAppIcon}"; Tasks: assoc_zip
Root: HKCR; Subkey: "{#MyAppAssocKey}.ZIP\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\{#MyAppExeName}"" ""%1"""; Tasks: assoc_zip

Root: HKCR; Subkey: ".jpg"; ValueType: string; ValueName: ""; ValueData: "{#MyAppAssocKey}.IMG"; Flags: uninsdeletevalue; Tasks: assoc_img
Root: HKCR; Subkey: ".jpeg"; ValueType: string; ValueName: ""; ValueData: "{#MyAppAssocKey}.IMG"; Flags: uninsdeletevalue; Tasks: assoc_img
Root: HKCR; Subkey: ".png"; ValueType: string; ValueName: ""; ValueData: "{#MyAppAssocKey}.IMG"; Flags: uninsdeletevalue; Tasks: assoc_img
Root: HKCR; Subkey: ".bmp"; ValueType: string; ValueName: ""; ValueData: "{#MyAppAssocKey}.IMG"; Flags: uninsdeletevalue; Tasks: assoc_img
Root: HKCR; Subkey: ".gif"; ValueType: string; ValueName: ""; ValueData: "{#MyAppAssocKey}.IMG"; Flags: uninsdeletevalue; Tasks: assoc_img
Root: HKCR; Subkey: ".webp"; ValueType: string; ValueName: ""; ValueData: "{#MyAppAssocKey}.IMG"; Flags: uninsdeletevalue; Tasks: assoc_img
Root: HKCR; Subkey: ".heic"; ValueType: string; ValueName: ""; ValueData: "{#MyAppAssocKey}.IMG"; Flags: uninsdeletevalue; Tasks: assoc_img
Root: HKCR; Subkey: ".heif"; ValueType: string; ValueName: ""; ValueData: "{#MyAppAssocKey}.IMG"; Flags: uninsdeletevalue; Tasks: assoc_img
Root: HKCR; Subkey: ".tif"; ValueType: string; ValueName: ""; ValueData: "{#MyAppAssocKey}.IMG"; Flags: uninsdeletevalue; Tasks: assoc_img
Root: HKCR; Subkey: ".tiff"; ValueType: string; ValueName: ""; ValueData: "{#MyAppAssocKey}.IMG"; Flags: uninsdeletevalue; Tasks: assoc_img
Root: HKCR; Subkey: ".avif"; ValueType: string; ValueName: ""; ValueData: "{#MyAppAssocKey}.IMG"; Flags: uninsdeletevalue; Tasks: assoc_img
Root: HKCR; Subkey: "{#MyAppAssocKey}.IMG"; ValueType: string; ValueName: ""; ValueData: "JJOYA Image File"; Flags: uninsdeletekey; Tasks: assoc_img
Root: HKCR; Subkey: "{#MyAppAssocKey}.IMG\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\{#MyAppIcon}"; Tasks: assoc_img
Root: HKCR; Subkey: "{#MyAppAssocKey}.IMG\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\{#MyAppExeName}"" ""%1"""; Tasks: assoc_img

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchApp}"; Flags: nowait postinstall skipifsilent

[Code]
procedure KillRunningApp;
var
  ResultCode: Integer;
begin
  Exec('taskkill.exe', '/F /IM "{#MyAppExeName}"', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
end;

procedure InitializeWizard;
begin
  KillRunningApp;
end;

function InitializeUninstall(): Boolean;
begin
  KillRunningApp;
  Result := True;
end;
