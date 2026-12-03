# Kết quả thử booPhan trên phần cứng

> **Thử 1.0.1 ngày 03/12/2026:** người dùng xác nhận máy iMac trước đây không hiện USB vẫn không hiện. Chưa có xác nhận thử lại 1.0.1 ở máy còn lại. Chuyển sang [thu log trước EFI và đối chứng GPT trên ổ thật](thu-log-va-doi-chung-imac.md), không coi bản 1.0.1 đã sửa xong nhận diện USB.

> **Đối chứng bổ sung 03/12/2026:** hai iMac Late 2015 thử đúng cùng một USB booPhan, giữ nguyên phiên bản và cấu hình: một máy hiện trong Option, một máy không hiện. USB phụ EFI Probe không hiện trên cả hai máy. Chưa có Model Identifier/Boot ROM riêng của hai máy; không suy rộng thành mọi iMac Late 2015 đã boot được. Lỗi nhận diện USB và lỗi Normal sau khi vào menu được theo dõi riêng.

> **Cập nhật cuối 02/12/2026:** người dùng xác nhận USB booPhan gốc đã hiện EFI Boot trên iMac Late 2015 và vào thẳng menu booPhan, không qua rEFInd. USB phụ ghi ảnh EFI Probe không hiện. Với cùng `Socola's Boot.ISO`, Normal treo khi màn hình vẫn ở menu; WIMBOOT vào được môi trường boot. Cùng ISO chạy Normal trên HP Pro SFF 400 G9. Đây là lỗi ở đường Normal sau khi đã vào menu; không còn được mô tả là USB gốc hoàn toàn không được firmware nhận. Kết quả cũ bên dưới là lịch sử, không phải trạng thái hiện tại.

> **Bản 1.0.1 đang triển khai/build:** giữ Normal mặc định; sửa căn chỉnh và báo lỗi đọc UEFI, dùng driver ISO/UDF đi kèm trên firmware Apple cho Windows Normal, giới hạn việc xả phím; đưa lại một hộp YES không phân biệt hoa/thường, logo riêng hai phân vùng và đường dẫn ESP `booPhan`. Chưa xác nhận Normal đã chạy thành công trên iMac thật với bản mới. Không dùng kết quả kiểm tra mã/ảnh đĩa để thay thế phép thử đó.


Tài liệu ghi nhận kết quả thực tế do người dùng báo lại. Một kết quả thành công chỉ áp dụng cho máy và lượt thử đó; không suy rộng thành hỗ trợ mọi máy cùng hãng hoặc mọi ISO.

## Báo cáo ngày 02/12/2026

| Máy | Kết quả do người dùng báo | Giai đoạn lỗi / bằng chứng | Thông tin còn thiếu |
|---|---|---|---|
| **HP Pro SFF 400 G9 Desktop PC** | **Cùng Socola's Boot.ISO chạy Normal** | Người dùng xác nhận Normal trên HP, WIMBOOT không phải điều kiện bắt buộc. | Cần thử hồi quy bản 1.0.1, ghi firmware và trạng thái Secure Boot. |
| **iMac Late 2015 — máy A (chưa có Model Identifier/Boot ROM)** | **Cùng USB booPhan hiện trong Option, vào thẳng menu; Normal treo, WIMBOOT chạy** | Người dùng xác nhận cùng USB, cùng bản/cấu hình với máy B. USB phụ Probe không hiện. | Thử lại 1.0.1, ghi firmware và kết quả Normal. |
| **iMac Late 2015 — máy B (chưa có Model Identifier/Boot ROM)** | **Cùng USB booPhan không hiện trong Option** | Đối chứng chỉ đổi máy; USB phụ Probe cũng không hiện. | Chưa tới bước Normal; cần kiểm thử nhận diện riêng trên bản mới. |
| **Máy Mac khác, Terminal `Socolas-MacBook-Air-3`, chưa xác định model/chip** | **FAT sau Update kiểm tra thành công; đọc được EFI khi dùng sudo** | USB ngoài 8,0 GB, GPT; `disk4s2` loại EFI, FAT16 32 MiB. Từng báo LFN mã 206; sau repair và sau Update đều mã 0. `sudo diskutil mount readOnly` thành công; `BOOTX64.EFI` là PE32+ x86-64, 1.045.176 byte, hash khớp shim nguồn. | Không dùng kết quả đọc USB này làm bằng chứng boot trên iMac 2015. |

Nguồn: báo cáo trực tiếp, các ảnh và kết quả Terminal người dùng cung cấp ngày 02/12/2026. Không công bố ảnh tem gốc vì có số sê-ri máy. Chưa xác nhận HP dùng cùng USB; đã xác nhận hai iMac dùng cùng một USB, cùng phiên bản/cấu hình.

**Lịch sử trước đối chứng hai máy:** hotfix `2ae24b1` từng không hiện USB trên máy iMac được thử lúc đó. Bản sửa FAT/ESP không đủ để tuyên bố đã giải quyết trường hợp này. Việc HP chạy được không chứng minh cấu trúc USB được firmware iMac nhận diện. Ở máy B chưa tới bước chọn ISO; máy A có lỗi Normal riêng, theo đối chứng mới nhất.

### Thông tin bổ sung từ lượt thử của người dùng

- USB vẫn được nhận khi đã vào hệ điều hành.
- Đã thử GPT, MBR và bỏ Secure Boot Support; USB vẫn không hiện trong Startup Manager của iMac.
- Lượt đọc USB đầu sau Update `2ae24b1`: FAT mã **0** (858 tệp), EFI gắn bằng sudo thành công; `BOOTX64.EFI` x64, hash `1ff3f223c2fcf5b11615d042fcb5674c4651bbbc8505b5b2987d60da0cb65d1a`, khớp shim nguồn khi Secure Boot Support bật.
- Lượt tiếp theo: đã tắt Secure Boot Support và Update cùng bản `2ae24b1`; `BOOTX64.EFI` **1.929.216 byte**, hash **`d680eb30e18089416ce516407b3cdfbfe12675643b461caf62aa7c1e2d7b6b11`**, khớp GRUB trực tiếp. `verifyDisk` báo **`The partition map appears to be OK`**. USB vẫn không hiện trên iMac, trong khi USB khởi động khác vẫn hiện.
- Đối chứng USB thứ hai: sau hướng dẫn cài cùng `2ae24b1`, GPT, Secure Boot Support tắt và thử cùng cổng, người dùng báo vẫn không hiện. Chưa có metadata/model/dung lượng riêng của USB thứ hai. Đã chuẩn bị [ảnh chẩn đoán EFI với bố cục khác](thu-efi-doc-lap-imac.md), chưa có kết quả boot trên iMac.
- Ảnh Terminal bổ sung từ **một máy Mac khác** xác nhận USB đang dùng GPT và phân vùng boot đã là ESP. Lỗi gán Basic Data cho phân vùng boot không giải thích được riêng cấu trúc trong ảnh này. `Microsoft Basic Data` ở phân vùng 1 là loại vùng dữ liệu bình thường; ảnh chưa cho biết hệ thống tệp của vùng đó.
- Kết quả trước hotfix: `diskutil info` xác nhận phân vùng boot FAT16, 32 MiB, 65.536 sector 512 byte. `diskutil verifyVolume` trên USB thật báo lỗi LFN tại `/tool`, `/EFI/BOOT/fbx64.efi`, `/EFI/BOOT/BOOTAA64.EFI`, mã kiểm tra 206 và lỗi Disk Utility -69845. Các lỗi này khớp lỗi đã tái hiện trong bước bỏ Secure Boot Support. Không coi kết quả kiểm tra cũ là trạng thái USB sau Update.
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
