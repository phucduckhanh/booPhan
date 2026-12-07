# Changelog

## 1.0.2 — 2026-12-07 (Edition 20261207-r2)

- Menu booPhan không còn bị kéo méo trên màn hình rộng: thay vì luôn dùng 1024x768 (tỉ lệ 4:3), menu chọn độ phân giải đúng tỉ lệ màn hình (theo EDID, nếu không có thì theo chế độ lớn nhất firmware cho phép), rộng tối đa 1920 để chữ không quá nhỏ. Độ phân giải đặt trong `ventoy.json` (theme → `gfxmode`) vẫn được ưu tiên.

## 1.0.1 — 2026-12-07 (Edition 20261207-r1)

- USB boot được trên máy **đang bật Secure Boot** (ví dụ HP Pro SFF 400 G9): cài với Secure Boot Support ON, lần đầu nạp khoá booPhan một lần trong MokManager (chọn phân vùng booPhan → `ENROLL_THIS_KEY_IN_MOKMANAGER.cer`). Các EFI của booPhan giờ được ký bằng khoá riêng của booPhan; trước đây không được ký nên máy bật Secure Boot luôn chặn (màn hình trắng khi OFF, MokManager không qua được khi ON).
- Secure Boot Support mặc định **ON** ở mọi bộ cài (Windows, Linux CLI/GTK/Qt/WebUI); OFF chỉ cần cho máy luôn tắt Secure Boot. Update vẫn giữ thiết lập đang có trên USB.
- Tệp khoá `ENROLL_THIS_KEY_IN_MOKMANAGER.cer` là mục đầu tiên trên phân vùng booPhan nên đứng đầu danh sách trong MokManager.
- Hướng dẫn mới trong `DOC/DEPLOY.md`: phân biệt Secure Boot Support ON/OFF và các bước nạp khoá.

## 1.0.0 — 2026-12-05 (Edition 20261205-r1)

Bản phát hành đầu tiên của booPhan, dựa trên Ventoy 1.1.19 (commit `ddea24e`, bản mới nhất của Ventoy tại thời điểm phát hành). Các bản thử trước đây chỉ còn trong lịch sử Git.

Nhận diện và bộ cài:

- Tên, logo, theme, footer thống nhất booPhan, @phucduckhanh, Based on Ventoy (longpanda), GPL v3+. Menu không còn dòng "www.ventoy.net" ở góc trái dưới.
- Mặc định cài mới: GPT, phân vùng dữ liệu NTFS `ファン`, phân vùng EFI FAT16 32 MiB `booPhan` ẩn, **Secure Boot Support OFF** ở mọi bộ cài (Windows, Linux CLI/GTK/Qt/WebUI). Update giữ dữ liệu, bảng phân vùng và thiết lập đang có.
- Bộ cài Windows một tệp, mặc định tiếng Anh, nhớ lựa chọn ngôn ngữ; hộp YES nhập một lần, nhận mọi kiểu hoa/thường; EXE có icon nhiều kích thước.
- Secure Boot Support ON tự chọn đường theo trạng thái firmware; không đọc được trạng thái thì dừng, không hạ xuống đường không bảo mật. EFI tự biên dịch chưa có chữ ký tin cậy.

Khởi động:

- Sửa khởi tạo trước entry trên Apple EFI 1.x (iMac16,1 boot được ISO ở chế độ Normal); đọc ISO theo sector, chia lượt tối đa 128 KiB, cache đọc trước 64 KiB riêng Apple EFI 1.x.
- Màn hình boot sạch: không in mốc chẩn đoán `BP-*`, xoá chữ APFS do firmware Apple in ra. Nhấn **Ctrl+D** ở menu để bật lại chế độ debug. `booPhan-BootLog.txt` và `booPhan-SecureBootLog.txt` (tự xoay vòng khi đầy 64 KiB) luôn được ghi.
- Mac Startup Manager hiện tên **booPhan** thay cho "EFI Boot".
- F5 có phép đo tốc độ đọc USB; F6 có menu dùng ngay khi chưa cấu hình menu riêng; phím F1–F6 đã rà bằng QEMU.
- Theo Ventoy 1.1.19: hỗ trợ NixOS systemd initrd, sửa Plugson conf-replace, ZSTD 1.6.0 dựng từ nguồn, helper ARM64 đúng kiến trúc.

Icon và macOS:

- Hai bộ icon riêng cho `ファン` và EFI `booPhan` trên Windows và macOS; tệp hỗ trợ tự ẩn; Update giữ icon tùy chỉnh hợp lệ.
- `booPhan-macOS.command` áp icon cho cả hai phân vùng bằng API của macOS (kể cả NTFS qua Tuxera; EFI được gắn tạm rồi tháo ra để vẫn ẩn).
- Bộ thu log macOS universal, chỉ đọc USB, kiểm tra GPT/FAT/hash/boot log và ghi CPU/RAM của máy boot.

Đã thử trên HP Pro SFF 400 G9 và iMac16,1 (Normal). Không suy rộng sang mọi ISO, firmware, máy bật Secure Boot, Mac có T2 hoặc Apple silicon.
