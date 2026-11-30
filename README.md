# booPhan

**booPhan** là dự án mã nguồn mở hướng tới tạo USB khởi động nhiều bộ cài và công cụ cứu hộ. Giao diện, hướng dẫn và thông báo do dự án biên soạn được ưu tiên sử dụng tiếng Việt.

## Cấu hình ổ đĩa

| Phân vùng | Nhãn | Định dạng mặc định | Nội dung |
|---|---|---|---|
| Phân vùng dữ liệu | `ファン` | NTFS | Tệp ISO và dữ liệu người dùng |
| Phân vùng khởi động | `booPhan` | FAT | Tệp khởi động và nhật ký |

Bộ cài Linux cần có lệnh `mkfs.ntfs` để tạo phân vùng dữ liệu NTFS. Nếu thiếu công cụ này, quá trình cài đặt sẽ dừng và báo lỗi. Phân vùng khởi động vẫn dùng tên kỹ thuật trong bảng GPT để tương thích với quy trình nhận diện hiện có; nhãn volume hiển thị là `booPhan`.

## Nhật ký khởi động

Bộ nạp ghi các mốc UEFI vào tệp `booPhan-BootLog.txt` ở thư mục gốc phân vùng khởi động. Nhật ký giúp xác định bước cuối cùng đã hoàn thành trước khi máy bị treo. Máy treo cứng trước khi ghi hoặc đồng bộ tệp có thể không để lại mã lỗi cuối cùng.

Windows thường ẩn phân vùng khởi động. Có thể gán ký tự ổ đĩa tạm thời bằng DiskPart để đọc tệp nhật ký; cần chọn đúng USB và phân vùng FAT trước khi gán. Không định dạng hoặc xóa phân vùng này.

## Biểu tượng ổ dữ liệu

Thư mục `ICON/VolumeRoot` có bộ tệp biểu tượng theo ảnh đã chọn: `autorun.inf` và `booPhan.ico` cho Windows, `.VolumeIcon.icns` cho Finder, cùng ảnh PNG nguồn. Chép các tệp này vào thư mục gốc phân vùng `ファン`.

Windows có thể không áp dụng biểu tượng AutoRun trên ổ tháo rời nếu chính sách bảo mật hoặc thiết lập hệ thống tắt tính năng đó. macOS thường gắn NTFS ở chế độ chỉ đọc; để Finder lưu metadata biểu tượng tùy chỉnh cần quyền ghi NTFS.

## Lưu ý sử dụng

- Cài đặt sẽ xóa dữ liệu trên thiết bị được chọn. Sao lưu trước và kiểm tra kỹ đúng ổ đĩa.
- Không coi mọi tệp ISO là tương thích với mọi máy. Khả năng khởi động phụ thuộc cấu trúc ảnh, firmware, kiến trúc và chế độ Secure Boot.
- Bộ cài macOS cần được tạo theo hướng dẫn và công cụ chính thức của Apple; không mặc nhiên có thể khởi động chỉ bằng cách chép một tệp ISO.
- Các thay đổi của nhánh booPhan cần được biên dịch và kiểm tra trên thiết bị thật trước khi dùng làm USB cứu hộ quan trọng. Bản mã nguồn này chưa phải gói phát hành đã xác nhận tương thích.

## Giấy phép

Dự án sử dụng giấy phép GPL-3.0-or-later. Giữ nguyên các thông báo bản quyền và điều khoản giấy phép trong mã nguồn, thư viện, bộ nạp và công cụ đi kèm.
