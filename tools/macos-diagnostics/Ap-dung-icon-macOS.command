#!/bin/bash
# Explicit icon setup. The separate Thu-log command remains read only.
set -u
task_here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
mkdir -p "$task_here/Reports" || exit 1
task_log="$task_here/Reports/Icons-$(date '+%Y%m%d-%H%M%S').txt"
echo 'booPhan - apply icons to the mounted USB on macOS'
echo 'Applies USB icons and Finder metadata (the hidden EFI is mounted briefly, then unmounted). No formatting or ISO changes.'
"$task_here/booPhan-icons" 2>&1 | tee "$task_log"
task_status=${PIPESTATUS[0]}
echo "Ket qua: $task_status. Log: $task_log"
echo 'Neu NTFS chi doc/driver tu choi, gui log nay. Khong tu doi quyen/SIP.'
printf 'Nhan Enter de dong.'
IFS= read -r task_unused || true
exit "$task_status"
