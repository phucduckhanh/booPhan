# booPhan

**booPhan** là dự án mã nguồn mở hướng tới tạo USB khởi động nhiều bộ cài và công cụ cứu hộ. Giao diện, hướng dẫn và thông báo do dự án biên soạn được ưu tiên sử dụng tiếng Việt.

Phiên bản khởi đầu của dự án: **1.0.0**. Đây là mốc bắt đầu kiểm tra trên các nhóm máy; số phiên bản không đồng nghĩa với việc đã xác nhận tương thích toàn bộ phần cứng.

Kho mã nguồn: https://github.com/phucduckhanh/booPhan  
Hỗ trợ: Telegram @phucduckhanh — https://t.me/phucduckhanh

## Bản build Windows

Sau mỗi lần cập nhật nhánh `master`, GitHub Actions tạo bộ cài chạy trực tiếp một tệp: `booPhan-1.0.0-Windows.exe`. Tải artifact `booPhan-windows` trong trang chạy workflow; artifact trung gian chỉ dùng nội bộ cho bước đóng gói.

## Tương thích khởi động

Các yêu cầu cho bản tiếp theo — nhập YES không phân biệt hoa/thường, một lần xác nhận xóa, mặc định đa máy, bản quyền/logo và liên hệ đầy đủ — được ghi tại [Kế hoạch bản tiếp theo](DOC/yeu-cau-ban-tiep-theo.md). Đây là ghi chú phát triển, chưa phải tính năng đã triển khai.

Phương án GPT, UEFI x64, Secure Boot và các giới hạn đã rà soát được ghi tại [Tài liệu tương thích khởi động UEFI](DOC/tuong-thich-khoi-dong-uefi.md).

### Kết quả thử trên máy thật

Ghi nhận ngày **02/12/2026** theo báo cáo của người dùng:

| Máy | Kết quả |
|---|---|
| **HP Pro SFF 400 G9 Desktop PC** | Đã dùng ổn trong lượt thử của người dùng; chưa ghi nhận đầy đủ bản build, firmware và ISO. |
| **iMac Late 2015 (Intel)** | USB **không hiện trong menu chọn ổ khởi động khi giữ Option (⌥)**; chưa vào được booPhan. Đang điều tra, chưa xác nhận khắc phục trên máy thật. |

Chi tiết bằng chứng, thông tin còn thiếu và cách khoanh vùng nằm trong [Kết quả thử phần cứng](DOC/ket-qua-thu-phan-cung.md). Không suy rộng kết quả HP cho mọi máy HP hoặc mọi ISO.

Lượt thử bổ sung trên iMac: hệ điều hành vẫn nhận USB; GPT, MBR và bỏ Secure Boot Support đều chưa làm USB hiện trong menu Option. Xem [kiểm tra ảnh boot và lỗi bản ghi FAT đã tái hiện](DOC/kiem-tra-anh-boot-imac.md); chưa xác nhận khắc phục trên iMac thật.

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
