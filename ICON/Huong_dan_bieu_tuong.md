# Biểu tượng phân vùng FAT `booPhan`

Trong `BootVolumeRoot` có bộ biểu tượng tạo từ nguyên ảnh PNG người dùng gửi. Ảnh nguồn được giữ nguyên; chỉ tạo các kích thước mà định dạng icon yêu cầu:

- `autorun.inf` và `booPhan.ico`: biểu tượng volume trong Windows.
- `.VolumeIcon.icns`: biểu tượng volume trong Finder trên macOS.
- `booPhan.png`: ảnh gốc, giữ nền trong suốt.

Chép các tệp trong `BootVolumeRoot` vào thư mục gốc của phân vùng FAT `booPhan`.

## Windows

Windows đọc cấu hình biểu tượng từ `autorun.inf`. Phân vùng boot được ẩn mặc định; biểu tượng chỉ hiển thị khi phân vùng được gắn. Một số phiên bản Windows, chính sách bảo mật hoặc loại thiết bị tháo rời có thể bỏ qua biểu tượng tùy chỉnh.

## macOS

Tệp `.VolumeIcon.icns` được chuẩn bị sẵn. Phân vùng boot dùng loại EFI System Partition nên macOS không tự gắn nó như một volume dữ liệu; sau khi người dùng chủ động gắn phân vùng, Finder có thể đọc tệp icon. Việc hiển thị còn phụ thuộc cách Finder xử lý biểu tượng volume trên từng phiên bản macOS.
