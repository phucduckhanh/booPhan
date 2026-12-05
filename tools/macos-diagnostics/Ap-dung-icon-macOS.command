#!/bin/bash
# Explicit icon setup. The separate Thu-log command remains read only.
set -u
task_here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
mkdir -p "$task_here/Reports" || exit 1
task_log="$task_here/Reports/Icons-$(date '+%Y%m%d-%H%M%S').txt"
echo 'booPhan - ap dung icon cho USB dang gan tren macOS'
echo 'Chi cap nhat co icon Finder; khong format, khong mount EFI, khong sua ISO.'
"$task_here/booPhan-icons" 2>&1 | tee "$task_log"
task_status=${PIPESTATUS[0]}
echo "Ket qua: $task_status. Log: $task_log"
echo 'Neu NTFS chi doc/driver tu choi, gui log nay. Khong tu doi quyen/SIP.'
printf 'Nhan Enter de dong.'
IFS= read -r task_unused || true
exit "$task_status"
