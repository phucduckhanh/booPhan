# Thu log trước EFI và đối chứng hai iMac

## Trạng thái ngày 03/12/2026

Với 1.0.1, người dùng xác nhận **máy iMac trước đây không nhận USB vẫn không hiện USB trong Option**. Không suy ra cả hai máy đều không nhận, hoặc máy còn lại đã chạy Normal bằng 1.0.1. Cùng một USB/cùng bản/cấu hình từng chỉ hiện trên một trong hai iMac Late 2015. USB phụ Probe không hiện trên cả hai.

Khi firmware chưa gọi được `BOOTX64.EFI`, mã booPhan chưa chạy nên không thể trông chờ `booPhan-BootLog.txt` ghi lại lý do Startup Manager bỏ qua USB. Cần thu thông tin trong macOS trước; sau khi đã chạy được một EFI trung gian, mới dùng log của EFI đó để theo dõi chuyển tiếp.

## Bước nhanh nhất: chạy bộ thu log, không tạo lại USB

Gói `booPhan-Mac-Diagnostics-v1.zip` có công cụ universal Intel/Apple silicon, không cần Python hay cài Xcode trên máy dùng để thu log.

1. Giải nén trên ổ Mac, cắm USB booPhan. Nếu có USB khởi động khác đã hiện trên chính máy đó, cắm thêm để đối chiếu trong cùng lượt.
2. Bấm đúp `Thu-log-booPhan.command`, nhập nhãn máy A hoặc B. Nhập mật khẩu quản trị khi được yêu cầu để **đọc** GPT/FAT/EFI trực tiếp. Không phải nhập lệnh Terminal thủ công.
3. Công cụ tạo ZIP trong `Reports`. Chạy lại cùng gói trên iMac còn lại, giữ nguyên USB, gửi hai ZIP để so sánh.

Chỉ đọc Model Identifier/firmware/SMC/macOS, topology USB, thông tin ổ USB ngoài, GPT chính/dự phòng và CRC, vị trí GPT dự phòng so với **cuối ổ thật**, loại ESP/attribute, FAT và hai bản FAT, file EFI/PE/kiến trúc/SHA-256, boot log và metadata icon của volume đã mount. Đọc cả USB MBR/FAT khi không có GPT. Không sửa bảng phân vùng, không mount/unmount volume, không repair, không đổi NVRAM/SIP/Startup Disk, không tự gửi dữ liệu. Không lấy serial máy hoặc Hardware UUID; tên volume và tên thiết bị USB vẫn có trong báo cáo để người dùng xem trước khi gửi.

Không thấy lỗi trong báo cáo chỉ chứng minh các kiểm tra đã đọc đạt yêu cầu; không chứng minh firmware sẽ hiện USB. USB cài macOS dạng HFS+/APFS hoặc USB Legacy có đường boot khác, nên không mặc định thiếu `BOOTX64.EFI` trên ESP là lỗi của các USB đó.

## Điểm cần kiểm tra lại của ảnh USB phụ cũ

Ảnh cũ có 528.384 sector 512 byte (258 MiB); GPT dự phòng ở LBA 528.383. Nếu ghi nguyên ảnh lên USB 8.019.509.248 byte và công cụ ghi không dời GPT, cuối thiết bị là LBA 15.663.103. UEFI yêu cầu GPT dự phòng ở LBA cuối thiết bị. Kiểm tra CRC theo **kích thước tệp ảnh** trước đây chưa kiểm chứng bố cục sau khi ghi lên **USB thật**.

Công cụ đã tái hiện và báo `GPT_BACKUP_NOT_AT_PHYSICAL_END` bằng ảnh cũ với dung lượng thiết bị mô phỏng 8 GB. Đây là điều kiện cần loại trừ, **chưa phải bằng chứng đó là nguyên nhân iMac không nhận**; cần đọc lại USB phụ thật, kể cả trường hợp phần mềm ghi ảnh đã tự sửa GPT. Không tiếp tục hướng dẫn giữ nguyên ảnh cũ như một đối chứng đã hợp lệ trên mọi dung lượng USB.

Nguồn: [UEFI, GUID Partition Table — vị trí GPT dự phòng](https://uefi.org/specs/UEFI/2.10/05_GUID_Partition_Table_Format.html).

## Bước tùy chọn: tạo lại USB phụ bằng macOS

Chỉ làm nếu cần tiếp tục đối chứng sau khi đọc báo cáo. `Tao-USB-Test.command` **xóa toàn bộ USB phụ được chọn**, hiện model/dung lượng và yêu cầu đúng YES (mọi kiểu hoa/thường) một lần. Nên rút USB booPhan gốc và các ổ USB khác khi tạo. Script không chấp nhận ổ trong, kiểm tra lại danh tính ổ trước khi xóa; không ghi IMG dung lượng cố định.

Script dùng `diskutil eraseDisk FAT32 BPTEST GPT` trên đúng USB đã chọn, chép rEFInd x64 0.14.2 vào ESP đầu ổ, cấu hình menu thủ công chuyển tiếp về `booPhan`/`EFI/BOOT/BOOTX64.EFI`, đọc lại GPT ở cuối ổ thật, hai bảng FAT và hash EFI. Chưa thực thi thao tác tạo USB trên thiết bị thật trong môi trường phát triển; cần kiểm tra kết quả trên iMac.

Cấu hình có `log_level 2`, log UTF-16 `EFI/BOOT/refind.log`; bộ thu log đọc trực tiếp phần cuối của boot log và refind.log từ ESP, kể cả ESP chưa mount. Nếu volume đã mount, công cụ còn lưu một bản refind.log tối đa 2 MiB. `use_nvram false` ưu tiên lưu biến rEFInd trên USB; theo tài liệu upstream, rEFInd có thể quay về NVRAM nếu các nơi lưu trên đĩa đều không ghi được. Công cụ tạo không cài rEFInd vào ổ trong, không gọi `bless --setBoot`.

Nguồn: [rEFInd — log_level và use_nvram](https://www.rodsbooks.com/refind/configfile.html); tài liệu chính thức đi kèm gói binary 0.14.2 đã được đọc và đối chiếu với gói nguồn.

| Kết quả | Hướng điều tra |
|---|---|
| macOS không thấy USB | Cổng, hub/adapter, controller hoặc thiết bị; chưa tới EFI. |
| macOS thấy USB, GPT/CRC/FAT/PE sai | Sửa đúng lỗi được log; chưa đổi firmware/NVRAM để che lỗi ảnh. |
| GPT/FAT/EFI đạt, Option vẫn không hiện | So firmware, Model Identifier, topology/cổng, loại đường boot của USB đối chứng. Không kết luận FAT16 chắc chắn là nguyên nhân. |
| USB phụ mới hiện rEFInd nhưng không tìm thấy volume booPhan | Thu refind.log để xem firmware có công bố filesystem ESP của USB gốc hay không. |
| rEFInd gọi được booPhan | Tách lỗi tự phát hiện USB khỏi khả năng chạy bộ nạp. Sau đó mới thử Normal và thu boot log của booPhan. |

Nguồn về Option/Startup Manager: [Apple — phím khởi động Mac Intel](https://support.apple.com/102603). Không áp dụng Startup Security Utility/T2 cho iMac Late 2015.

## Kiểm chứng công cụ

Các bài kiểm tra dùng ảnh thường có GPT/FAT/EFI đã biết: CRC chính/dự phòng, EFI x64/hash, mô phỏng ảnh nhỏ ghi lên USB lớn, phát hiện bảng GPT hỏng và bảo đảm hash toàn bộ đầu vào không đổi. Binary được build cho x86_64 và arm64, ký ad-hoc; không có chứng thư Developer ID/notarization. Các kiểm tra này không thay thế chạy bộ thu log trên hai iMac thật.
