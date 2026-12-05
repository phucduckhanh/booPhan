# booPhan 1.0.2

Bản hoàn thiện **20261205-r2**: đối chiếu Ventoy 1.1.19/master, sửa tên ổ Windows, dùng API icon native trên macOS, logo bộ cài lớn hơn ở bên phải và mặc định tiếng Anh. Giữ các bản 1.0.0/1.0.1 để đối chiếu. [Chi tiết bản hoàn thiện](DOC/research/1.0.2-refresh.md).

Tạo USB khởi động nhiều ISO, phát triển từ [Ventoy](https://github.com/ventoy/Ventoy) của longpanda. Liên hệ: [@phucduckhanh](https://t.me/phucduckhanh).

[Tải bản 1.0.2](https://github.com/phucduckhanh/booPhan/releases/tag/v1.0.2) · [Cài đặt và lấy log](DOC/DEPLOY.md) · [Checklist](DOC/CHECKLIST.md) · [Phát triển/kiểm thử](DOC/DEVELOPMENT.md)

## Sử dụng

1. Trên Windows, mở `booPhan-1.0.2-Windows.exe`, chọn đúng USB theo model/dung lượng.
2. USB đã có booPhan: chọn **Update** để giữ vùng ISO. Cài mới: chọn **Install**, đọc cảnh báo xóa dữ liệu và nhập **YES** một lần.
3. Chép ISO vào phân vùng **ファン**. Khởi động từ USB, chọn ISO → **Normal**.

Mặc định cài mới: GPT, NTFS, Secure Boot Support tắt. Lựa chọn người dùng được lưu trên máy Windows; Update giữ bảng phân vùng và dữ liệu. Bộ cài không đổi chính sách bảo mật của firmware. Các EFI tự biên dịch chưa được ký tin cậy: bật riêng tùy chọn Secure Boot Support không đủ để boot với Secure Boot firmware đang bật.

## Phân vùng và nhận diện

| Phân vùng | Vai trò | Icon |
|---|---|---|
| ファン | ISO/dữ liệu, hiện bình thường | `ICON/VolumeRoot` |
| booPhan | EFI/FAT16, ẩn và không tự cấp ký tự ổ | `ICON/BootVolumeRoot`, khác icon dữ liệu |

Bộ cài tự chép icon Windows/macOS, metadata Finder và ẩn các tệp hỗ trợ. EFI chỉ hiện như volume khi chủ động gắn. Không đổi tên/xóa tệp boot bằng tay. Thư mục nội bộ trên EFI dùng `booPhan/`; cấu hình plugin trên phân vùng dữ liệu vẫn tương thích `ventoy/ventoy.json`.

## iMac và giới hạn xác nhận

Cùng Socola’s Boot.ISO đã chạy Normal trên HP Pro SFF 400 G9. Người dùng xác nhận bản sửa entry EFI đã vào được ISO bằng Normal trên iMac16,1 Late 2015/EFI 1.10, nhưng chậm. Bản hoàn thiện giữ sửa lỗi này, thêm đọc theo sector/căn chỉnh thực tế, truyền lỗi I/O và read-ahead 64 KiB chỉ cho Apple EFI 1.x. **Không tự chuyển Normal sang WIMBOOT.** Cần đo lại tốc độ của gói 1.0.2 mới trên iMac thật; mô phỏng không thay thế thử phần cứng.

USB không hiện ở một iMac trước đây đã được xác định do cổng USB hỏng. Không suy rộng kết quả sang mọi ISO, firmware, PC Secure Boot, Mac có T2 hoặc Apple silicon. Công cụ thu log chạy được trên macOS Intel/Apple silicon; điều đó không có nghĩa USB boot x64 chạy được trên Apple silicon.

[Kết luận và bằng chứng nghiên cứu](DOC/RESEARCH.md) · [Nguồn công cụ log](tools/macos-diagnostics)

## Bản quyền

GPL-3.0-or-later; giữ thông báo của Ventoy/longpanda và giấy phép các thành phần đi kèm. Thư viện entry EDK2 dùng BSD-2-Clause-Patent. Nguồn của từng bộ cài được nhận diện bằng commit trong `BUILD-INFO.txt` và SHA-256 ở trang phát hành.

## Thay đổi 1.0.2

F6 có menu dùng ngay khi chưa cấu hình menu riêng. Rà lại tham chiếu và phím F1–F6, kiểm tra thực bằng ảnh tổng hợp trong QEMU; ẩn firmware setup khi không hỗ trợ. Secure Boot Support ON tự chọn đường theo trạng thái firmware sau khi bộ nạp phụ chạy; OFF giữ đường trực tiếp. Sửa khởi tạo EFI cũ cho bộ nạp phụ, chặn suy luận OFF khi trạng thái lỗi và thêm dấu vết riêng. Bộ thu log đối chiếu danh sách đầy đủ/thử lại khi danh sách USB lọc rỗng. [Nghiên cứu và giới hạn 1.0.2](DOC/research/1.0.2-follow-up.md).
