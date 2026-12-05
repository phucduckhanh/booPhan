# Changelog

## 1.0.2 — 2026-12-05 (bản chuẩn 20261205-r3)

Bản chuẩn thay cho 1.0.2 r2. Giữ toàn bộ nội dung r2 và bổ sung:

- Ẩn các dòng chẩn đoán `BP-GRUB 00–03` và `BP-EFI E/B` khi boot bình thường; bật lại bằng chế độ debug (Ctrl+D ở menu). Khi ISO không khởi động được vẫn hiện một dòng lỗi ngắn.
- Bỏ biến thử `BOOPHAN_TEST_BUILD` và chuỗi phiên bản ghi cứng trong `grub.cfg`; mọi bản build (không chỉ CI) lấy phiên bản từ `VERSION`.
- `booPhan-SecureBootLog.txt` tạo log mới khi đầy 64 KiB thay vì ngừng ghi.
- Secure Boot Support mặc định OFF ở mọi bộ cài: Windows không còn hiện dấu tick và biểu tượng khóa khi chọn USB mới; bộ cài Linux (CLI, GTK, Qt, WebUI) trước đây mặc định ON nay đổi sang OFF. Update vẫn giữ thiết lập đang có trên USB.
- `booPhan-macOS.command` áp dụng icon cho cả phân vùng EFI booPhan đang ẩn: gắn tạm (nobrowse), dùng bộ icon riêng của EFI, rồi tháo ra để phân vùng vẫn ẩn. Đã kiểm tra trên FAT16 thật của macOS 15: cờ icon còn sau khi gắn lại.
- Logo trong cửa sổ bộ cài Windows dời lên để khoảng trống xuống mép dưới bằng khoảng trống sang mép phải.
- Mac: Startup Manager (giữ Option khi bật máy) hiện tên `booPhan` thay cho `EFI Boot` (nhãn `.disk_label` tạo bằng `bless --label` của macOS, đặt cạnh `BOOTX64.EFI`).
- Mac: xoá các dòng chữ APFS của firmware Apple còn sót trên nền đen khi chạy ISO; các dòng `BP-ENTRY`/`BP-SHIM` lúc vào EFI chỉ hiện ở chế độ debug (Ctrl+D). Bỏ nhãn thử "core test 2".
- Menu GRUB không còn dòng chữ xanh "phiên bản UEFI www.ventoy.net" ở góc trái dưới (tên và ghi công Ventoy vẫn có ở đầu menu).
- Thêm `tests/test_release_hygiene.py` để chặn lệch phiên bản và mã chẩn đoán lọt vào bản phát hành.
- Dọn repo: bỏ hồ sơ nghiên cứu, bằng chứng thử và tài liệu lịch sử trong `DOC/research`, `DOC/CHECKLIST.md`, `DOC/RESEARCH.md`, `tools/package_evidence.py` (vẫn còn trong lịch sử Git).

Nội dung từ r2:

- F6 có menu dùng ngay khi chưa cấu hình menu riêng; rà lại phím F1–F6 bằng QEMU; ẩn firmware setup khi không hỗ trợ.
- Secure Boot Support ON tự chọn đường theo trạng thái firmware; OFF giữ đường GRUB trực tiếp. Không đọc được trạng thái thì dừng, không hạ xuống đường không bảo mật.
- Đối chiếu Ventoy 1.1.19: NixOS systemd initrd, sửa Plugson conf-replace, ZSTD 1.6.0 dựng từ nguồn, helper ARM64 đúng kiến trúc.
- Sửa tên ổ ファン bị lỗi font trong Explorer (bỏ `label=` UTF-8 khỏi autorun); icon macOS áp dụng bằng API NSWorkspace.
- Bộ cài mặc định tiếng Anh, logo 72 px bên phải; đóng gói giấy phép các thành phần.

## 1.0.1 — 2026-12-05

- Sửa hộp nhập YES: nút OK không bật lại sau khi gõ (thiếu xử lý `EN_CHANGE`).
- Tiêu đề bộ cài và log EFI lấy phiên bản từ `VERSION`; boot log ghi thêm CPU và RAM của máy boot (không ghi serial).
- Công cụ `Ap-dung-icon-macOS.command` bật icon tùy chỉnh trên volume NTFS qua xattr.

## 1.0.0 — 2026-12-04

Bản sản phẩm đầu tiên, hợp nhất nguồn và công cụ kiểm tra từ quá trình thử iMac.

- Sửa constructor trước entry Normal trên Apple EFI 1.x; giữ Normal image-chain và không tự chuyển WIMBOOT.
- Đọc ISO theo sector/căn chỉnh native, chia lượt firmware tối đa 128 KiB, truyền lỗi I/O; cache đọc trước 64 KiB riêng Apple EFI 1.x.
- Hai bộ icon phân vùng Windows/macOS khác nhau, metadata Finder và Hidden/System tự áp dụng; giữ icon tùy chỉnh hợp lệ khi Update.
- EXE đa kích thước icon; footer/logo/liên hệ và theme thống nhất booPhan, @phucduckhanh, Based on Ventoy (longpanda), GPL v3+.
- YES một lần, ô trống có focus, nhận mọi kiểu hoa/thường; lưu mặc định/lựa chọn trên Windows.
- Bộ thu log macOS universal chỉ đọc USB, kiểm tra GPT/FAT/hash/boot log; gói triển khai chung và hướng dẫn.

iMac16,1 đã vào ISO Normal bằng bản sửa entry trước đó nhưng còn chậm. Tốc độ và icon hiển thị thực tế của gói hoàn thiện cần thử lại trên iMac/HP; kết quả giả lập và kiểm tra metadata không thay thế nghiệm thu phần cứng. EFI tự biên dịch chưa có chữ ký tin cậy cho Secure Boot firmware.

Các bản 1.0.0 thử/1.0.1 trước đây là mốc nghiên cứu, không thuộc chuỗi phiên bản sản phẩm mới. Nguồn, kết luận và kiểm thử được giữ trong lịch sử Git.
