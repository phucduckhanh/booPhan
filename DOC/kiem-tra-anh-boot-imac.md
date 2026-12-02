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

Chạy `diskutil list` trong Terminal và lưu phần kết quả của đúng USB; ghi tên/hash bản build đã dùng. Sau đó kiểm tra loại phân vùng, FAT và tệp fallback trên USB thực tế. Không cần xóa/cài lại USB chỉ để lấy các thông tin này.

Không áp dụng hướng dẫn tắt Secure Boot T2 cho iMac Late 2015. Không dùng các báo cáo Ventoy treo **sau khi chọn ISO** làm bằng chứng cho lỗi USB **không hiện trước khi vào menu**.

## Phát hành

Phải biên dịch lại bộ cài Windows và Linux GUI để nhận bản sửa thư viện FAT. GTK/Qt và `vtoycli` dựng sẵn không tự đổi theo mã nguồn: pipeline hiện chỉ tự dựng lại WebUI ở phía Linux. Đường Linux CLI dùng `vtoycli partresize -s` vẫn cần bản công cụ được dựng với thư viện FAT đã sửa hoặc được thay thế trước khi tuyên bố khắc phục lỗi LFN cho CLI. Không đánh dấu iMac là tương thích chỉ vì CI xanh.
