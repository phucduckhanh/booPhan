# booPhan 1.0.1 — bản kiểm thử sửa Normal trên iMac

> **Đối chứng bổ sung 03/12/2026:** hai iMac Late 2015 thử đúng cùng một USB booPhan, giữ nguyên phiên bản và cấu hình: một máy hiện trong Option, một máy không hiện. USB phụ EFI Probe không hiện trên cả hai máy. Chưa có Model Identifier/Boot ROM riêng của hai máy; không suy rộng thành mọi iMac Late 2015 đã boot được. Lỗi nhận diện USB và lỗi Normal sau khi vào menu được theo dõi riêng.

## Kết quả thực tế trước bản này

USB gốc đã vào thẳng menu booPhan trên iMac Late 2015. `Socola's Boot.ISO` treo khi chọn Normal, màn hình vẫn ở menu. WIMBOOT chạy được. Cùng ISO chạy Normal trên HP Pro SFF 400 G9. USB phụ EFI Probe/rEFInd không hiện; không tích hợp Probe như một giải pháp đã được xác nhận.

## Thay đổi

- Normal vẫn là lựa chọn đầu tiên. Đường Windows Normal trên firmware Apple tải driver ISO9660/UDF đi kèm và kết nối trực tiếp với ổ ISO ảo; giữ đọc ISO theo khối, không chuyển sang WIMBOOT hay nạp toàn bộ WIM vào RAM. PC dùng đường kết nối hiện có.
- Đọc ổ vật lý theo đúng BlockSize/IoAlign của UEFI ở từng đoạn ISO, kể cả phần đọc lệch khối và bộ đệm con. Giới hạn mỗi lần đọc 128 KiB; trả lỗi khi đọc hoặc ánh xạ thất bại. Giới hạn xả phím 32 lần để tránh chờ vô hạn khi firmware tiếp tục báo phím đang giữ.
- Không StartImage khi LoadImage thất bại; truyền kết quả nạp driver và cài Block I/O về đường boot. Ghi log vào filesystem của đúng USB khi ứng dụng được GRUB nạp từ bộ nhớ, có thông báo giai đoạn trên màn hình trước khi chạy EFI.
- ESP đổi thư mục chứa payload thành `booPhan`; GRUB/EFI hỗ trợ tìm đường cũ khi đọc USB cũ. Giữ tên file nội bộ, cấu hình dữ liệu `/ventoy/ventoy.json` và tên trong initramfs để tương thích và giữ ghi công upstream.
- Một hộp xác nhận xóa chứa ổ đích, cảnh báo và ô YES, không phân biệt hoa/thường. Update không dùng cảnh báo xóa toàn bộ ISO. Bộ cài Windows lưu lựa chọn GPT/MBR và Secure Boot qua các lần chạy gói một tệp; mặc định cài mới GPT, NTFS, Secure Boot Support bật, Update đọc trạng thái USB hiện có.
- Giao diện Windows có logo chân cửa sổ, liên kết đầy đủ `https://t.me/phucduckhanh`, bản quyền maintainer và ghi công Ventoy/longpanda/GPLv3+.
- ESP lấy đúng bộ `ICON/BootVolumeRoot`; phân vùng ISO lấy `ICON/VolumeRoot` trong Install/Update. Hai logo riêng được giữ nguyên. Có AppleDouble `._.` cho Finder trên FAT/exFAT và AFP_AfpInfo cho NTFS, cùng autorun/ICO cho Explorer. Không sửa ISO/cấu hình người dùng khi Update.
- Trước khi ghi Windows kiểm tra FAT16 mirrors, PE x64 và metadata icon của ảnh cuối. Kiểm tra đủ số byte của từng lần ghi/đọc lại ảnh EFI. Mã Linux CLI/Web cũng được dựng lại cùng thư viện FAT đã sửa. Native GTK/Qt được dựng lại cho x86-64; các kiến trúc Linux còn lại dùng CLI/Web, không phát hành lại native GUI cũ.

## Phạm vi kiểm chứng

Kiểm tra tự động gồm các hàm C thực tế về GPT, FAT/LFN, I/O UEFI và YES; biên dịch Windows/GTK/Qt; kiểm tra ảnh đóng gói bằng thư viện FAT thực tế và fsck.fat. Tên bộ cài và BUILD-INFO chứa mã nguồn để đối chiếu từng lượt thử.

**Chưa xác nhận bản mới chạy Normal trên iMac thật.** Bộ kiểm tra I/O chứng minh các lỗi đã sửa, không chứng minh đó là nguyên nhân duy nhất của trường hợp này. Cần thử lại cùng ISO trên iMac và HP; nếu còn treo, ghi lại dòng giai đoạn cuối và nhật ký boot. Việc đọc/ghi biểu tượng cũng cần kiểm tra hiển thị thực tế sau tháo/cắm lại trên Windows và macOS.

CI hiện không được cấp khóa ký EFI. Các EFI tự biên dịch của gói CI chưa có chữ ký được firmware tin cậy; dấu chọn Secure Boot Support không tạo chữ ký hoặc tự thêm khóa vào máy. Bản kiểm thử iMac dùng trạng thái Secure Boot Support tắt đã xác định ở USB hiện tại. Không cam kết hỗ trợ máy T2, Apple silicon, chính sách dbx/SBAT hoặc CA 2023 chưa thử.

Nguồn: [UEFI — Block I/O và IoAlign](https://uefi.org/specs/UEFI/2.10/13_Protocols_Media_Access.html), [Apple XNU — AppleDouble của thư mục gốc](https://github.com/apple-oss-distributions/xnu/blob/main/bsd/vfs/vfs_xattr.c), [Apple NTFS — định dạng AFP_AfpInfo/FinderInfo](https://github.com/apple-oss-distributions/ntfs/blob/main/kext/ntfs_sfm.h).

## Sửa đóng gói metadata Finder

Linux vfat tự bỏ dấu chấm cuối của tên `._.` khi chép, tạo thành `._`. Bước đóng gói chuẩn hóa đúng bản ghi VFAT trên ảnh thường sau khi unmount, giữ nguyên alias SFN, cluster, hai bảng FAT và mọi file EFI. Đã đối chiếu icon theo byte và chạy fsck trước/sau chuyển GRUB trực tiếp. Thao tác này tự nằm trong quy trình đóng gói, không yêu cầu người dùng sửa USB bằng Terminal.
