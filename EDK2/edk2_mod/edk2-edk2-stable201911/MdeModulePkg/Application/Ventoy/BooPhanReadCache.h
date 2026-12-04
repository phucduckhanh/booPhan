/* GPL-3.0-or-later. Read-ahead only for Apple EFI 1.x; never changes boot mode. */
#ifndef BOOPHAN_READ_CACHE_H
#define BOOPHAN_READ_CACHE_H
#define BOOPHAN_READ_AHEAD (64 * 1024)
STATIC BOOLEAN gBooPhanReadAhead = FALSE;
STATIC UINT8 *gBooPhanReadCache = NULL;
STATIC EFI_BLOCK_IO_PROTOCOL *gBooPhanCacheDevice = NULL;
STATIC UINT32 gBooPhanCacheMedia = 0;
STATIC UINT64 gBooPhanCacheOffset = 0;
STATIC UINTN gBooPhanCacheLength = 0;
STATIC UINT64 gBooPhanRequestedBytes = 0, gBooPhanCacheHits = 0, gBooPhanReadMisses = 0;

STATIC EFI_STATUS EFIAPI ventoy_read_iso_bytes(
    IN EFI_BLOCK_IO_PROTOCOL *Io, IN UINT64 Offset, IN UINTN Length, OUT VOID *Buffer)
{
    EFI_STATUS Status;
    UINTN Size;
    UINT64 LastByte;
    if (!gBooPhanReadAhead || Length >= BOOPHAN_READ_AHEAD)
        return ventoy_read_physical_bytes(Io, Offset, Length, Buffer);
    if (!Io || !Io->Media || !Buffer || !Io->Media->MediaPresent ||
        Io->Media->BlockSize == 0 || Length == 0 || Length - 1 > (~(UINT64)0) - Offset)
        return ventoy_read_physical_bytes(Io, Offset, Length, Buffer);
    gBooPhanRequestedBytes += Length;
    if (gBooPhanCacheDevice == Io && gBooPhanCacheMedia == Io->Media->MediaId &&
        Offset >= gBooPhanCacheOffset && Offset - gBooPhanCacheOffset <= gBooPhanCacheLength &&
        Length <= gBooPhanCacheLength - (UINTN)(Offset - gBooPhanCacheOffset))
    {
        CopyMem(Buffer, gBooPhanReadCache + (UINTN)(Offset - gBooPhanCacheOffset), Length);
        gBooPhanCacheHits++;
        return EFI_SUCCESS;
    }
    gBooPhanCacheLength = 0;
    /* Saturate the last-byte calculation for unusual maximum-capacity media. */
    if (Io->Media->LastBlock > DivU64x32((~(UINT64)0), Io->Media->BlockSize) - 1)
        LastByte = (~(UINT64)0);
    else
        LastByte = MultU64x32(Io->Media->LastBlock + 1, Io->Media->BlockSize) - 1;
    if (Offset > LastByte || Length - 1 > LastByte - Offset)
        return EFI_INVALID_PARAMETER;
    Size = (UINTN)MIN((UINT64)BOOPHAN_READ_AHEAD, LastByte - Offset + (LastByte != (~(UINT64)0)));
    if (Size < Length) Size = Length;
    if (gBooPhanReadCache == NULL) gBooPhanReadCache = AllocatePool(BOOPHAN_READ_AHEAD);
    if (gBooPhanReadCache == NULL) return ventoy_read_physical_bytes(Io, Offset, Length, Buffer);
    gBooPhanReadMisses++;
    Status = ventoy_read_physical_bytes(Io, Offset, Size, gBooPhanReadCache);
    if (EFI_ERROR(Status))
    {
        /* Some firmware rejects a read-ahead range although the requested bytes
         * are readable. Retry only the exact request, without caching errors. */
        return ventoy_read_physical_bytes(Io, Offset, Length, Buffer);
    }
    gBooPhanCacheDevice = Io; gBooPhanCacheMedia = Io->Media->MediaId;
    gBooPhanCacheOffset = Offset; gBooPhanCacheLength = Size;
    CopyMem(Buffer, gBooPhanReadCache, Length);
    return EFI_SUCCESS;
}

VOID ventoy_read_cache_policy(IN BOOLEAN Enable)
{
    gBooPhanReadAhead = Enable;
    gBooPhanCacheLength = 0;
    gBooPhanCacheDevice = NULL;
    gBooPhanRequestedBytes = gBooPhanCacheHits = gBooPhanReadMisses = 0;
}

VOID ventoy_read_cache_summary(OUT UINT64 *Bytes, OUT UINT64 *Hits, OUT UINT64 *Misses)
{
    *Bytes = gBooPhanRequestedBytes; *Hits = gBooPhanCacheHits; *Misses = gBooPhanReadMisses;
}

VOID ventoy_read_cache_free(VOID)
{
    if (gBooPhanReadCache) FreePool(gBooPhanReadCache);
    gBooPhanReadCache = NULL; gBooPhanCacheLength = 0; gBooPhanCacheDevice = NULL;
}
#endif
