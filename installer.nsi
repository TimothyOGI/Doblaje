Unicode true
!define NAME "Estudio de doblaje"
!define OLD "Estudio de doblaje - Cantata"
!define KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\EstudioDoblaje"
Name "${NAME}"
OutFile "dist/Instalar-Estudio-de-doblaje.exe"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\Estudio de doblaje"
SetCompressor /SOLID lzma
ShowInstDetails nevershow
AutoCloseWindow true
Page instfiles
UninstPage uninstConfirm
UninstPage instfiles

Section "Instalar"
  ; quita la primera versión (la que solo traía la cantata); las tomas en Documentos no se tocan
  RMDir /r "$LOCALAPPDATA\Programs\${OLD}"
  Delete "$DESKTOP\${OLD}.lnk"
  Delete "$SMPROGRAMS\${OLD}.lnk"
  DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\EstudioDoblajeCantata"
  SetOutPath "$INSTDIR"
  File /r "dist/win-unpacked/*.*"
  WriteUninstaller "$INSTDIR\Desinstalar.exe"
  CreateShortcut "$DESKTOP\${NAME}.lnk" "$INSTDIR\${NAME}.exe"
  CreateShortcut "$SMPROGRAMS\${NAME}.lnk" "$INSTDIR\${NAME}.exe"
  WriteRegStr HKCU "${KEY}" "DisplayName" "${NAME}"
  WriteRegStr HKCU "${KEY}" "UninstallString" '"$INSTDIR\Desinstalar.exe"'
  WriteRegStr HKCU "${KEY}" "DisplayIcon" "$INSTDIR\${NAME}.exe"
  WriteRegStr HKCU "${KEY}" "Publisher" "Estudio de doblaje"
  WriteRegDWORD HKCU "${KEY}" "NoModify" 1
  WriteRegDWORD HKCU "${KEY}" "NoRepair" 1
SectionEnd

Function .onInstSuccess
  Exec '"$INSTDIR\${NAME}.exe"'
FunctionEnd

Section "Uninstall"
  Delete "$DESKTOP\${NAME}.lnk"
  Delete "$SMPROGRAMS\${NAME}.lnk"
  RMDir /r "$INSTDIR"
  DeleteRegKey HKCU "${KEY}"
SectionEnd
