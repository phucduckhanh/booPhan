# Bộ thu log booPhan trên macOS

Chạy `Thu-log-booPhan.command` cạnh binary universal `booPhan-audit`, sau lượt thử Normal và quay lại macOS. Nhãn máy A/B tùy chọn; Enter bỏ qua. Mật khẩu quản trị chỉ dùng đọc thiết bị. ZIP ở thư mục `Reports` cạnh script. Không tìm log ở gốc phân vùng ISO.

Nếu macOS chặn mở: Done → System Settings → Privacy & Security → Open Anyway đúng tệp vừa tải → mở lại. Công cụ ký ad-hoc, chưa notarize/Developer ID. Không cần tắt Gatekeeper toàn máy. [Hướng dẫn triển khai và lấy log](https://github.com/phucduckhanh/booPhan/blob/master/DOC/DEPLOY.md).

Chỉ nhận ổ ngoài vật lý, Whole, USB; đối chiếu diskutil plist và văn bản, lưu quyết định vào device-enumeration.txt. Đọc GPT/FAT/hash EFI/icon/boot log qua O_RDONLY|O_NOFOLLOW kể cả ESP chưa gắn. Không mount/unmount/format/repair, không đổi NVRAM/SIP, không tự upload. Không thu serial máy/Hardware UUID; tên USB/volume có trong báo cáo.

Build: `sh tools/macos-diagnostics/build.sh /tmp/boophan-audit-build`. Có x86_64 và arm64; công cụ chạy trên Apple silicon không chứng minh USB boot x64 được trên máy đó.

Giới hạn: FAT sector 512 byte, file tối đa 8 MiB, chỉ xuất phần cuối log khoảng 64 KiB. Không đọc HFS+/APFS, có thể bỏ qua thiết bị không được diskutil báo USB. Lỗi trước EFI entry có thể chưa có boot log; cần thêm ảnh mốc cuối. Log trước bàn giao không đo toàn bộ tải Windows/WIM sau đó.

V2 đã đọc đúng USB thật khi plist thiếu Whole và có dữ liệu ở bản văn diskutil. [Nghiên cứu/kiểm thử](https://github.com/phucduckhanh/booPhan/blob/master/DOC/RESEARCH.md) giữ các kết luận có thể tiếp tục cho thiết bị khác. Không đưa ZIP báo cáo cá nhân hoặc ISO lên repo.

## Áp dụng icon Finder (tách khỏi thu log)

Nếu NTFS/Tuxera chưa hiện icon, bấm đúp `Ap-dung-icon-macOS.command`. Công cụ ghi cờ custom-icon native lên USB booPhan đang gắn, giữ metadata khác và kiểm tra đọc lại. Phân vùng EFI booPhan đang ẩn được gắn tạm (nobrowse) để áp bộ icon riêng của nó, rồi tháo ra ngay; không format, không đổi tệp boot hay ISO. Báo lỗi nếu driver chỉ đọc. Log `Reports/Icons-*.txt`; có thể tháo an toàn/cắm lại để Finder cập nhật. `Thu-log-booPhan.command` vẫn chỉ đọc và không tự chạy phần này.
