[Setup]
AppName=T9 Keyboard
AppVersion=2.0
AppPublisher=ArtDesProgect
DefaultDirName={autopf}\T9 Keyboard
DefaultGroupName=T9 Keyboard
OutputDir=installer
OutputBaseFilename=T9-Setup
Compression=lzma2
SolidCompression=yes


[Files]
Source: "dist\T9-Keyboard.exe"; DestDir: "{app}"; Flags: ignoreversion


[Icons]
Name: "{group}\T9 Keyboard"; Filename: "{app}\T9-Keyboard.exe"
Name: "{autodesktop}\T9 Keyboard"; Filename: "{app}\T9-Keyboard.exe"
