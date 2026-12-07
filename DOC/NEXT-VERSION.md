# Ghi chú cho bản tiếp theo

Cập nhật sau khi phát hành booPhan 1.0.0 (2026-12-07). Đọc trước khi bắt đầu một phiên bản mới; làm xong mục nào thì xoá mục đó.

## Việc đã ghi nhận, chưa làm

1. **Ẩn hẳn chữ APFS trên Mac.** Firmware Apple in log driver APFS (`apfs.efi: LocateProtocol(AppleLogging) failed`, `er_state_obj_get_for_recovery… nothing to recover`) mỗi khi ISO quét ổ đĩa. Không phải lỗi, Ventoy gốc cũng vậy; 1.0.0 chỉ xoá màn hình một lần khi chạy ISO. Hướng làm: trong `Ventoy.efi`, khi firmware là Apple và không bật debug, gọi Console Control `SetMode(Graphics)` trước khi chuyển sang ISO (cách rEFInd/OpenCore dùng); chuyển lại Text nếu cần in lỗi. Phải thử trên iMac16,1 thật.
2. **Xác nhận nhãn Startup Manager.** 1.0.0 thêm `.disk_label`, `.disk_label_2x` (tạo bằng `bless --folder … --label booPhan` trên macOS) và `.contentDetails` vào `INSTALL/EFI/BOOT`. Cần ghi lại kết quả trên iMac: hiện "booPhan" hay vẫn "EFI Boot". Nếu đổi tên hiển thị, tạo lại hai file nhãn bằng `bless` trên máy Mac.
3. **Thay ảnh Docker CentOS 7** (hết hỗ trợ, đang dùng vault mirror) trong `Dockerfile` / `INSTALL/docker_ci_build.sh`. Cần dựng lại toolchain; làm ở PR riêng.
4. **`tools/validated-core.json`** vẫn trỏ một bản thử cũ đã xoá. Chỉ dùng khi chạy CI với input `reuse_boot_source`; cập nhật sang v1.0.0 (run, release_id, SHA-256 asset) trước khi dùng lại tính năng này.
5. **Secure Boot:** EFI được ký bằng khoá booPhan (secret `BOOPHAN_SB_KEY`, xem DEVELOPMENT.md). Cần thử ON + nạp khoá trên HP (máy bật Secure Boot) và trên iMac thật. Chuỗi shim/MokManager giống hệt Ventoy 1.1.19 (cùng hash), chỉ khác khoá.
6. **Theo dõi Ventoy gốc.** 1.0.0 dựa trên Ventoy 1.1.19 (`ddea24e`) và đã có sửa đổi duy nhất sau đó trên master Ventoy (`532782e`, zstdcataa64 cho ARM64, tính đến 2026-12-07). Kiểm tra bản mới: `git ls-remote --tags https://github.com/ventoy/Ventoy.git`.

## Quy trình phát hành (để không quên)

1. Đổi phiên bản ở mọi nơi: `VERSION`, `BUILD_EDITION` (dạng `YYYYMMDD-rN`), `INSTALL/grub/grub.cfg` (`VENTOY_VERSION`), `INSTALL/grub/themes/boophan/theme.txt`, `Installer/Windows/booPhan.nsi`, `Ventoy2Disk/Ventoy2Disk/Ventoy2Disk.rc` (UTF-16, giữ BOM), `tools/macos-diagnostics/Thu-log-booPhan.command`, README, `DOC/DEPLOY.md`, mục mới trong `CHANGELOG.md`. Chạy `python3 -m pytest tests` (`tests/test_release_hygiene.py` bắt lệch phiên bản).
2. Tạo **draft release** với tag mới, target là nhánh hoặc commit cần build.
3. Chạy workflow `ci.yml` với input `release_tag` = tag đó. Mỗi lượt ghi đè file của draft.
4. Đủ 8 job xanh thì merge vào master, rồi Publish draft.
5. Repo phải để **public**: repo private chỉ có khoảng 2.000 phút Actions miễn phí mỗi tháng (Windows tính x2, macOS x10), hết là mọi job bị từ chối với lỗi "spending limit".
