
#define MyAppName "Wi-Fi IP Switcher"
#define MyAppVersion "1.0"
#define MyAppPublisher "Vasanth"
#define MyAppURL "https://github.com/Vasanth1602/wifi_switcher"
#define MyAppExeName "app.exe"
#define MyAppIcon "..\static\images\wifi_ip_switcher.ico"
#define MyPyInstallerOutput "..\dist\app"

[Setup]
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}

DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
AllowNoIcons=yes
UninstallDisplayIcon={app}\{#MyAppExeName}

OutputBaseFilename=WiFiIPSwitcher_Setup
OutputDir=..\installer
Compression=lzma
SolidCompression=yes
WizardStyle=modern
SetupIconFile={#MyAppIcon}

PrivilegesRequired=admin

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: checkedonce

[Files]
Source: "{#MyPyInstallerOutput}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\{#MyAppExeName}"

Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon; IconFilename: "{app}\{#MyAppExeName}"

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#MyAppName}}"; Flags: postinstall nowait runasoriginaluser

[UninstallRun]
Filename: "taskkill.exe"; Parameters: "/f /im {#MyAppExeName} /t"; Flags: runhidden; RunOnceId: "KillApp"

Filename: "schtasks.exe"; Parameters: "/delete /tn WiFiIPSwitcherStartupTask /f"; Flags: runhidden; StatusMsg: "Removing startup task...";

[UninstallDelete]
Type: filesandordirs; Name: "{localappdata}\WiFi_IP_Switcher"
