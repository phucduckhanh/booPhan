# Thiết kế phân vùng và nhật ký khởi động

## Cấu hình mục tiêu

| Phân vùng | Nhãn hiển thị | Định dạng | Chức năng |
|---|---|---|---|
| 1 | `ファン` | NTFS | Chứa tệp ISO và dữ liệu |
| 2 | `booPhan` | FAT16/FAT32 theo cấu hình bộ nạp | Phân vùng EFI khởi động và nhật ký; được ẩn khỏi Finder/Windows Explorer khi không chủ động gắn |

Không tạo phân vùng nhật ký riêng. Nhật ký có tên `booPhan-BootLog.txt`, ghi tại thư mục gốc phân vùng FAT khởi động. Tên phân vùng trong bảng GPT vẫn giữ nguyên để bảo đảm tương thích với quy trình nhận diện đĩa hiện tại; nhãn volume là `booPhan`. Phân vùng GPT dùng loại EFI System Partition và thuộc tính không tự cấp ký tự ổ đĩa; phân vùng MBR dùng mã loại EFI `0xEF`. Khi phân vùng bị ẩn/chưa được gắn, biểu tượng volume cũng không hiển thị; người dùng cần chủ động gắn phân vùng để xem tệp hoặc icon.

## Nhật ký khởi động

Bộ nạp ghi theo kiểu nối tiếp, mỗi mốc một dòng và đồng bộ tệp trước khi bàn giao cho tệp EFI tiếp theo. Các mốc hiện được ghi:

- Bắt đầu dò bộ nạp khởi động UEFI.
- Bắt đầu bàn giao cho tệp EFI đã chọn.
- Tệp EFI đã trả quyền điều khiển về bộ nạp.

Nếu máy treo sau khi bàn giao, lần khởi động tiếp theo có thể đọc dòng cuối cùng để biết giai đoạn cuối đã ghi thành công. Nếu firmware hoặc thiết bị treo trước khi ghi xong, không thể bảo đảm có mã lỗi sau cùng. Việc ghi nhật ký là tùy chọn; lỗi ghi không được làm gián đoạn quá trình khởi động.

## Biểu tượng volume

Thư mục `ICON/VolumeRoot` chứa các tệp biểu tượng dùng chung:

- `autorun.inf` và `booPhan.ico` cho Windows.
- `.VolumeIcon.icns` cho Finder trên macOS.
- `booPhan.png` là ảnh nguồn.

Chép các tệp này vào thư mục gốc volume `ファン`. Windows có thể ẩn hoặc bỏ qua biểu tượng AutoRun trên ổ tháo rời theo thiết lập bảo mật. macOS mặc định chỉ đọc NTFS; muốn ghi metadata biểu tượng Finder lên volume NTFS cần có trình điều khiển NTFS có hỗ trợ ghi. Nếu không có quyền ghi, macOS vẫn đọc được tệp nhưng không thể lưu biểu tượng tùy chỉnh vào volume.

## Giới hạn tương thích

- Bộ cài Linux cần có lệnh `mkfs.ntfs` để định dạng phân vùng dữ liệu. Nếu thiếu, bộ cài dừng và báo yêu cầu cài gói cung cấp lệnh này.
- Việc khởi động bộ cài macOS cần được tạo bằng công cụ `createinstallmedia` của Apple trên máy Mac; tệp ISO macOS không mặc nhiên tương đương bộ cài khởi động được.
- Nhật ký chỉ có thể ghi những trạng thái mà bộ nạp nhận được trước khi firmware hoặc hệ điều hành bị treo.
