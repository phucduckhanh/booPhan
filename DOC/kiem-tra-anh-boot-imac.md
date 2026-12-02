# Kiểm tra ảnh boot cho lỗi iMac Late 2015

## Triệu chứng đã được báo

USB được hệ điều hành nhận nhưng không hiện trong Startup Manager khi giữ Option. Người dùng đã thử GPT, MBR và bỏ Secure Boot Support, đều chưa khắc phục. Không có bằng chứng lỗi xảy ra ở bước boot ISO.

## Kiểm tra trực tiếp bản build

Ngày kiểm tra: 02/12/2026. Nguồn: artifact `internal-booPhan-build-input`, workflow [46832030229](https://github.com/phucduckhanh/booPhan/actions/runs/46832030229), commit `80c30f8b676a9c87d93f9d3b72e08b6ec78a7ad8`. Đây là bản build được kiểm tra, chưa xác nhận là đúng bản người dùng đã ghi vào USB.

| Hạng mục | Kết quả |
|---|---|
| Ảnh `ventoy.disk.img.xz` | SHA-256 `08293377fcd8a0513fbf119c1c16b60037b49a831ef43ebaebd7fc79467b66b0` |
| Hệ thống tệp sau giải nén | FAT16, 32 MiB, 512 byte/sector, 1 sector/cluster, 64.995 cluster dữ liệu |
| `EFI/BOOT/BOOTX64.EFI` | Có, PE32+ x86-64, EFI application (subsystem 10) |
| Kiểm tra ảnh gốc bằng `fsck_msdos -n` | Không báo lỗi cấu trúc FAT/thư mục; mã thoát 0 |
| Chuyển sang bộ nạp trực tiếp bằng hàm Windows thực tế | Tệp đích có cùng kích thước và SHA-256 với `grubx64_real.efi` |

Không có căn cứ để kết luận bản build này thiếu EFI x64 hoặc ảnh FAT gốc bị hỏng.

## Lỗi tái hiện khi bỏ Secure Boot Support

Đã biên dịch/chạy hàm `VentoyProcSecureBoot(FALSE)` cùng thư viện FAT của bộ cài Windows trên **bản sao trong bộ nhớ** của ảnh boot, không ghi ổ vật lý.

Trước bản sửa, `fatfs_mark_file_deleted` chỉ đánh dấu xóa tên ngắn SFN, để lại các bản ghi tên dài LFN đứng trước nó. Khi chuyển bộ nạp và xóa các tệp shim/GRUB trung gian, thư mục FAT có các LFN mồ côi. Công cụ `fsck_msdos -n` báo `Invalid long filename entry` sau chuyển đổi, trong khi ảnh gốc không có lỗi đó.

Bản sửa đánh dấu xóa cả chuỗi LFN và SFN, kể cả khi chuỗi đi qua ranh giới sector hoặc cluster thư mục. Áp dụng cho mã thư viện FAT của Windows và Linux GTK/WebUI. Kiểm thử hồi quy dùng ảnh FAT16 tổng hợp kiểm tra giữ nguyên tệp lân cận và chuỗi cluster thư mục.

Sau bản sửa, cùng phép chuyển đổi trên cùng ảnh boot không còn báo lỗi LFN và `fsck_msdos -n` trả về 0. `BOOTX64.EFI` trực tiếp vẫn có SHA-256 `d680eb30e18089416ce516407b3cdfbfe12675643b461caf62aa7c1e2d7b6b11`, giống tệp GRUB nguồn.

**Phạm vi kết luận:** đây là lỗi cấu trúc FAT đã tái hiện và sửa được. Chưa chứng minh firmware iMac bỏ qua USB vì lỗi LFN này; chưa xác nhận USB đã hiện lại trên iMac thật. Bản sửa ESP trong PR cũng chưa được xác nhận trên USB đang thử.

## Thông tin cần lấy trên iMac

Ảnh và kết quả Terminal do người dùng bổ sung từ **máy Mac khác** cho thấy:

| Thiết bị / phân vùng trong ảnh | Nội dung |
|---|---|
| `disk4` | External physical, 8,0 GB, GUID_partition_scheme |
| `disk4s1` | Microsoft Basic Data, nhãn `ファン` |
| `disk4s2` | EFI, nhãn `booPhan`, 33,6 MB (32 MiB) |

Phân vùng boot của USB đã có loại ESP đúng. Phân vùng dữ liệu mang loại Microsoft Basic Data là bình thường. `diskutil info /dev/disk4s2` xác nhận FAT16, đúng 33.554.432 byte / 65.536 sector 512 byte. Phân vùng đang không được gắn; trạng thái không gắn không đồng nghĩa thiếu tệp boot.

`diskutil verifyVolume /dev/disk4s2` trên USB thật đã báo:

```text
Warning: Invalid long filename entry for /tool
Warning: Invalid long filename entry for /EFI/BOOT/fbx64.efi
Warning: Invalid long filename entry for /EFI/BOOT/BOOTAA64.EFI
File system check exit code is 206
Error: -69845: File system verify or repair failed
```

Đây là bằng chứng USB thật có cùng nhóm lỗi LFN đã tái hiện trong phép chuyển bộ nạp. Không còn chỉ là giả thuyết từ mã nguồn. Tuy nhiên chưa chứng minh lỗi đó là nguyên nhân duy nhất khiến iMac không liệt kê USB; cần cập nhật bằng bộ cài đã sửa, xác nhận kiểm tra FAT trả về 0 và thử lại Startup Manager.

Bước đọc thông tin tiếp theo với thiết bị đang được đánh số như ảnh:

```sh
diskutil info /dev/disk4s2
diskutil verifyVolume /dev/disk4s2
```

Đây là kiểm tra thông tin/hệ thống tệp, không phải lệnh định dạng hay sửa chữa. Số `disk4` có thể thay đổi sau khi tháo/cắm USB; đối chiếu lại với `diskutil list`. Có thể dùng **Update** của bộ cài Windows đã sửa để ghi lại phân vùng boot, giữ phân vùng chứa ISO; không cần cài mới/xóa USB chỉ để thay bộ nạp. Sau cập nhật, kiểm tra FAT phải hết lỗi trước khi đánh giá kết quả boot iMac.

Không áp dụng hướng dẫn tắt Secure Boot T2 cho iMac Late 2015. Không dùng các báo cáo Ventoy treo **sau khi chọn ISO** làm bằng chứng cho lỗi USB **không hiện trước khi vào menu**.

## Phát hành

Phải biên dịch lại bộ cài Windows và Linux GUI để nhận bản sửa thư viện FAT. GTK/Qt và `vtoycli` dựng sẵn không tự đổi theo mã nguồn: pipeline hiện chỉ tự dựng lại WebUI ở phía Linux. Đường Linux CLI dùng `vtoycli partresize -s` vẫn cần bản công cụ được dựng với thư viện FAT đã sửa hoặc được thay thế trước khi tuyên bố khắc phục lỗi LFN cho CLI. Không đánh dấu iMac là tương thích chỉ vì CI xanh.
