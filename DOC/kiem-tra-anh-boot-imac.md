# Kiểm tra ảnh boot cho lỗi iMac Late 2015

> **Đối chứng bổ sung 03/12/2026:** hai iMac Late 2015 thử đúng cùng một USB booPhan, giữ nguyên phiên bản và cấu hình: một máy hiện trong Option, một máy không hiện. USB phụ EFI Probe không hiện trên cả hai máy. Chưa có Model Identifier/Boot ROM riêng của hai máy; không suy rộng thành mọi iMac Late 2015 đã boot được. Lỗi nhận diện USB và lỗi Normal sau khi vào menu được theo dõi riêng.

> **Cập nhật cuối 02/12/2026:** người dùng xác nhận USB booPhan gốc đã hiện EFI Boot trên iMac Late 2015 và vào thẳng menu booPhan, không qua rEFInd. USB phụ ghi ảnh EFI Probe không hiện. Với cùng `Socola's Boot.ISO`, Normal treo khi màn hình vẫn ở menu; WIMBOOT vào được môi trường boot. Cùng ISO chạy Normal trên HP Pro SFF 400 G9. Đây là lỗi ở đường Normal sau khi đã vào menu; không còn được mô tả là USB gốc hoàn toàn không được firmware nhận. Kết quả cũ bên dưới là lịch sử, không phải trạng thái hiện tại.

> **Bản 1.0.1 đang triển khai/build:** giữ Normal mặc định; sửa căn chỉnh và báo lỗi đọc UEFI, dùng driver ISO/UDF đi kèm trên firmware Apple cho Windows Normal, giới hạn việc xả phím; đưa lại một hộp YES không phân biệt hoa/thường, logo riêng hai phân vùng và đường dẫn ESP `booPhan`. Chưa xác nhận Normal đã chạy thành công trên iMac thật với bản mới. Không dùng kết quả kiểm tra mã/ảnh đĩa để thay thế phép thử đó.


## Triệu chứng đã được báo

USB được hệ điều hành nhận nhưng không hiện trong Startup Manager khi giữ Option. Người dùng đã thử GPT, MBR và bỏ Secure Boot Support, đều chưa khắc phục. Không có bằng chứng lỗi xảy ra ở bước boot ISO.

**Báo lại ngày 02/12/2026:** người dùng xác nhận đã Update USB bằng `booPhan-1.0.0-2ae24b1-Windows.exe` và thử iMac, USB **vẫn không hiện để lựa chọn**. Hotfix chưa giải quyết trường hợp trên máy thật. Kết quả đọc USB sau Update từ máy Mac khác đã xác nhận kiểm tra FAT thành công và có bộ nạp EFI x64; chi tiết bên dưới. Không đồng nhất việc macOS đọc được USB với firmware iMac liệt kê USB để khởi động.

### Đã kiểm tra USB sau Update

Người dùng cung cấp toàn bộ lịch sử Terminal từ `Socolas-MacBook-Air-3`; đây là máy đọc USB, không phải kết quả chạy công cụ trên iMac:

| Hạng mục | Kết quả mới |
|---|---|
| Bảng phân vùng | GPT, USB ngoài 8,0 GB; `disk4s2` loại EFI, 33,6 MB |
| `diskutil verifyVolume /dev/disk4s2` | Mã thoát **0**, không còn ba cảnh báo LFN trước đó; 858 tệp, 5358 KiB trống. Dòng `Warning: 858 files...` là thống kê, không phải lỗi LFN. |
| Gắn phân vùng | `diskutil mount readOnly` không có sudo thất bại; **`sudo diskutil mount readOnly /dev/disk4s2` thành công**. Các lỗi `No such file` trước đó do chưa gắn phân vùng, không phải bằng chứng thiếu EFI. |
| `EFI/BOOT/BOOTX64.EFI` | Có, **1.045.176 byte**, `PE32+ executable (EFI application) x86-64` |
| SHA-256 của `BOOTX64.EFI` trên USB | `1ff3f223c2fcf5b11615d042fcb5674c4651bbbc8505b5b2987d60da0cb65d1a` — khớp `INSTALL/EFI/BOOT/BOOTX64.EFI` và tệp tương ứng trong ảnh gói đã kiểm tra |
| Chuỗi bộ nạp ở lượt kiểm tra đầu | Còn `fbx64.efi`, `mmx64.efi` và `grubx64_real.efi` (**1.929.216 byte**); lượt có hash `1ff3...` dùng cấu trúc **Secure Boot Support bật**. Lượt đối chứng sau đó đã chuyển sang GRUB trực tiếp, như phần dưới. |

Lịch sử còn xác nhận người dùng đã từng chạy `diskutil repairVolume`: ba LFN được loại bỏ và lần kiểm tra ngay sau sửa cũng trả về 0 (851 tệp). Sau lần Update, số tệp là 858 và kiểm tra vẫn trả về 0. Vì vậy không tiếp tục yêu cầu sửa FAT cho USB đang kiểm tra thành công; cũng không suy ra các bản FAT khớp từng byte chỉ từ một kết quả macOS thành công.

### Đã đối chứng tắt Secure Boot Support trên đúng hotfix

Người dùng xác nhận chọn đúng USB, tắt Secure Boot Support và Update lại bằng `2ae24b1`, nhưng iMac vẫn không hiện USB. Kết quả đọc lại trên máy Mac khác xác nhận:

- `sudo diskutil verifyDisk /dev/disk4`: **`The partition map appears to be OK`**. Đây là kiểm tra toàn bảng phân vùng, bổ sung cho kết quả kiểm tra FAT trước đó.
- `sudo diskutil mount readOnly /dev/disk4s2` thành công.
- `BOOTX64.EFI` hiện **1.929.216 byte**, SHA-256 **`d680eb30e18089416ce516407b3cdfbfe12675643b461caf62aa7c1e2d7b6b11`**, khớp GRUB trực tiếp đã kiểm tra từ nguồn. USB thực tế đã thay shim; không chỉ là thay dấu chọn trong giao diện.
- Người dùng xác nhận **USB khởi động khác vẫn hiện trong menu Option trên cùng iMac**. Chưa xác định loại bộ cài/model USB của lượt đối chứng; kết quả này không chứng minh iMac nhận chính chiếc USB booPhan đang lỗi ở giai đoạn firmware.

Như vậy lượt bật shim và lượt dùng GRUB trực tiếp trên hotfix đều chưa làm USB booPhan xuất hiện. Không yêu cầu lặp lại việc tắt Secure Boot Support, đổi GPT/MBR hoặc chạy lại các lệnh đã cho cùng kết quả nếu USB chưa thay đổi. Chưa xác định nguyên nhân duy nhất; cần tách tương thích của chiếc USB/cổng với cách firmware nhận bố cục booPhan.

**Kết quả USB thứ hai:** sau hướng dẫn cài `2ae24b1`, GPT, Secure Boot Support tắt lên USB trống khác và thử cùng cổng iMac, người dùng tiếp tục báo **“Vẫn vậy”**. Ghi nhận USB thứ hai cũng không hiện; chưa có model/dung lượng và bản đọc GPT/EFI riêng của USB thứ hai. Không tiếp tục coi thay chiếc USB bằng cùng bố cục là cách sửa đã đủ. Đã chuẩn bị [ảnh EFI độc lập để thử bố cục khác và chuyển tiếp về USB booPhan gốc](thu-efi-doc-lap-imac.md); chưa có kết quả boot trên iMac của ảnh này.

### Khoanh vùng tiếp theo sau hotfix

1. Đã có `diskutil list`, kiểm tra FAT mã 0, danh sách EFI, kiến trúc và hash `BOOTX64.EFI` sau Update trên máy Mac khác. Không yêu cầu lặp lại toàn bộ bước này nếu USB chưa thay đổi.
2. Đã thử tắt Secure Boot Support và Update đúng hotfix; đọc lại USB xác nhận GRUB trực tiếp đúng hash, bảng phân vùng kiểm tra thành công, nhưng iMac vẫn không liệt kê. Bước đối chứng này đã hoàn tất với kết quả chưa khắc phục.
3. Đã đề nghị thử **USB trống khác**, cùng bản `2ae24b1`, GPT, GRUB trực tiếp và cùng cổng iMac; người dùng báo vẫn không hiện. Chưa có metadata riêng của USB thứ hai. Chuyển sang thử bố cục/nhận diện EFI khác thay vì lặp lại cài cùng cấu hình.
4. Nếu cần thử bố cục khác, dùng USB thử riêng hoặc ảnh sao lưu; đối chứng ESP FAT32 có dung lượng phù hợp và vị trí nhận diện theo firmware. Không ép FAT32 trên phân vùng 32 MiB hoặc chuyển/xóa phân vùng chứa ISO của USB hiện có. Việc tăng dung lượng/đổi bố cục phải sửa đồng bộ các giả định cố định trong bộ cài, GRUB/EFI, ảnh gói và đường Update; chưa xác nhận FAT16 là nguyên nhân hay FAT32 là cách sửa.

Ảnh chẩn đoán đã chuẩn bị dùng ESP đầu ổ, FAT32 256 MiB, GPT attribute 0 và rEFInd x64 để chuyển tiếp vào bộ nạp trên USB gốc. Đây là phép thử thay nhiều yếu tố, không cô lập riêng FAT16/FAT32. GPT/FAT và tệp EFI trong ảnh đã kiểm tra thành công; firmware iMac chưa được thử. Không thay đổi bộ cài hoặc bố cục USB sản phẩm trong lượt này.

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

**Phạm vi kết luận:** đã có kiểm tra FAT mã 0, kiểm tra bảng phân vùng thành công và GRUB trực tiếp đúng hash trên USB thật. iMac vẫn không hiện USB booPhan dù nhận USB khởi động khác. Bản sửa FAT/ESP và việc bỏ shim chưa giải quyết trường hợp này; không tuyên bố đã tương thích iMac hoặc quy nguyên nhân chắc chắn cho FAT16, Secure Boot hay phần cứng.

## Thông tin cần lấy trên iMac

Ảnh và kết quả Terminal do người dùng bổ sung từ **máy Mac khác** cho thấy:

| Thiết bị / phân vùng trong ảnh | Nội dung |
|---|---|
| `disk4` | External physical, 8,0 GB, GUID_partition_scheme |
| `disk4s1` | Microsoft Basic Data, nhãn `ファン` |
| `disk4s2` | EFI, nhãn `booPhan`, 33,6 MB (32 MiB) |

Phân vùng boot của USB đã có loại ESP đúng. Phân vùng dữ liệu mang loại Microsoft Basic Data là bình thường. `diskutil info /dev/disk4s2` xác nhận FAT16, đúng 33.554.432 byte / 65.536 sector 512 byte. Phân vùng đang không được gắn; trạng thái không gắn không đồng nghĩa thiếu tệp boot.

`diskutil verifyVolume /dev/disk4s2` trên USB thật **trước sửa/cập nhật** đã báo:

```text
Warning: Invalid long filename entry for /tool
Warning: Invalid long filename entry for /EFI/BOOT/fbx64.efi
Warning: Invalid long filename entry for /EFI/BOOT/BOOTAA64.EFI
File system check exit code is 206
Error: -69845: File system verify or repair failed
```

Đây là bằng chứng lịch sử USB thật có cùng nhóm lỗi LFN đã tái hiện trong phép chuyển bộ nạp. Kết quả mới ở đầu tài liệu đã trả về 0 sau sửa/cập nhật nhưng iMac vẫn không liệt kê USB; lỗi LFN không giải thích đầy đủ sự cố còn lại.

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

**Phần này mô tả xử lý lỗi LFN trước đây. USB người dùng vừa kiểm tra đã trả về 0, không cần tiếp tục repairVolume chỉ vì chưa boot được iMac.**

Trên bản sao ảnh có đúng ba lỗi LFN nói trên, đã kiểm tra `fsck_msdos -y`: công cụ loại bỏ các bản ghi tên dài mồ côi, sau đó `fsck_msdos -n` trả về 0. Đây là phép thử trên ảnh sao chép, không phải kết quả sửa USB thật của người dùng.

Với USB vẫn được đánh số `disk4` như báo cáo, người dùng có thể sửa riêng hệ thống tệp của ESP bằng `diskutil repairVolume /dev/disk4s2`, rồi chạy lại `diskutil verifyVolume /dev/disk4s2`. Lệnh sửa có ghi metadata vào phân vùng boot; đối chiếu lại số thiết bị nếu đã tháo/cắm USB. Sau khi hết lỗi FAT mới thử lại menu Option. Bộ cài đã sửa vẫn cần được dùng cho các lượt cài/cập nhật tiếp theo để tránh tái tạo lỗi.
