# Biểu tượng ổ `ファン`

Trong `VolumeRoot` đã chuẩn bị sẵn biểu tượng lấy từ ảnh người dùng gửi:

- `autorun.inf` và `booPhan.ico`: biểu tượng ổ trong Windows.
- `.VolumeIcon.icns`: biểu tượng volume trong Finder.
- `booPhan.png`: ảnh PNG nguồn.

Chép các tệp trong `VolumeRoot` vào thư mục gốc của phân vùng `ファン`.

## Windows

Windows đọc cấu hình biểu tượng từ `autorun.inf`. Một số phiên bản Windows, chính sách bảo mật hoặc loại thiết bị tháo rời có thể ẩn/không áp dụng biểu tượng tùy chỉnh. Không có chương trình nào trên USB tự chạy để vượt qua thiết lập này.

## macOS

Tệp `.VolumeIcon.icns` được chuẩn bị sẵn. macOS thường gắn biểu tượng tùy chỉnh bằng metadata Finder; phân vùng NTFS thường được gắn chỉ đọc theo mặc định. Vì vậy, để Finder lưu/hiện biểu tượng ổn định, cần trình điều khiển NTFS có quyền ghi và sau đó áp dụng biểu tượng trong cửa sổ Lấy thông tin của volume. Không thể cam kết tự hiện icon trên mọi máy Mac chỉ bằng cách chép tệp vào NTFS.
