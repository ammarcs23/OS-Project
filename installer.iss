[Setup]
AppName=Process Scheduling Simulator
AppVersion=1.0
AppPublisher=Ammar Jahangir
DefaultDirName={pf}\Process Scheduling Simulator
DefaultGroupName=Process Scheduling Simulator
OutputDir=C:\Users\Ammar Jahangir\Desktop\Output
OutputBaseFilename=ProcessSchedulingSimulatorSetup
SetupIconFile=D:\Operating System\icon.ico
WizardStyle=modern
DisableProgramGroupPage=yes
UninstallDisplayIcon={app}\Process Scheduling Simulator.exe
Compression=lzma
SolidCompression=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create Desktop Shortcut"; GroupDescription: "Additional Icons:"; Flags: checkedonce

[Files]
Source: "D:\Operating System\Process Scheduling Simulator\OS-Project\dist\Process Scheduling Simulator.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Process Scheduling Simulator"; Filename: "{app}\Process Scheduling Simulator.exe"
Name: "{commondesktop}\Process Scheduling Simulator"; Filename: "{app}\Process Scheduling Simulator.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\Process Scheduling Simulator.exe"; Description: "Launch Process Scheduling Simulator"; Flags: nowait postinstall skipifsilent