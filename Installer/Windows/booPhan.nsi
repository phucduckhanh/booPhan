Unicode true
Name "booPhan"
!ifndef VERSION
  !define VERSION "1.0.3"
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
VIProductVersion "${VERSION}.0"
VIAddVersionKey /LANG=1033 "ProductName" "booPhan"
VIAddVersionKey /LANG=1033 "FileDescription" "booPhan USB Installer"
VIAddVersionKey /LANG=1033 "FileVersion" "${VERSION}"
VIAddVersionKey /LANG=1033 "ProductVersion" "${VERSION}"
VIAddVersionKey /LANG=1033 "LegalCopyright" "booPhan (C) 2026 phucduckhanh; Ventoy (C) longpanda; GPL v3+"
VIAddVersionKey /LANG=1033 "Comments" "@phucduckhanh | Based on Ventoy (longpanda) | GPL v3+"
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
    ExecWait '"$PLUGINSDIR\booPhan\booPhan.exe"'
    ; The payload lives in a temp folder that NSIS deletes on exit.
    ; Keep the installer log next to the downloaded setup file for support.
    IfFileExists "$PLUGINSDIR\booPhan\booPhan-InstallerLog.txt" 0 done
      ClearErrors
      CopyFiles /SILENT "$PLUGINSDIR\booPhan\booPhan-InstallerLog.txt" "$EXEDIR\booPhan-InstallerLog.txt"
      IfErrors 0 done
        CopyFiles /SILENT "$PLUGINSDIR\booPhan\booPhan-InstallerLog.txt" "$TEMP\booPhan-InstallerLog.txt"
  done:
SectionEnd
