# Phép thử EFI độc lập cho iMac Late 2015

> **Đối chứng bổ sung 03/12/2026:** hai iMac Late 2015 thử đúng cùng một USB booPhan, giữ nguyên phiên bản và cấu hình: một máy hiện trong Option, một máy không hiện. USB phụ EFI Probe không hiện trên cả hai máy. Chưa có Model Identifier/Boot ROM riêng của hai máy; không suy rộng thành mọi iMac Late 2015 đã boot được. Lỗi nhận diện USB và lỗi Normal sau khi vào menu được theo dõi riêng.

> **Cập nhật cuối 02/12/2026:** người dùng xác nhận USB booPhan gốc đã hiện EFI Boot trên iMac Late 2015 và vào thẳng menu booPhan, không qua rEFInd. USB phụ ghi ảnh EFI Probe không hiện. Với cùng `Socola's Boot.ISO`, Normal treo khi màn hình vẫn ở menu; WIMBOOT vào được môi trường boot. Cùng ISO chạy Normal trên HP Pro SFF 400 G9. Đây là lỗi ở đường Normal sau khi đã vào menu; không còn được mô tả là USB gốc hoàn toàn không được firmware nhận. Kết quả cũ bên dưới là lịch sử, không phải trạng thái hiện tại.

> **Bản 1.0.1 đang triển khai/build:** giữ Normal mặc định; sửa căn chỉnh và báo lỗi đọc UEFI, dùng driver ISO/UDF đi kèm trên firmware Apple cho Windows Normal, giới hạn việc xả phím; đưa lại một hộp YES không phân biệt hoa/thường, logo riêng hai phân vùng và đường dẫn ESP `booPhan`. Chưa xác nhận Normal đã chạy thành công trên iMac thật với bản mới. Không dùng kết quả kiểm tra mã/ảnh đĩa để thay thế phép thử đó.


Ngày chuẩn bị: 02/12/2026. **Ảnh USB chẩn đoán độc lập; đã thử và USB phụ không hiện trên iMac theo báo cáo người dùng.** Không đưa rEFInd/FAT32 Probe vào sản phẩm như một giải pháp đã thành công.

## Vì sao cần phép thử khác

Người dùng báo USB gốc và USB thứ hai cài cùng `2ae24b1`/GPT/GRUB trực tiếp đều không hiện trong menu Option, trong khi USB khởi động khác vẫn hiện. USB gốc có kết quả kiểm tra FAT mã 0, bảng phân vùng hợp lệ và GRUB trực tiếp đúng hash. Xem [lịch sử và phạm vi bằng chứng](kiem-tra-anh-boot-imac.md).

Ảnh mới dùng ESP ở đầu ổ, FAT32 256 MiB, GPT attribute 0 và rEFInd x64 0.14.2. rEFInd có một mục thủ công trỏ đến volume `booPhan`, đường dẫn `EFI/BOOT/BOOTX64.EFI` trên USB gốc. Cấu hình `scanfor manual`, `use_nvram false`, không có bộ cài rEFInd vào ổ trong. Phép thử thay đồng thời nhiều yếu tố; không đủ để kết luận riêng FAT16 là nguyên nhân nếu ảnh mới hiện.

## Tệp đã chuẩn bị trong chat

| Tệp | Kích thước / SHA-256 |
|---|---|
| `booPhan-iMac-EFI-Probe.zip` | 9.521.060 byte; `9c08bb9ec16fb8c055c474bfb5a9b2e0637c79e3dc1676754c24a0eff83a925b` |
| `booPhan-iMac-EFI-Probe-FAT32.img` trong ZIP | 270.532.608 byte (258 MiB); `3c481bd2ff269caa3e8cb50b7672b9470b720fb025f5dec56a6aa591ea904831` |
| `BOOTX64.EFI` trong ảnh | rEFInd nguyên bản, 278.328 byte; `eac079520d3d263b652dcc5330182ccaf42a1d47b5540dbfc545f3eb145a7e74` |

ZIP có hướng dẫn, script tạo ảnh chỉ ghi tệp thường, gói rEFInd binary gốc, mã nguồn 0.14.2, giấy phép, manifest và kết quả kiểm tra. Binary và source đã đối chiếu SHA-256 với các trang tải chính thức: [binary](https://sourceforge.net/projects/refind/files/0.14.2/refind-bin-0.14.2.zip/download), [source](https://sourceforge.net/projects/refind/files/0.14.2/refind-src-0.14.2.tar.gz/download).

## Đã kiểm tra trên ảnh

- GPT chính/dự phòng: CRC header/table, vị trí, loại ESP và attribute.
- FAT32: hai bản FAT khớp từng byte, `fsck_msdos -n` thành công.
- Dùng mã C của thư viện FAT để đọc lại EFI và `refind.conf` từ ảnh cuối, khớp byte/hash nguồn; kiểm tra cả tên dài của cấu hình.
- ZIP CRC và hash ảnh sau giải nén khớp manifest.
- Chưa kiểm tra boot trên iMac hoặc máy ảo UEFI. Không mở hay ghi ổ vật lý khi tạo/kiểm tra ảnh.

## Cách đối chứng và đọc kết quả

Giải nén ZIP, dùng [balenaEtcher](https://etcher.balena.io/) ghi IMG vào **USB phụ dùng để thử**; thao tác ghi ảnh xóa cấu trúc/dữ liệu trên USB được chọn. Giữ USB booPhan gốc làm đích chuyển tiếp, không chép IMG vào thư mục ISO và không dùng Update để ghi ảnh này.

Cắm cả hai USB trực tiếp vào iMac, mở Option, tìm EFI Boot mới. Nếu rEFInd hiện, chọn `booPhan - original USB`:

| Kết quả trên iMac | Ý nghĩa và bước tiếp theo |
|---|---|
| Ảnh chẩn đoán cũng không hiện | Chưa có cấu hình EFI độc lập được firmware nhận trên USB thử; ghi model USB/cổng/firmware và đối chiếu với bộ cài khác đã hiện. Không kết luận FAT16 là nguyên nhân. |
| rEFInd hiện nhưng không có mục booPhan hoặc chuyển tiếp lỗi | Firmware đã khởi chạy bộ quản lý EFI từ bố cục mới; lấy nguyên thông báo lỗi, kiểm tra việc rEFInd đọc volume/đường dẫn trên USB gốc. |
| Chuyển tiếp vào menu booPhan gốc | Có bằng chứng bộ nạp gốc chạy được khi được gọi qua bộ quản lý EFI khác; tập trung hướng tương thích vào phát hiện/khởi chạy ban đầu. Vẫn cần kiểm thử cấu hình một USB và từng ISO trước phát hành. |

**Đính chính 03/12/2026:** ảnh chỉ được kiểm tra GPT theo kích thước tệp 258 MiB; chưa xác nhận GPT dự phòng sau khi ghi lên USB lớn hơn. Không dùng kết quả này để coi USB phụ thật là đối chứng hợp lệ. Trước khi thử lại, dùng [bộ thu log và cách tạo USB theo dung lượng thật](thu-log-va-doi-chung-imac.md). Không tự repair/format USB gốc để lấy log.

Không đánh dấu iMac đã tương thích trước khi có kết quả thật. Nếu bố cục mới phù hợp, việc tích hợp vào sản phẩm vẫn phải xử lý các giả định cố định về vị trí/dung lượng ESP, bộ nạp, đóng gói, Windows/Linux và Update USB cũ; không thay ngay ESP 32 MiB đang dùng.
