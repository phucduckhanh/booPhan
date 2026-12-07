# booPhan 1.0.1

Tạo USB khởi động nhiều ISO, phát triển từ [Ventoy](https://github.com/ventoy/Ventoy) của longpanda. Liên hệ: [@phucduckhanh](https://t.me/phucduckhanh).

Bản **1.0.1 — Edition 20261207-r1**, dựa trên Ventoy 1.1.19. [Tải bản phát hành](https://github.com/phucduckhanh/booPhan/releases) · [Cài đặt và lấy log](DOC/DEPLOY.md) · [Phát triển/kiểm thử](DOC/DEVELOPMENT.md) · [Thay đổi](CHANGELOG.md) · [Việc cho bản sau](DOC/NEXT-VERSION.md)

## Sử dụng

1. Trên Windows, mở `booPhan-1.0.1-Windows.exe`, chọn đúng USB theo model/dung lượng.
2. USB đã có booPhan: chọn **Update** để giữ vùng ISO. Cài mới: chọn **Install**, đọc cảnh báo xóa dữ liệu và nhập **YES** một lần.
3. Chép ISO vào phân vùng **ファン**. Khởi động từ USB, chọn ISO → **Normal**.
4. Trên macOS, chạy `booPhan-macOS.command` trong bộ kit một lần để hiện icon cho cả hai phân vùng.

Mặc định cài mới: GPT, NTFS, **Secure Boot Support ON** (Windows và Linux): boot được cả máy tắt lẫn bật Secure Boot. Update giữ bảng phân vùng, dữ liệu và thiết lập Secure Boot đang có. Máy đang bật Secure Boot: lần boot đầu nạp khoá booPhan một lần trong MokManager (xem [hướng dẫn](DOC/DEPLOY.md#máy-bật-secure-boot)). Bộ cài không tắt Secure Boot của máy.

Màn hình boot không hiện mốc chẩn đoán. Khi cần khoanh vùng lỗi, nhấn **Ctrl+D** ở menu booPhan rồi chọn ISO; `booPhan-BootLog.txt` trên phân vùng EFI luôn được ghi.

## Phân vùng và nhận diện

| Phân vùng | Vai trò | Icon |
|---|---|---|
| ファン | ISO/dữ liệu, hiện bình thường | `ICON/VolumeRoot` |
| booPhan | EFI/FAT16, ẩn và không tự cấp ký tự ổ | `ICON/BootVolumeRoot`, khác icon dữ liệu |

Bộ cài tự chép icon Windows/macOS, metadata Finder và ẩn các tệp hỗ trợ. Phân vùng EFI chỉ hiện khi chủ động gắn. Không đổi tên/xóa tệp boot bằng tay. Thư mục nội bộ trên EFI là `booPhan/`; cấu hình plugin trên phân vùng dữ liệu vẫn tương thích `ventoy/ventoy.json`.

## Phần cứng đã thử

| Máy | Kết quả |
|---|---|
| HP Pro SFF 400 G9 | Normal chạy được |
| iMac16,1 (Late 2015, Apple EFI 1.10) | Normal chạy được; từ ứng dụng EFI tới bàn giao khoảng 2 giây |

Không suy rộng sang mọi ISO, firmware, PC bật Secure Boot, Mac có T2 hoặc Apple silicon. Công cụ log macOS chạy được trên Mac Intel và Apple silicon, nhưng điều đó không có nghĩa USB x64 boot được trên Apple silicon.

## Bản quyền

GPL-3.0-or-later; giữ thông báo của Ventoy/longpanda và giấy phép các thành phần đi kèm. Thư viện entry EDK2 dùng BSD-2-Clause-Patent. Mỗi bộ cài ghi commit nguồn trong `BUILD-INFO.txt` và SHA-256 trên trang phát hành.
