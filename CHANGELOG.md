# Changelog

## 1.0.0 — 2026-12-04

Bản sản phẩm đầu tiên, hợp nhất nguồn và công cụ kiểm tra từ quá trình thử iMac.

- Sửa constructor trước entry Normal trên Apple EFI 1.x; giữ Normal image-chain và không tự chuyển WIMBOOT.
- Đọc ISO theo sector/căn chỉnh native, chia lượt firmware tối đa 128 KiB, truyền lỗi I/O; cache đọc trước 64 KiB riêng Apple EFI 1.x.
- Hai bộ icon phân vùng Windows/macOS khác nhau, metadata Finder và Hidden/System tự áp dụng; giữ icon tùy chỉnh hợp lệ khi Update.
- EXE đa kích thước icon; footer/logo/liên hệ và theme thống nhất booPhan, @phucduckhanh, Based on Ventoy (longpanda), GPL v3+.
- YES một lần, ô trống có focus, nhận mọi kiểu hoa/thường; lưu mặc định/lựa chọn trên Windows.
- Bộ thu log macOS universal chỉ đọc USB, kiểm tra GPT/FAT/hash/boot log; gói triển khai chung và hướng dẫn.

iMac16,1 đã vào ISO Normal bằng bản sửa entry trước đó nhưng còn chậm. Tốc độ và icon hiển thị thực tế của gói hoàn thiện cần thử lại trên iMac/HP; kết quả giả lập và kiểm tra metadata không thay thế nghiệm thu phần cứng. EFI tự biên dịch chưa có chữ ký tin cậy cho Secure Boot firmware.

Các bản 1.0.0 thử/1.0.1 trước đây là mốc nghiên cứu, không thuộc chuỗi phiên bản sản phẩm mới. Nguồn, kết luận và kiểm thử được giữ trong lịch sử Git và DOC/research.
