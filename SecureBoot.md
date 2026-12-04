
# Secure Boot trong booPhan

Phân tích cấu hình GPT/MBR, chuỗi ký số UEFI, giới hạn chứng thư Secure Boot và cách kiểm tra trên iMac Intel Late 2015 cùng PC mới nằm trong tài liệu [Tương thích khởi động UEFI](DOC/tuong-thich-khoi-dong-uefi.md).

Không bật chế độ bỏ qua xác thực EFI. Nút Secure Boot trong bộ cài chỉ chuẩn bị cấu trúc tương ứng; nó không thay đổi chính sách firmware và không bảo đảm chuỗi ký số được mọi máy tin cậy. Hãy xem giới hạn CA và ma trận thử nghiệm trong tài liệu trên trước khi bật Secure Boot trên máy thật.

## Khác biệt giữa các máy đang thử

| Nhóm máy | Tác động cần phân biệt |
|---|---|
| **iMac Late 2015, Intel, không có T2** | Không có Secure Boot và công tắc cho phép boot ngoài theo cơ chế T2. Kiểm tra firmware password, bảng phân vùng, phân vùng FAT/EFI và bộ nạp khi USB không hiện trong menu Option. |
| **Mac Intel có T2**, như iMac Pro và iMac 27-inch 2020 | Có chính sách Secure Boot và chính sách cho phép boot từ ổ ngoài riêng trong Startup Security Utility. Không áp dụng các bước dành cho T2 vào iMac 2015. |
| **PC UEFI**, gồm HP Pro SFF 400 G9 đang thử | Nếu Secure Boot bật trong firmware, bộ nạp phải phù hợp cơ sở khóa/chứng thư và chính sách thu hồi của máy. Báo cáo HP chạy ổn chưa cho biết Secure Boot đang bật hay tắt. |

Trong mã booPhan hiện tại, bỏ chọn **Secure Boot Support** sẽ thay `EFI/BOOT/BOOTX64.EFI` trong ảnh USB bằng GRUB trực tiếp từ `grubx64_real.efi`. Vì vậy lựa chọn này có thể thay đổi đường khởi động ngay cả trên máy không có Secure Boot. Đây là biến kiểm tra riêng; không đồng nhất nó với việc bật/tắt Secure Boot trong firmware.

MBR/GPT mô tả bảng phân vùng; UEFI/Legacy mô tả đường khởi động; Secure Boot xác thực mã EFI. Một USB MBR vẫn có thể khởi động UEFI nếu firmware hỗ trợ và có phân vùng/tệp EFI phù hợp. Đổi GPT sang MBR không tự bật hoặc tắt Secure Boot.

Để so sánh trên iMac 2015, giữ nguyên USB/cổng, bản build và Secure Boot Support, chỉ thay GPT/MBR trong hai lượt cài mới. Sau đó mới so sánh bộ nạp với Secure Boot Support bật/tắt. **Update không chuyển bảng phân vùng đang có từ GPT sang MBR hoặc ngược lại.** Cài mới sẽ xóa dữ liệu USB; cần sao lưu trước. Chưa ghi nhận kết quả thử MBR của iMac trong [báo cáo phần cứng](DOC/ket-qua-thu-phan-cung.md).

Nguồn: [Apple: các máy có T2](https://support.apple.com/en-us/103265), [Apple: Startup Security Utility trên Mac T2](https://support.apple.com/en-gb/102522), [UEFI: nhận diện phân vùng](https://uefi.org/specs/UEFI/2.10/13_Protocols_Media_Access.html#partition-discovery). Hành vi nút Secure Boot Support được đối chiếu trực tiếp với `VentoyProcSecureBoot` trong mã nguồn bộ cài Windows.

Hỗ trợ: Telegram @phucduckhanh — https://t.me/phucduckhanh.


