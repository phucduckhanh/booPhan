# Bộ thu log Normal trên macOS

**Bản thu log v2, 03/12/2026:** ZIP `Mac-20261203-170404` thấy Memorette trong USB topology nhưng bộ thu v1 đếm 0 ổ và chưa chạy raw audit. Chưa xác định chính xác trường lọc nào thất bại vì v1 không ghi lý do. V2 lấy ứng viên từ `diskutil list external physical` bằng cả plist và văn bản, vẫn yêu cầu ổ nguyên, ngoài máy, giao thức USB và không phải ổ ảo. Ghi quyết định nhận/bỏ từng ổ vào `device-enumeration.txt`; giữ nguyên binary đọc GPT/FAT/EFI. Không yêu cầu cài lại USB để chạy bản này.

Chạy `Thu-log-booPhan.command` cạnh binary universal `booPhan-audit`, sau khi thử Normal và quay lại macOS. Công cụ xuất ZIP trong `Reports`; không tự upload, không mount/unmount/format/repair, không đổi NVRAM hay chính sách bảo mật.

Đọc ổ ngoài vật lý có `Whole=true`, `Internal=false`, `BusProtocol=USB` trong diskutil. Mật khẩu quản trị chỉ dùng để đọc GPT/FAT/EFI qua `O_RDONLY|O_NOFOLLOW`. Chỉ mở các tên file EFI/log/icon cố định; không quét nội dung tài liệu cá nhân. Không thu serial máy/Hardware UUID; tên USB/volume có trong báo cáo. Bộ đọc giải mã log UTF-16 trực tiếp khi ESP chưa mount. Báo cáo không thay thế ảnh mốc cuối nếu treo trước khi EFI ghi được log.

Build trên Mac có Xcode command line tools:

```
sh tools/macos-diagnostics/build.sh /tmp/boophan-audit-build
```

Có x86_64 và arm64; ký ad-hoc, chưa notarize/Developer ID. Đã kiểm tra bằng ảnh GPT/FAT/EFI và chạy Intel slice qua Rosetta, kiểm tra hash đầu vào không đổi; chưa kiểm chứng trên USB vật lý/iMac trong môi trường phát triển. Collector cũng được thử nhánh diskutil thất bại và vẫn xuất ZIP lỗi, tránh lặp vô hạn khi plist không hợp lệ.

Giới hạn: FAT có sector 512 byte, file tối đa 8 MiB, xuất phần cuối log khoảng 64 KiB. Báo cáo có thể bỏ qua ổ USB4/Thunderbolt nếu diskutil không báo giao thức USB. Không đọc HFS+/APFS để tìm EFI của USB đối chứng. Không có finding không chứng minh firmware sẽ boot Normal thành công.

Trước khi gửi gói, v2 đã qua 5 kiểm thử collector bằng phản hồi diskutil giả (gồm plist hỏng/thiếu trường, loại trừ ổ trong/ảo/không phải USB, không chép trường serial/UUID không cần thiết), cùng 4 kiểm thử bộ đọc trên ảnh GPT/FAT thường có đối chiếu hash không đổi. Kết quả trên USB thật được bổ sung bên dưới, riêng với các bằng chứng mô phỏng/ảnh đĩa này.

**Kết quả USB thật bổ sung:** báo cáo `Mac-20261203-171512` đã đọc được đúng USB Memorette Spin 8 GB, GPT/FAT và hash EFI. Giá trị `Whole` từ plist trống nhưng bản văn diskutil ghi `Whole: Yes`; đường dự phòng v2 đã nhận ổ. Ba hash bộ nạp/ứng dụng EFI khớp Normal test 1, không có file boot log. Việc thu log thành công không đồng nghĩa Normal trên iMac đã chạy được; xem [kết quả và bước tiếp tục](../../DOC/normal-imac-1.0.0-test.md#báo-cáo-v2-mac-20261203-171512-đã-đọc-được-usb-thật).
