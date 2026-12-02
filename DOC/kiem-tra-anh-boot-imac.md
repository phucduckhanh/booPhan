# Kiểm tra ảnh boot cho lỗi iMac Late 2015

## Triệu chứng đã được báo

USB được hệ điều hành nhận nhưng không hiện trong Startup Manager khi giữ Option. Người dùng đã thử GPT, MBR và bỏ Secure Boot Support, đều chưa khắc phục. Không có bằng chứng lỗi xảy ra ở bước boot ISO.

**Báo lại ngày 02/12/2026:** người dùng xác nhận đã Update USB bằng `booPhan-1.0.0-2ae24b1-Windows.exe` và thử iMac, USB **vẫn không hiện để lựa chọn**. Hotfix chưa giải quyết trường hợp trên máy thật. Chưa có `verifyVolume` và dấu vân tay tệp EFI từ USB sau lần Update này; không mặc định rằng lỗi FAT còn tồn tại, cũng không mặc định rằng việc ghi lại EFI đã được xác minh.

### Khoanh vùng tiếp theo sau hotfix

1. Lấy lại `diskutil list` và `diskutil verifyVolume` của đúng phân vùng EFI trên USB vừa Update, ưu tiên chạy trên iMac. Số `disk4` trong ảnh cũ có thể thay đổi.
2. Gắn phân vùng EFI ở chế độ chỉ đọc; lấy danh sách `/EFI/BOOT`, loại PE/kiến trúc và SHA-256 của `BOOTX64.EFI`. Phân biệt shim khi Secure Boot Support bật với GRUB trực tiếp khi tắt bằng tệp thực tế, không chỉ dựa vào dấu chọn trong bộ cài. Đối chiếu hash với đúng payload của bản `2ae24b1`.
3. Nếu FAT hợp lệ và tệp boot đúng nhưng vẫn không hiện, thử đối chứng trên USB khác/cổng trực tiếp; dùng bộ nạp EFI x64 đã được xác nhận trên chính iMac để tách khả năng nhận USB của firmware khỏi chuỗi booPhan. Đây là hướng kiểm tra, chưa phải kết quả đã có; không đổi kích thước/vị trí ESP hoặc định dạng USB hiện có khi chưa có bằng chứng.

[Ventoy issue #3774](https://github.com/ventoy/Ventoy/issues/3774) báo một nhóm Mac treo **sau khi đã chọn USB**, với Secure Boot Support bật và shim mới. Đây là bằng chứng về một vấn đề tương thích khác giai đoạn; không chứng minh nguyên nhân của USB **không được liệt kê** trên iMac này. Người dùng đã thử tắt hỗ trợ Secure Boot trước đó, nên không lặp lại thao tác đó như một cách sửa đã được xác nhận.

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

Bản sửa đánh dấu xóa cả chuỗi LFN và SFN, kể cả khi chuỗi đi qua ranh giới sector hoặc cluster thư mục. Áp dụng cho ba bản mã thư viện FAT: Windows, Linux GTK/WebUI và nguồn `vtoycli`. Kiểm thử hồi quy biên dịch riêng cả ba thư viện, dùng ảnh FAT16 tổng hợp kiểm tra giữ nguyên tệp lân cận và chuỗi cluster thư mục.

Sau bản sửa, cùng phép chuyển đổi trên cùng ảnh boot không còn báo lỗi LFN và `fsck_msdos -n` trả về 0. `BOOTX64.EFI` trực tiếp vẫn có SHA-256 `d680eb30e18089416ce516407b3cdfbfe12675643b461caf62aa7c1e2d7b6b11`, giống tệp GRUB nguồn.

### Bổ sung: đồng bộ các bản sao FAT16

Kiểm tra gói hoàn chỉnh bằng `fsck.fat -n` trên Linux phát hiện thêm `FATs differ but appear to be intact`, dù kiểm tra macOS đã trả về 0. Thư viện cũ chỉ ghi các sector FAT thay đổi vào bảng đầu tiên. Đây là lỗi khác với LFN, tái hiện trong ảnh chuyển đổi.

Bản sửa lưu số bảng FAT khai báo trong BPB và ghi các sector FAT16 thay đổi vào tất cả bản sao. Kiểm thử trên cả ba bản mã thư viện đối chiếu các bảng FAT bằng từng byte sau khi xóa tệp và giải phóng cluster. Phép chuyển EFI trên ảnh gói cũng kiểm tra các bản sao khớp nhau. Thay đổi này dành cho FAT16; không thay đổi chính sách bảng hoạt động của FAT32.

Bước phát hành yêu cầu cả kiểm tra LFN và `fsck.fat -n` thành công. Một kết quả kiểm tra macOS thành công riêng lẻ chưa đủ để kết luận hai bản FAT đã khớp.

**Phạm vi kết luận:** đây là lỗi cấu trúc FAT đã tái hiện và sửa được trên ảnh kiểm thử. Người dùng xác nhận USB Update bằng hotfix vẫn không hiện trên iMac thật; không được coi lỗi FAT/ESP là lời giải đã đủ cho sự cố này. Cần đọc lại USB sau Update để xác minh trạng thái thực tế của bản sửa.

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

Workflow `Windows installer hotfix` có thể dùng lại ảnh boot đã biên dịch từ một job build thành công khi chỉ mã bộ cài/kiểm tra thay đổi. Workflow đối chiếu commit nguồn, từ chối đường nhanh nếu có thay đổi đầu vào firmware/boot ngoài danh sách cho phép, chạy lại kiểm thử C và chuyển EFI + fsck trên ảnh, rồi biên dịch giao diện Windows hiện tại và đóng gói. Tên file chứa commit ngắn và có SHA-256 để phân biệt với các bản `1.0.0` cũ.

## Khắc phục metadata hiện có bằng macOS

Trên bản sao ảnh có đúng ba lỗi LFN nói trên, đã kiểm tra `fsck_msdos -y`: công cụ loại bỏ các bản ghi tên dài mồ côi, sau đó `fsck_msdos -n` trả về 0. Đây là phép thử trên ảnh sao chép, không phải kết quả sửa USB thật của người dùng.

Với USB vẫn được đánh số `disk4` như báo cáo, người dùng có thể sửa riêng hệ thống tệp của ESP bằng `diskutil repairVolume /dev/disk4s2`, rồi chạy lại `diskutil verifyVolume /dev/disk4s2`. Lệnh sửa có ghi metadata vào phân vùng boot; đối chiếu lại số thiết bị nếu đã tháo/cắm USB. Sau khi hết lỗi FAT mới thử lại menu Option. Bộ cài đã sửa vẫn cần được dùng cho các lượt cài/cập nhật tiếp theo để tránh tái tạo lỗi.
