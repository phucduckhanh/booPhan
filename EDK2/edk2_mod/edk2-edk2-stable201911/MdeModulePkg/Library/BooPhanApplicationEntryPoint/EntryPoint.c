/** @file
  Literal, allocation-free markers before the Ventoy application's constructors.
  Other EFI applications retain the stock EDK2 entry point library.
  Copyright (c) 2007 - 2018, Intel Corporation.
  Copyright (c) 2026, phucduckhanh.
  SPDX-License-Identifier: BSD-2-Clause-Patent
**/
#include <Uefi.h>
#include <Library/UefiApplicationEntryPoint.h>
#include <Library/UefiBootServicesTableLib.h>

STATIC VOID
EntryMarker (EFI_SYSTEM_TABLE *Table, CONST CHAR16 *Text)
{
  if (Table != NULL && Table->ConOut != NULL &&
      Table->ConOut->OutputString != NULL) {
    /* Do not use gST, Print(), AllocatePool(), formatting or file I/O here. */
    Table->ConOut->OutputString (Table->ConOut, (CHAR16 *)Text);
  }
}

EFI_STATUS EFIAPI
_ModuleEntryPoint (EFI_HANDLE ImageHandle, EFI_SYSTEM_TABLE *SystemTable)
{
  EFI_STATUS Status;
  if (SystemTable == NULL || SystemTable->BootServices == NULL) {
    return EFI_INVALID_PARAMETER;
  }
  EntryMarker (SystemTable, L"BP-ENTRY A00 image entry - core test 2\r\n");
  if (_gUefiDriverRevision != 0 &&
      SystemTable->Hdr.Revision < _gUefiDriverRevision) {
    EntryMarker (SystemTable, L"BP-ENTRY A01 incompatible UEFI revision\r\n");
    return EFI_INCOMPATIBLE_VERSION;
  }
  EntryMarker (SystemTable, L"BP-ENTRY A10 constructors begin\r\n");
  ProcessLibraryConstructorList (ImageHandle, SystemTable);
  EntryMarker (SystemTable, L"BP-ENTRY A11 constructors done\r\n");
  EntryMarker (SystemTable, L"BP-ENTRY A20 module main begin\r\n");
  Status = ProcessModuleEntryPointList (ImageHandle, SystemTable);
  EntryMarker (SystemTable, L"BP-ENTRY A21 module main returned\r\n");
  ProcessLibraryDestructorList (ImageHandle, SystemTable);
  EntryMarker (SystemTable, L"BP-ENTRY A99 application return\r\n");
  return Status;
}

VOID EFIAPI Exit (EFI_STATUS Status)
{
  ProcessLibraryDestructorList (gImageHandle, gST);
  gBS->Exit (gImageHandle, Status, 0, NULL);
}

EFI_STATUS EFIAPI
EfiMain (EFI_HANDLE ImageHandle, EFI_SYSTEM_TABLE *SystemTable)
{
  return _ModuleEntryPoint (ImageHandle, SystemTable);
}
