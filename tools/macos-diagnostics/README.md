# Bộ thu log Normal trên macOS

Chạy `Thu-log-booPhan.command` cạnh binary universal `booPhan-audit`, sau khi thử Normal và quay lại macOS. Công cụ xuất ZIP trong `Reports`; không tự upload, không mount/unmount/format/repair, không đổi NVRAM hay chính sách bảo mật.

Đọc ổ ngoài vật lý có `Whole=true`, `Internal=false`, `BusProtocol=USB` trong diskutil. Mật khẩu quản trị chỉ dùng để đọc GPT/FAT/EFI qua `O_RDONLY|O_NOFOLLOW`. Chỉ mở các tên file EFI/log/icon cố định; không quét nội dung tài liệu cá nhân. Không thu serial máy/Hardware UUID; tên USB/volume có trong báo cáo. Bộ đọc giải mã log UTF-16 trực tiếp khi ESP chưa mount. Báo cáo không thay thế ảnh mốc cuối nếu treo trước khi EFI ghi được log.

Build trên Mac có Xcode command line tools:

```
sh tools/macos-diagnostics/build.sh /tmp/boophan-audit-build
```

Có x86_64 và arm64; ký ad-hoc, chưa notarize/Developer ID. Đã kiểm tra bằng ảnh GPT/FAT/EFI và chạy Intel slice qua Rosetta, kiểm tra hash đầu vào không đổi; chưa kiểm chứng trên USB vật lý/iMac trong môi trường phát triển. Collector cũng được thử nhánh diskutil thất bại và vẫn xuất ZIP lỗi, tránh lặp vô hạn khi plist không hợp lệ.

Giới hạn: FAT có sector 512 byte, file tối đa 8 MiB, xuất phần cuối log khoảng 64 KiB. Báo cáo có thể bỏ qua ổ USB4/Thunderbolt nếu diskutil không báo giao thức USB. Không đọc HFS+/APFS để tìm EFI của USB đối chứng. Không có finding không chứng minh firmware sẽ boot Normal thành công.
