# Thiết kế phân vùng và nhật ký khởi động

## Cấu hình mục tiêu

| Phân vùng | Nhãn hiển thị | Định dạng | Chức năng |
|---|---|---|---|
| 1 | `ファン` | NTFS | Chứa tệp ISO và dữ liệu |
| 2 | `booPhan` | FAT16/FAT32 theo cấu hình bộ nạp | Phân vùng EFI khởi động và nhật ký; được ẩn khỏi Finder/Windows Explorer khi không chủ động gắn |

Không tạo phân vùng nhật ký riêng. Nhật ký có tên `booPhan-BootLog.txt`, ghi tại thư mục gốc phân vùng FAT khởi động. Tên phân vùng trong bảng GPT vẫn giữ nguyên để bảo đảm tương thích với quy trình nhận diện đĩa hiện tại; nhãn volume là `booPhan`. Phân vùng GPT dùng loại EFI System Partition và thuộc tính không tự cấp ký tự ổ đĩa; phân vùng MBR dùng mã loại EFI `0xEF`. Khi phân vùng bị ẩn/chưa được gắn, biểu tượng volume cũng không hiển thị; người dùng cần chủ động gắn phân vùng để xem tệp hoặc icon.

## Nhật ký khởi động

Tệp `booPhan-BootLog.txt` nằm ngay thư mục gốc phân vùng FAT khởi động. Bộ nạp nối thêm một dòng cho mỗi sự kiện, gồm số thứ tự trong phiên, giờ firmware, mã trạng thái UEFI và tên giai đoạn bằng tiếng Việt không dấu để dễ tìm kiếm. Tệp mới được ghi UTF-16LE có BOM; mỗi dòng được flush ngay sau khi ghi để giữ lại tiến độ gần nhất nếu máy treo. Lỗi ghi log được đưa ra màn hình gỡ lỗi và không chủ ý làm dừng luồng khởi động.

Các nhóm sự kiện được ghi gồm:

- `bat_dau_phien_log`, `ung_dung_efi_bat_dau`, hãng/phiên bản firmware, phiên bản UEFI, kiến trúc EFI và trạng thái Secure Boot.
- Hãng, model và phiên bản máy lấy từ SMBIOS khi firmware cung cấp; không ghi số sê-ri. Thiếu giao thức hoặc bản ghi SMBIOS chỉ tạo một dòng chẩn đoán và không làm dừng khởi động.
- Bắt đầu/kết thúc phân tích tham số chain; đường dẫn ISO, kích thước, loại chain và thông tin phân vùng nhận được.
- Chế độ khởi động memdisk hoặc image-chain; tìm đĩa ISO; cài giao diện Block I/O.
- Từng lượt dò hệ thống tệp, số handle tìm được, hệ thống tệp của ISO, từng đường dẫn EFI được thử và trạng thái trả về.
- `ban_giao_efi_bat_dau` ngay trước khi gọi EFI đã chọn và `efi_tra_quyen_dieu_khien` nếu quyền điều khiển quay lại.
- Lỗi cụ thể và `ung_dung_efi_ket_thuc` khi bộ nạp trả về.

### Cách đọc để khoanh vùng

| Dòng cuối hoặc trạng thái | Hướng kiểm tra ban đầu |
|---|---|
| Không có tệp log | Lỗi có thể xảy ra trước khi ứng dụng EFI của booPhan chạy, hoặc firmware không đọc/ghi được phân vùng FAT. Log này chưa bao phủ firmware, GRUB và menu chọn ISO. |
| `phan_tich_tham_so_chain_ket_thuc` báo lỗi | Tham số bàn giao từ menu hoặc dữ liệu mô tả ISO không hợp lệ/không đọc được. |
| `tim_dia_iso_ket_thuc` báo lỗi | Bộ nạp không tìm được đĩa/phân vùng chứa ISO theo thông tin chain. |
| `thu_tap_tin_efi` có `Not Found` | Có thể bình thường khi thử một đường dẫn EFI không tồn tại; xem các lần thử tiếp theo và `khong_tim_thay_tap_tin_efi`. |
| `khong_tim_thay_tap_tin_efi` | Không tìm thấy đường dẫn EFI khởi động được trong ảnh ISO theo danh sách đang dò. |
| `ban_giao_efi_bat_dau` là dòng cuối | BooPhan đã gọi EFI đích. Nếu máy treo bên trong Windows/WinPE sau mốc này, firmware đã chuyển quyền điều khiển nên booPhan thường không thể ghi thêm mã lỗi. |
| `efi_tra_quyen_dieu_khien` | EFI đích đã trả quyền điều khiển; xem `ma_uefi` để biết trạng thái UEFI được trả về. |
| `ung_dung_efi_ket_thuc` có lỗi | Bộ nạp đã kết thúc với trạng thái UEFI được ghi ở `ma_uefi`. |

Không xem riêng một mã `Not Found` trong bước dò ứng viên là lỗi cuối cùng: bộ nạp có thể đang thử các đường dẫn thay thế. Cần đọc chuỗi sự kiện đến dòng cuối.

Để lấy log, cần chủ động gắn phân vùng FAT `booPhan` trên máy đang đọc USB; phân vùng này được ẩn mặc định nên không tự hiện trong Finder hoặc Windows Explorer. Sao chép log ra ngoài trước khi xóa hoặc định dạng USB. Tệp được nối thêm qua các lần khởi động và chưa có cơ chế tự xoay vòng; nên lưu bản cần phân tích rồi xóa log cũ thủ công nếu tệp tăng quá lớn.

Giới hạn quan trọng: việc ghi bắt đầu khi ứng dụng EFI booPhan được firmware khởi chạy, thường là sau bước chọn ISO. Vì vậy lỗi trước mốc này, lỗi ở GRUB/menu hoặc lỗi firmware không khởi chạy được EFI có thể không có log. Log cũng chỉ ghi được trạng thái mà bộ nạp quan sát trước khi bàn giao hoặc trước khi máy treo; không tự suy ra nguyên nhân phần cứng/firmware nếu không có thêm dữ liệu.

## Biểu tượng volume

Bộ cài chép các biểu tượng trong `ICON/VolumeRoot` vào ảnh FAT của phân vùng khởi động:

- `autorun.inf` và `booPhan.ico` cho Windows.
- `.VolumeIcon.icns` cho Finder trên macOS.
- `booPhan.png` là ảnh nguồn.

**Yêu cầu bản sau đã được người dùng làm rõ:** hai phân vùng dùng hai logo riêng: phân vùng dữ liệu/ISO lấy `ICON/VolumeRoot`, phân vùng EFI booPhan lấy `ICON/BootVolumeRoot`. Bước đóng gói ảnh EFI hiện nêu trên đang lấy sai bộ theo yêu cầu này; chưa sửa mã trong lượt ghi chú. Bộ cài phải tự chuẩn bị icon/metadata khi Install và Update, và phải kiểm tra đúng logo của từng volume trên cả Windows Explorer lẫn macOS Finder. Xem [tiêu chí nghiệm thu hai logo](yeu-cau-ban-tiep-theo.md#hai-logo-riêng-cho-hai-phân-vùng-hiển-thị-trên-windows-và-macos).

Biểu tượng chỉ hiện sau khi phân vùng khởi động được gắn. Windows có thể ẩn hoặc bỏ qua biểu tượng AutoRun trên ổ tháo rời theo thiết lập bảo mật. macOS cũng có thể không tự gắn phân vùng EFI; người dùng phải chủ động gắn phân vùng để Finder đọc biểu tượng.

## Giới hạn tương thích

- Bộ cài Linux cần có lệnh `mkfs.ntfs` để định dạng phân vùng dữ liệu. Nếu thiếu, bộ cài dừng và báo yêu cầu cài gói cung cấp lệnh này.
- Việc khởi động bộ cài macOS cần được tạo bằng công cụ `createinstallmedia` của Apple trên máy Mac; tệp ISO macOS không mặc nhiên tương đương bộ cài khởi động được.
- Nhật ký chỉ có thể ghi những trạng thái mà bộ nạp nhận được trước khi firmware hoặc hệ điều hành bị treo.
