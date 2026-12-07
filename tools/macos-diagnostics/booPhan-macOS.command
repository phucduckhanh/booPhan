#!/bin/bash
# macOS entry point: apply the bundled icons through the mounted volume driver.
# The separate Thu-log-booPhan.command remains read only.
set -eu
task_here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec "$task_here/Diagnostics-macOS/Ap-dung-icon-macOS.command"
