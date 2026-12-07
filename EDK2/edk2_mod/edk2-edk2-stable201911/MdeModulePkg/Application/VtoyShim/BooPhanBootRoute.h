/* Auto selects a route; it never changes the firmware's security settings.
 * SPDX-License-Identifier: BSD-2-Clause-Patent
 */
#ifndef BOOPHAN_BOOT_ROUTE_H
#define BOOPHAN_BOOT_ROUTE_H

typedef enum {
    BooPhanBootStateUnknown,
    BooPhanBootStateAbsent,
    BooPhanBootStateDisabled,
    BooPhanBootStateEnabled
} BOOPHAN_BOOT_STATE;

STATIC EFI_STATUS BooPhanReadBootState(OUT BOOPHAN_BOOT_STATE *State)
{
    UINT8 Value = 0xFF;
    UINTN Size = sizeof(Value);
    EFI_STATUS Status;
    *State = BooPhanBootStateUnknown;
    if (gST == NULL || gST->RuntimeServices == NULL ||
        gST->RuntimeServices->GetVariable == NULL)
        return EFI_UNSUPPORTED;
    Status = gST->RuntimeServices->GetVariable(L"SecureBoot", &gEfiGlobalVariableGuid,
                                              NULL, &Size, &Value);
    if (Status == EFI_NOT_FOUND)
    {
        *State = BooPhanBootStateAbsent;
        return EFI_SUCCESS;
    }
    if (EFI_ERROR(Status)) return Status;
    if (Size != sizeof(Value) || Value > 1) return EFI_COMPROMISED_DATA;
    *State = Value ? BooPhanBootStateEnabled : BooPhanBootStateDisabled;
    return EFI_SUCCESS;
}

STATIC EFI_STATUS BooPhanAutoBoot(IN EFI_HANDLE ImageHandle, IN EFI_SYSTEM_TABLE *SystemTable)
{
    BOOPHAN_BOOT_STATE State;
    EFI_STATUS Status = BooPhanReadBootState(&State);
    if (EFI_ERROR(Status))
    {
        BooPhanRouteLog(ImageHandle, L"R90 unknown_state stop", Status);
        return Status;
    }
    if (State == BooPhanBootStateEnabled)
    {
        BooPhanRouteLog(ImageHandle, L"R20 secure_boot=1 route=secure", EFI_SUCCESS);
        /* An authentication failure is returned, never retried as insecure. */
        Status = ShimEfiMain(ImageHandle, SystemTable);
        BooPhanRouteLog(ImageHandle, L"R21 secure_route_returned", Status);
    }
    else
    {
        BooPhanRouteLog(ImageHandle, State == BooPhanBootStateAbsent ?
            L"R10 secure_boot=absent route=direct" : L"R11 secure_boot=0 route=direct", EFI_SUCCESS);
        Status = LaunchRealGrub(ImageHandle, REAL_GRUB_FILE);
        BooPhanRouteLog(ImageHandle, L"R12 direct_route_returned", Status);
    }
    return Status;
}
#endif
