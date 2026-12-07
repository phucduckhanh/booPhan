# Biểu tượng phân vùng boot booPhan

Các tệp biểu tượng dùng nguyên ảnh PNG gốc và giữ nền trong suốt; chỉ tạo các kích thước cần thiết cho từng định dạng.

- `.VolumeIcon.icns`: Finder trên macOS.
- `booPhan.ico` và `autorun.inf`: volume trên Windows.
- `booPhan.png`: ảnh gốc không chỉnh sửa, chỉ giữ trong repo.

Chép các tệp trên (trừ `booPhan.png`) vào thư mục gốc phân vùng FAT `booPhan`. Phân vùng boot được cấu hình ẩn mặc định; icon chỉ hiển thị khi người dùng chủ động gắn phân vùng. Windows có thể bỏ qua `autorun.inf` theo chính sách bảo mật.
