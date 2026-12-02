Unicode true
Name "booPhan"
!ifndef VERSION
  !define VERSION "1.0.1"
!endif
!ifndef STAGE_PATH
  !error "STAGE_PATH must point to the prepared booPhan payload"
!endif
!ifndef ICON_PATH
  !error "ICON_PATH must point to the booPhan icon"
!endif
!ifndef OUTPUT_PATH
  !error "OUTPUT_PATH must point to the final Windows installer"
!endif

OutFile "${OUTPUT_PATH}"
Icon "${ICON_PATH}"
RequestExecutionLevel admin
SilentInstall silent
ShowInstDetails nevershow
AutoCloseWindow true
SetCompressor /SOLID lzma
SetCompress auto

Section "Launch booPhan"
  InitPluginsDir
  SetOutPath "$PLUGINSDIR\booPhan"
  File /r "${STAGE_PATH}\*"
  IfFileExists "$PLUGINSDIR\booPhan\booPhan.exe" launch missing

  missing:
    MessageBox MB_ICONSTOP|MB_OK "Không tìm thấy thành phần chạy booPhan trong gói này. Hãy tải lại tệp cài đặt."
    Abort

  launch:
    CreateDirectory "$LOCALAPPDATA\booPhan"
    IfFileExists "$LOCALAPPDATA\booPhan\booPhan.ini" 0 +2
      CopyFiles /SILENT "$LOCALAPPDATA\booPhan\booPhan.ini" "$PLUGINSDIR\booPhan\booPhan.ini"
    ExecWait '"$PLUGINSDIR\booPhan\booPhan.exe"'
    IfFileExists "$PLUGINSDIR\booPhan\booPhan.ini" 0 +2
      CopyFiles /SILENT "$PLUGINSDIR\booPhan\booPhan.ini" "$LOCALAPPDATA\booPhan\booPhan.ini"
    ; The payload lives in a temp folder that NSIS deletes on exit.
    ; Keep the installer log next to the downloaded setup file for support.
    IfFileExists "$PLUGINSDIR\booPhan\booPhan-InstallerLog.txt" 0 done
      ClearErrors
      CopyFiles /SILENT "$PLUGINSDIR\booPhan\booPhan-InstallerLog.txt" "$EXEDIR\booPhan-InstallerLog.txt"
      IfErrors 0 done
        CopyFiles /SILENT "$PLUGINSDIR\booPhan\booPhan-InstallerLog.txt" "$TEMP\booPhan-InstallerLog.txt"
  done:
SectionEnd
