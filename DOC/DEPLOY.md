# Cài đặt, thử Normal và lấy log

## Tải và triển khai

Tải **booPhan-1.0.0.zip** tại [bản phát hành 1.0.0](https://github.com/phucduckhanh/booPhan/releases/tag/v1.0.0), giải nén ra một thư mục. Gói gồm bộ cài Windows, bộ thu log macOS và hướng dẫn. Có thể tải riêng EXE hoặc ZIP Diagnostics-macOS nếu chỉ cần một phần.

- Windows: chạy `booPhan-1.0.0-Windows.exe`. Chọn đúng USB theo model/dung lượng. **Install xóa dữ liệu**; sao lưu trước. Chỉ nhập YES một lần, nhận mọi kiểu hoa/thường, ô nhập bắt đầu trống và có sẵn con trỏ. Update giữ vùng ISO và không chuyển MBR/GPT.
- Giữ mặc định GPT/NTFS, Secure Boot Support tắt cho gói tự biên dịch chưa ký này. Mục Secure Boot Support khác Secure Boot trong firmware. Không bật mục này để kỳ vọng vượt xác minh chữ ký.
- Chép `Socola's Boot.ISO` vào thư mục gốc **ファン**; không chép vào EFI booPhan. NTFS có thể chỉ đọc trên macOS: chép ISO bằng Windows hoặc trình điều khiển NTFS đã có quyền ghi.
- iMac Intel: cắm trực tiếp cổng USB tốt, giữ Option khi khởi động → chọn icon USB/EFI Boot → ISO → **Normal**. HP: chọn USB UEFI trong boot menu.
- Đo thời gian từ lúc chọn Normal đến khi thấy desktop WinPE. Ghi cùng USB/ISO, cổng, model máy, chế độ và thời gian; đối chiếu WIMBOOT chỉ khi cần. Normal không có cơ chế tự chuyển WIMBOOT.

## Icon và tệp ẩn

Hai phân vùng dùng hai bộ icon khác nhau. Các tệp icon, autorun và metadata được chép tự động, đặt Hidden/System. EFI là ESP không tự cấp ký tự ổ. Vùng ISO vẫn hiện để dùng bình thường. Khi bật xem tệp ẩn/protected files, bạn vẫn có thể thấy tệp hỗ trợ; không cần xóa chúng.

Finder/Explorer có cache và chính sách icon riêng: tháo USB an toàn rồi cắm lại để xem. EFI chỉ hiện icon volume sau khi được chủ động gắn; icon Option là vị trí khác. Nếu thiếu icon, lấy InstallerLog và bộ log bên dưới; không áp dụng lại bằng Terminal sau mỗi lần cài.

## Lấy log trên macOS

1. Sau lượt thử, khởi động lại vào macOS và cắm USB. Mở thư mục **Diagnostics-macOS** trong gói đã giải nén; **không tìm log trong thư mục gốc ファン**.
2. Bấm đúp `Thu-log-booPhan.command`. Nếu macOS chặn: chọn **Done**, vào **System Settings → Privacy & Security → Open Anyway** đúng tệp vừa tải rồi mở lại. Không chọn Move to Trash, không tắt Gatekeeper toàn máy.
3. Ở `Nhan may (A hoac B, Enter neu bo qua)`, nhập A/B để phân biệt máy, hoặc nhấn Enter. Nhập mật khẩu quản trị khi yêu cầu; Terminal không hiện ký tự mật khẩu là bình thường.
4. Đợi thông báo hoàn tất. ZIP nằm ngay trong **Diagnostics-macOS/Reports/Mac-YYYYMMDD-HHMMSS.zip**. Gửi ZIP và ảnh mốc cuối nếu treo; kèm thời gian Normal tới desktop nếu đã vào được.

Công cụ tự đọc USB ngoài vật lý, GPT/FAT, hash EFI/icon và `booPhan-BootLog.txt` kể cả EFI chưa gắn. Không định dạng, sửa hệ thống tệp, mount/unmount, đổi NVRAM/SIP hoặc tự upload. Không thu serial/Hardware UUID của máy; báo cáo có tên USB/volume. Không cần tạo USB phụ.

Log EFI bắt đầu khi ứng dụng Normal chạy; lỗi xảy ra trước đó có thể chưa có log. Dòng `che_do_image_chain` xác nhận Normal; `normal_io` ghi chính sách I/O và số hit/miss trước bàn giao. Các số này không đo toàn bộ quá trình tải Windows sau bàn giao. Bộ thu không thể khôi phục mọi trạng thái khi mất điện/treo; ảnh mốc cuối vẫn có giá trị.

## Lấy log Windows

Đóng booPhan sau khi cài/Update. `booPhan-InstallerLog.txt` được giữ cạnh EXE; nếu thư mục đó không ghi được thì ở `%TEMP%`. Tệp ghi commit/build, thiết bị được chọn, kết quả ghi và icon. Gửi kèm báo cáo macOS nếu lỗi liên quan iMac.
