# booPhan

**booPhan** là dự án mã nguồn mở hướng tới tạo USB khởi động nhiều bộ cài và công cụ cứu hộ. Giao diện, hướng dẫn và thông báo do dự án biên soạn được ưu tiên sử dụng tiếng Việt.

Dự án đang **dần hoàn thiện bản đầu tiên**, giữ nền mã nguồn `1.0.0`. Các tên 1.0.0 cũ, 1.0.1 và Normal test 1 là mốc thử nghiệm để đối chiếu, chưa phải chuỗi bản ổn định đã nghiệm thu. Các bản cũ có thể được bỏ khi không còn cần, sau khi đã lưu nguồn, kết quả nghiên cứu và bằng chứng cần thiết. Xem [trạng thái phát triển và cách tiếp tục](DOC/trang-thai-phat-trien.md).

Kho mã nguồn: https://github.com/phucduckhanh/booPhan  
Hỗ trợ: Telegram @phucduckhanh — https://t.me/phucduckhanh

## Bản build Windows

Bản sửa lõi mới nhất: [iMac Normal core test 2](https://github.com/phucduckhanh/booPhan/releases/tag/imac-core-test2-3f46034), EXE `booPhan-1.0.0-imac-core-test2-3f46034-Windows.exe`. Chỉ thay ứng dụng EFI Normal x64 để bỏ constructor debug trước hàm chính và thêm mốc entry không cấp phát. Build, FAT, hash và OVMF đã qua; **đã vào ISO bằng Normal trên iMac16,1/EFI 1.10 theo lượt thử mới, nhưng tốc độ chậm còn đang điều tra**. [Hướng dẫn triển khai](DOC/huong-dan-trien-khai-imac.md): dùng Update, giữ ISO và cấu hình Secure Boot Support OFF đang đối chứng. Hình thức/checklist khác hoãn đến khi giải quyết Normal. Gói Normal test 1 được giữ làm đối chứng. Nguồn hiện tại ở nhánh `test-1.0.0-imac-normal`.

Bộ thu log macOS hiện tại: [gói chẩn đoán v2](https://github.com/phucduckhanh/booPhan/releases/tag/diagnostics-macos-v2). Gói này chỉ đọc USB để lấy GPT/FAT, hash EFI và boot log nếu có; không phải bộ cài USB. Giải nén, chạy `Thu-log-booPhan.command`, lấy ZIP trong `Reports`. [Mã nguồn và giới hạn](tools/macos-diagnostics/README.md).

## Tương thích khởi động

Phương án GPT, UEFI x64, Secure Boot và các giới hạn đã rà soát được ghi tại [Tài liệu tương thích khởi động UEFI](DOC/tuong-thich-khoi-dong-uefi.md).

### Kết quả thử trên máy thật

Ghi nhận đến **03/12/2026** theo báo cáo và kết quả đọc USB của người dùng:

| Máy | Kết quả |
|---|---|
| **HP Pro SFF 400 G9 Desktop PC** | Người dùng đã chạy Normal với cùng ISO Socola; tiếp tục giữ làm đối chứng khi hoàn thiện. |
| **iMac Late 2015 (Intel)** | Cổng USB hỏng đã được xác định; dùng cổng tốt đã vào menu. Icon Option và bố cục menu booPhan được duyệt. Normal vẫn treo tại `G30 StartImage`, sau `LoadImage: 0x0`; WIMBOOT đã chạy ở lượt trước. |

Chi tiết bằng chứng, thông tin còn thiếu và cách khoanh vùng nằm trong [Kết quả thử phần cứng](DOC/ket-qua-thu-phan-cung.md). Không suy rộng kết quả HP cho mọi máy HP hoặc mọi ISO.

Báo cáo thu log v2 đã đọc đúng USB: GPT chính/dự phòng hợp lệ, hai bảng FAT khớp, ba hash bộ nạp/ứng dụng EFI khớp Normal test 1. Không có file boot log. [Điều tra Normal và bước tiếp theo](DOC/normal-imac-1.0.0-test.md) phân biệt bằng chứng máy thật, kiểm thử máy ảo và giả thuyết chưa xác nhận.

Toàn bộ yêu cầu còn lại — logo EXE, footer/liên hệ `@phucduckhanh`, thông tin theme, hai icon volume trên Windows/macOS, hộp YES và mặc định đa máy — nằm trong [checklist hoàn thiện](DOC/yeu-cau-ban-tiep-theo.md). Giữ bố cục/icon đã duyệt; chỉ đánh dấu hoàn tất khi đúng phạm vi đã kiểm chứng.

## Cấu hình ổ đĩa

| Phân vùng | Nhãn | Định dạng mặc định | Nội dung |
|---|---|---|---|
| Phân vùng dữ liệu | `ファン` | NTFS | Tệp ISO và dữ liệu người dùng |
| Phân vùng khởi động | `booPhan` | FAT | Tệp khởi động và nhật ký |

Bộ cài Linux cần có lệnh `mkfs.ntfs` để tạo phân vùng dữ liệu NTFS. Nếu thiếu công cụ này, quá trình cài đặt sẽ dừng và báo lỗi. Phân vùng khởi động vẫn dùng tên kỹ thuật trong bảng GPT để tương thích với quy trình nhận diện hiện có; nhãn volume hiển thị là `booPhan`.

Mã nguồn bộ cài chọn GPT cho lượt cài mới; người dùng vẫn có thể chọn MBR để dùng với máy Legacy/CSM cũ. Cấu hình MBR đã lưu từ trước vẫn được giữ. GPT là mặc định hướng tới iMac Intel và máy UEFI hiện đại; khả năng Legacy trên từng máy cần được kiểm tra riêng.

## Nhật ký khởi động

Bộ nạp ghi nối tiếp các sự kiện UEFI vào `booPhan-BootLog.txt` ở thư mục gốc phân vùng khởi động: hãng/model máy từ SMBIOS (nếu có), phiên bản và kiến trúc UEFI, trạng thái Secure Boot, tham số ISO, quá trình tìm đĩa, từng EFI được thử và thời điểm bàn giao. Không ghi số sê-ri máy. Mỗi dòng có thời gian, mã trạng thái và tên giai đoạn; tệp được flush sau từng sự kiện. Hướng dẫn đọc log và giới hạn các giai đoạn được bao phủ nằm trong [Thiết kế phân vùng và nhật ký khởi động](DOC/Thiet_ke_phan_vung_va_nhat_ky_khoi_dong.md).

Log bắt đầu khi ứng dụng EFI booPhan chạy. Nếu lỗi xảy ra trước đó ở firmware, GRUB hoặc menu chọn ISO thì có thể chưa tạo được tệp. Dòng cuối `ban_giao_efi_bat_dau` cho biết quyền điều khiển đã được bàn giao; lỗi xảy ra bên trong hệ điều hành sau đó thường không thể được bộ nạp ghi nhận.

Phân vùng khởi động dùng loại EFI System Partition trên GPT, thuộc tính không tự cấp ký tự ổ đĩa và mã EFI `0xEF` trên MBR để Windows và macOS không tự hiện nó như một ổ dữ liệu. Có thể chủ động gắn phân vùng để đọc tệp nhật ký; khi volume đang bị ẩn/chưa gắn, icon volume cũng không hiển thị. Cần chọn đúng USB và phân vùng FAT trước khi gắn. Không định dạng hoặc xóa phân vùng này.

## Biểu tượng phân vùng boot

Bộ cài nhúng các biểu tượng từ `ICON/VolumeRoot` vào phân vùng FAT `booPhan`: `autorun.inf` và `booPhan.ico` cho Windows, `.VolumeIcon.icns` cho Finder cùng ảnh PNG nguồn. Phân vùng khởi động được ẩn mặc định nên biểu tượng chỉ hiện sau khi người dùng chủ động gắn phân vùng.

Windows có thể không áp dụng biểu tượng AutoRun trên ổ tháo rời nếu chính sách bảo mật hoặc thiết lập hệ thống tắt tính năng đó. macOS thường gắn NTFS ở chế độ chỉ đọc; để Finder lưu metadata biểu tượng tùy chỉnh cần quyền ghi NTFS.

## Lưu ý sử dụng

- Cài đặt sẽ xóa dữ liệu trên thiết bị được chọn. Sao lưu trước và kiểm tra kỹ đúng ổ đĩa.
- Không coi mọi tệp ISO là tương thích với mọi máy. Khả năng khởi động phụ thuộc cấu trúc ảnh, firmware, kiến trúc và chế độ Secure Boot.
- Bộ cài macOS cần được tạo theo hướng dẫn và công cụ chính thức của Apple; không mặc nhiên có thể khởi động chỉ bằng cách chép một tệp ISO.
- Các thay đổi của nhánh booPhan cần được biên dịch và kiểm tra trên thiết bị thật trước khi dùng làm USB cứu hộ quan trọng. Bản mã nguồn này chưa phải gói phát hành đã xác nhận tương thích.

## Nguồn gốc và tên kỹ thuật

booPhan được phát triển dựa trên mã nguồn mở [Ventoy](https://github.com/ventoy/Ventoy) của tác giả longpanda, phát hành theo GPL-3.0-or-later. Các thông báo bản quyền gốc trong mã nguồn được giữ nguyên theo yêu cầu của giấy phép.

Một số tên kỹ thuật vẫn giữ nguyên để bộ nạp, plugin và USB đã cài trước đó tiếp tục hoạt động: thư mục `ventoy/` và tệp `ventoy.json` trên phân vùng dữ liệu, tên phân vùng GPT `Ventoy`/`VTOYEFI`, tên hàm, biến môi trường và tên tệp nội bộ trong mã nguồn. Đây không phải giao diện người dùng nên không đổi tên.

## Giấy phép

Dự án sử dụng giấy phép GPL-3.0-or-later. Giữ nguyên các thông báo bản quyền và điều khoản giấy phép trong mã nguồn, thư viện, bộ nạp và công cụ đi kèm.
