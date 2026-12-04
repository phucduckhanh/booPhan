> Hồ sơ lịch sử trước lần hoàn thiện 1.0.0. Trạng thái hiện hành: [checklist](../CHECKLIST.md), [triển khai](../DEPLOY.md), [kết luận nghiên cứu](../RESEARCH.md). Các câu hoãn triển khai/treo Normal bên dưới chỉ mô tả thời điểm ghi nhận.

> **Đính chính 03/12/2026:** iMac không hiện USB được người dùng xác nhận bị lỗi cổng USB. Cổng hoạt động đã vào được menu; Normal vẫn treo tại lượt thử trong IMG_3149.HEIC. Giữ nguyên 1.0.1, chuyển điều tra về [nền 1.0.0 và mốc bàn giao EFI](normal-imac-1.0.0-test.md). Các mô tả không nhận USB bên dưới là lịch sử.

# Kết quả thử booPhan trên phần cứng

> **04/12/2026, kết quả mới nhất:** core test 2 đã vào ISO theo báo cáo người dùng trên **iMac16,1, EFI Apple 1.10**. Log xác nhận Normal image-chain, đúng hash EFI mới, bàn giao EFI trong ISO sau khoảng một giây tính từ entry booPhan. Người dùng báo khởi động chậm hơn WIMBOOT; log chưa đo phần tải ISO/WinPE sau bàn giao nên chưa xác định nguyên nhân tốc độ. Không có tự chuyển Normal sang WIMBOOT. [Bằng chứng chi tiết](normal-imac-1.0.0-test.md#kết-quả-máy-thật-04122026--đã-vào-iso-normal-chậm).

Tài liệu ghi nhận kết quả thực tế do người dùng báo lại. Một kết quả thành công chỉ áp dụng cho máy và lượt thử đó; không suy rộng thành hỗ trợ mọi máy cùng hãng hoặc mọi ISO.

## Kết quả mới nhất ngày 03/12/2026 — Normal test 1

- Người dùng duyệt icon USB khi giữ Option và hình thức menu booPhan trên iMac thật (`IMG_3154.HEIC`, tiêu đề `booPhan 1.0.0 - Normal test 1`). Giữ nguyên bố cục/logo đã duyệt; các mục thông tin và icon volume trong Windows/macOS vẫn theo checklist, chưa suy rộng thành đạt cả bốn trường hợp.
- Normal vẫn treo. `IMG_3155.HEIC` kết thúc tại `G30 UEFI StartImage begin`, sau `G21 UEFI LoadImage returned: 0x0`; chưa thấy E01 hoặc G31. Đường chuyển console/LoadImage đã qua, chưa chứng minh Windows hoặc phần đọc ISO của ứng dụng EFI đã chạy.
- ISO đọc trực tiếp từ USB khớp bản sao đã kiểm tra: 1.029.810.176 byte, SHA-256 `62c0e3120c2dddcd23dab12544f51f3bb022bb35f40badf4b9fc1b09efb7f39d`. Báo cáo v2 `Mac-20261203-171512` đã đọc USB thật: GPT chính/dự phòng và CRC bảng khớp, FAT16 hai bản khớp; ba hash GRUB x64/IA32 trực tiếp và ứng dụng EFI Normal khớp bản thử. Không có file boot log; chưa kết luận StartImage/khởi tạo/Print là nguyên nhân cụ thể. Xem [phân tích báo cáo và bước tiếp tục](normal-imac-1.0.0-test.md#báo-cáo-v2-mac-20261203-171512-đã-đọc-được-usb-thật).
- WIMBOOT chạy ở lượt trước là kết quả lịch sử, chưa có báo cáo thử lại WIMBOOT trong lượt ảnh này. Normal trên iMac vẫn chưa đạt; giữ nguyên bản 1.0.1 để đối chiếu.

## Báo cáo ngày 02/12/2026

| Máy | Kết quả do người dùng báo | Giai đoạn lỗi / bằng chứng | Thông tin còn thiếu |
|---|---|---|---|
| **HP Pro SFF 400 G9 Desktop PC** | **Đã dùng ổn** | Model được xác định từ ảnh tem máy do người dùng cung cấp. | Phiên bản booPhan/bản build, BIOS/UEFI, GPT/MBR, Secure Boot, USB/cổng, ISO và chế độ boot chưa được ghi nhận. |
| **Apple iMac Late 2015 (Intel)** | **Lỗi: USB không hiện khi giữ Option (⌥)** | Ảnh Startup Manager chỉ hiện `iMac`, `Windows`, `Phục hồi-10.11.6`; chưa có mục USB/`EFI Boot`. Người dùng đã thử GPT, MBR và bỏ Secure Boot Support. Lỗi xảy ra trước khi vào menu booPhan và trước khi chọn ISO. | Kích thước màn hình/mã model, phiên bản firmware, phiên bản booPhan/bản build, công cụ tạo USB và loại USB/cổng chưa được ghi nhận. |
| **Máy Mac khác, chưa xác định model/chip** | **Hệ điều hành nhận USB; FAT có lỗi LFN** | USB ngoài 8,0 GB, GPT; phân vùng 1 `Microsoft Basic Data ファン`; phân vùng 2 `EFI booPhan`, FAT16 32 MiB. `verifyVolume` báo ba lỗi LFN, mã 206. | Chưa có phiên bản/hash bộ cài trên USB. Không dùng kết quả đọc USB này làm bằng chứng boot trên iMac 2015. |

Nguồn: báo cáo trực tiếp, các ảnh và kết quả Terminal người dùng cung cấp ngày 02/12/2026. Không công bố ảnh tem gốc vì có số sê-ri máy. Chưa xác nhận lượt HP/iMac dùng cùng một USB và cùng bản build.

**Trạng thái iMac: đang điều tra, chưa xác nhận đã sửa trên máy thật.** Việc HP chạy được không chứng minh cấu trúc USB được firmware iMac nhận diện. Không xếp trường hợp này vào lỗi Normal/WIMBOOT của ISO vì chưa tới bước chọn ISO.

### Thông tin bổ sung từ lượt thử của người dùng

- USB vẫn được nhận khi đã vào hệ điều hành.
- Đã thử GPT, MBR và bỏ Secure Boot Support; USB vẫn không hiện trong Startup Manager của iMac.
- Chưa có tên/hash bản build, nên chưa xác nhận các lượt thử đã dùng bản vá ESP mới.
- Ảnh Terminal bổ sung từ **một máy Mac khác** xác nhận USB đang dùng GPT và phân vùng boot đã là ESP. Lỗi gán Basic Data cho phân vùng boot không giải thích được riêng cấu trúc trong ảnh này. `Microsoft Basic Data` ở phân vùng 1 là loại vùng dữ liệu bình thường; ảnh chưa cho biết hệ thống tệp của vùng đó.
- `diskutil info` xác nhận phân vùng boot FAT16, 32 MiB, 65.536 sector 512 byte. `diskutil verifyVolume` trên USB thật báo lỗi LFN tại `/tool`, `/EFI/BOOT/fbx64.efi`, `/EFI/BOOT/BOOTAA64.EFI`, mã kiểm tra 206 và lỗi Disk Utility -69845. Các lỗi này khớp lỗi đã tái hiện trong bước bỏ Secure Boot Support. Chưa thử lại USB đã cập nhật bản sửa trên iMac.
- Không tiếp tục coi đổi GPT/MBR hoặc tắt Secure Boot Support là giải pháp đã được xác nhận. [Kết quả kiểm tra ảnh boot và lỗi FAT tái hiện được](kiem-tra-anh-boot-imac.md).

## Khoanh vùng iMac không hiện USB trong Startup Manager

1. Cắm USB trực tiếp vào iMac trước khi bật máy, thử cổng USB khác, giữ Option/Alt để vào Startup Manager. Tên mục có thể là `EFI Boot`, không nhất thiết là `booPhan`.
2. Vào macOS và dùng `diskutil list external physical` để kiểm tra hệ điều hành có nhận thiết bị hay không. Trong Disk Utility, bật hiển thị toàn bộ thiết bị nếu phiên bản macOS có lựa chọn này. Không xóa/định dạng USB để lấy thông tin.
3. Nếu macOS thấy USB nhưng Startup Manager không thấy, kiểm tra bảng GPT, loại phân vùng boot là EFI System Partition, hệ thống tệp FAT và đường dẫn `EFI/BOOT/BOOTX64.EFI` (EFI x64). Phân vùng dữ liệu NTFS không thay thế phân vùng EFI.
4. Với USB đã tạo trước các thay đổi mã nguồn, ghi lại bản build và bảng phân vùng thực tế. Đổi mặc định bộ cài sang GPT chỉ tác động lượt cài mới; cập nhật USB MBR không tự chuyển thành GPT. Không cài lại khi chưa sao lưu dữ liệu.
5. Ghi nhận firmware password nếu máy có cấu hình. iMac Late 2015 không có chip T2; không áp dụng hướng dẫn Startup Security Utility dành riêng cho Mac T2 vào máy này.

`booPhan-BootLog.txt` bắt đầu ở ứng dụng EFI của booPhan, thường sau khi chọn ISO. Nếu firmware chưa nhận USB hoặc chưa chạy bộ nạp, có thể không có log; việc thiếu log không chứng minh USB không được cắm hay ISO bị lỗi.

Phân vùng boot 32 MiB hiện dùng FAT16. UEFI cho phép FAT12/FAT16/FAT32 trên thiết bị tháo rời; không thể kết luận FAT16 là nguyên nhân chỉ từ ảnh Startup Manager. Không ép định dạng FAT32 trên phân vùng 32 MiB hoặc tăng kích thước ESP mà chưa sửa đồng bộ bộ cài, bộ nạp và đường cập nhật USB cũ.

## Thông tin cần ghi cho lượt kiểm tra tiếp theo

Ghi model máy, phiên bản firmware, phiên bản/hash bản build booPhan, hệ điều hành và công cụ tạo USB, GPT/MBR, loại phân vùng EFI, FAT16/FAT32, model/dung lượng USB, cổng/adapter, USB có hiện trong macOS và Startup Manager không. Khi đã vào được menu, bổ sung tên/hash ISO, Normal/WIMBOOT và dòng log cuối. Chỉ đổi trạng thái iMac sang thành công sau khi thử lại trên máy thật.

## Nguồn kỹ thuật

- [Apple: Option/Alt mở Startup Manager trên Mac Intel](https://support.apple.com/102603).
- [Apple: danh sách Mac có chip T2](https://support.apple.com/103265).
- [UEFI 2.10: hệ thống tệp, nhận diện phân vùng và boot thiết bị tháo rời](https://uefi.org/specs/UEFI/2.10/13_Protocols_Media_Access.html#file-system-format).
- [Thiết kế phân vùng và phạm vi nhật ký booPhan](Thiet_ke_phan_vung_va_nhat_ky_khoi_dong.md).
