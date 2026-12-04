> Hồ sơ lịch sử trước lần hoàn thiện 1.0.0. Trạng thái hiện hành: [checklist](../CHECKLIST.md), [triển khai](../DEPLOY.md), [kết luận nghiên cứu](../RESEARCH.md). Các câu hoãn triển khai/treo Normal bên dưới chỉ mô tả thời điểm ghi nhận.

# Điều tra Windows Normal trên iMac — nền 1.0.0

## Kết quả máy thật 04/12/2026 — đã vào ISO, Normal chậm

Người dùng báo core test 2 đã vào được ISO trên iMac nhưng tốc độ chậm hơn WIMBOOT, hỏi có tự chuyển chế độ hay không. Báo cáo `Mac-20261204-113638` xác nhận:

- Đúng EFI mới, SHA-256 `8903b6f5554e3191c673282ddb4364d6c02d73c61c4607fb6300eafa15db2d4a`, log `normal_test=2`.
- Máy boot thực là **iMac16,1**, firmware Apple và UEFI revision đều `0x0001000A` (**EFI 1.10**); MacBook Air trong hardware.txt là máy đọc USB sau đó.
- ISO Socola 1.029.810.176 byte, `loai_chain=Windows ma_chain=1`, **`che_do_image_chain`**, cài BlockIO và bàn giao `\EFI\BOOT\BOOTX64.EFI` trong ISO. Đây là Normal block-mapped, không phải WIMBOOT/memdisk; config không tự chuyển WIMBOOT khi Normal lỗi.
- Log bắt đầu 04:30:30, bàn giao EFI trong ISO lúc 04:30:31. Khoảng một giây này chỉ tính từ lúc vào ứng dụng EFI booPhan tới bàn giao, không phải tổng thời gian từ chọn ISO đến WinPE.

Điểm treo trước entry đã qua trong lượt máy thật này, phù hợp hướng sửa phụ thuộc SDK trước main trên EFI 1.10. Không suy rộng thành mọi iMac hoặc khẳng định đã tối ưu tốc độ. Đường Normal vẫn phục vụ đọc BlockIO sau khi StartImage chạy EFI của ISO; vì vậy chưa được quy phần chậm chỉ cho Windows/ISO. Log hiện tại chưa có số byte/lượt đọc, thời gian đọc, retry hoặc tổng thời gian nạp WinPE, nên chưa xác định nút thắt hiệu năng.

Hướng tiếp theo chỉ tập trung hiệu năng đường đọc ISO/USB sau bàn giao; cần số liệu tổng hợp với chi phí thấp, tránh log/flush mỗi lần đọc làm chậm thêm. Không tự chuyển WIMBOOT, không build thêm chỉ để thay nhãn, không làm hình thức. Cập nhật này chỉ phân tích báo cáo và lưu bằng chứng, chưa thay thuật toán I/O.


> **04/12/2026:** đã có gói sửa lõi `imac-core-test2-3f46034`. StdErr DebugLib của SDK gọi CreateEventEx trước main không kiểm tra hỗ trợ; bản này bỏ constructor đó riêng cho Normal x64, thêm entry trước constructors và đổi các mốc sang OutputString literal. Build, hash 20 tệp giữ nguyên, FAT/fsck, OVMF Normal synthetic và MSVC/NSIS đều qua. Chưa có kết quả trên iMac thật với gói mới; không coi giả thuyết là nguyên nhân đã xác nhận. [Tải, checksum và hướng dẫn triển khai](huong-dan-trien-khai-imac.md). Chỉ tập trung Normal; hình thức/checklist khác để sau.

> **Kết quả mới nhất, 03/12/2026:** đã nhận ảnh test iMac. Icon Option và hình thức menu booPhan được người dùng duyệt; Normal vẫn treo tại G30 sau LoadImage thành công. ZIP thu log đầu tiên chưa đọc được USB; đã chuẩn bị bộ thu log v2 riêng, chưa sửa/build bộ cài hoặc EFI booPhan. Các yêu cầu logo EXE, giao diện, thông tin theme/menu, link `@phucduckhanh`, hai icon phân vùng tự áp dụng và hộp YES vẫn ở [checklist bản tiếp theo](yeu-cau-ban-tiep-theo.md). Giữ nguyên bố cục đã duyệt và bản 1.0.1.

Cập nhật 03/12/2026: người dùng xác nhận chiếc iMac không hiện USB có **cổng USB hỏng**. Đổi sang cổng hoạt động đã vào được menu; chọn Normal vẫn treo. Không tiếp tục coi hiện tượng không nhận USB ở máy này là bằng chứng lỗi GPT/FAT hay yêu cầu rEFInd. Lỗi USB phụ cũ chưa có kết luận riêng.

## Lượt test mới: IMG_3154 và IMG_3155

- Người dùng xác nhận icon ở Startup Manager khi giữ Option đã ưng. `IMG_3154.HEIC` cho thấy theme booPhan, tiêu đề `booPhan 1.0.0 - Normal test 1` và ISO Socola; người dùng duyệt hình thức menu này. Không đổi logo/bố cục đã duyệt khi sửa Normal; các thông tin liên hệ/bản quyền còn thiếu vẫn theo checklist.
- `IMG_3155.HEIC` cho thấy đã qua chuyển console và chuẩn bị ISO, đọc `(hd0,2)/ventoy/ventoy_x64.efi`, `G20 UEFI LoadImage begin: 86016 bytes`, `G21 UEFI LoadImage returned: 0x0`, `BP-GRUB 03 boot (StartImage follows)`, cuối cùng `G30 UEFI StartImage begin`. Chưa thấy G31 hoặc E01.
- **Kết luận có bằng chứng:** đường nạp EFI đã trả thành công; lỗi hiện nằm sau mốc trước lời gọi StartImage và trước mốc E01 nhìn thấy được. Bản thử chuyển console chưa khắc phục Normal trên iMac thật. Không tiếp tục mô tả lỗi này là treo ở theme/menu hay firmware không nhận USB.
- **Chưa kết luận:** không thấy E01 chưa chứng minh chắc chắn hàm chính chưa chạy. E01 hiện dùng `Print` của EDK2 trong `VentoyEfiMain`, sau phần khởi tạo thư viện; cần phân biệt firmware StartImage, khởi tạo thư viện và chính đường xuất console/Print. Chưa tới mức có bằng chứng quy lỗi cho đọc WIM, driver ISO hoặc Windows; không đổi các phần này chỉ dựa vào ảnh.
- Đã đọc ISO trực tiếp từ USB `ファン` ở chế độ chỉ đọc: 1.029.810.176 byte, SHA-256 `62c0e3120c2dddcd23dab12544f51f3bb022bb35f40badf4b9fc1b09efb7f39d`. Khớp bản sao đã kiểm tra trước đây; riêng việc đối chiếu ISO không xác nhận hash EFI/phiên bản bộ cài trên USB.
- USB đang hiện vùng dữ liệu trong Finder; báo cáo EFI/log cần bộ thu log riêng, không tìm trong thư mục gốc ISO. Bộ thu đọc trực tiếp ESP dù phân vùng này chưa mount. Người dùng đã mở `Thu-log-booPhan.command` trong Downloads và đang ở bước nhập nhãn máy; Enter bỏ qua nhãn, sau đó cấp quyền đọc bằng mật khẩu quản trị nếu được hỏi.
- Chờ ZIP `Reports/<nhãn>-<thời gian>.zip`. Nếu không có boot log mới thì vẫn giữ báo cáo GPT/FAT/hash; sự vắng log có thể phù hợp treo trước khi logger chạy, không phải lý do cài/xóa USB lại. Không tự coi log cũ còn trên ESP là log của lượt treo mới.

### Báo cáo Mac-20261203-170404 và bộ thu log v2

ZIP đã nhận được tạo trên MacBook Air arm64, không phải trên iMac. Điều này vẫn phù hợp việc đọc lại log trên USB sau khi thử ở iMac. `usb-topology.txt` có `Memorette UFD`, nhưng `TONG-KET.txt` báo 0 USB; ZIP không có `disk4-audit.txt`, hash EFI hoặc nội dung boot log. Không dùng ZIP này kết luận GPT/FAT/EFI tốt hay xấu, hoặc E01 có chạy; cũng không yêu cầu người dùng cắm lại một USB vốn đã được nhận trong Finder.

Bộ thu v1 đã bỏ sót ổ nhưng không ghi trường lọc thất bại, nên chưa biết nguyên nhân cụ thể. Bản thu log **v2** bổ sung danh sách ngoài/vật lý bằng plist và văn bản, đọc scalar có kiểm tra mã thoát, đường dự phòng khi thiếu trường, và `device-enumeration.txt` ghi lý do nhận/bỏ từng ứng viên. Vẫn chỉ cho đọc ổ nguyên bên ngoài, USB, không phải ổ ảo; giữ nguyên binary audit chỉ đọc, không thay bộ cài hoặc EFI trên USB. Chờ báo cáo v2 trước khi sửa đường StartImage theo giả thuyết chưa được kiểm chứng.

### Báo cáo v2 Mac-20261203-171512: đã đọc được USB thật

Bộ thu v2 đã nhận đúng một USB Memorette Spin, 8.019.509.248 byte, block 512 byte, ổ nguyên bên ngoài/giao thức USB/vật lý; raw audit hoàn tất. Trường `Whole` lấy từ plist còn trống trong `disk4-device.txt`, trong khi văn bản diskutil ghi `Whole: Yes`; đường dự phòng v2 xác nhận `whole=true` và nhận ổ. Đây là bằng chứng trực tiếp cho trường hợp v1 chỉ chấp nhận giá trị `Whole=true` từ plist nên bỏ sót, không phải người dùng chưa cắm USB. Máy đọc báo cáo là MacBook Air; dữ liệu log trên USB, nếu có, mới là dữ liệu của lượt boot iMac.

| Hạng mục đọc từ USB | Kết quả / giới hạn |
|---|---|
| Protective MBR | Chữ ký đúng, mục 0xEE phủ đúng dung lượng thiết bị |
| GPT chính và dự phòng | Header/table CRC hợp lệ, hai bảng khớp, bản dự phòng ở đúng cuối USB |
| Phân vùng EFI | ESP FAT16 32 MiB; hai bản FAT khớp nhau; kết quả này chưa thay thế kiểm tra toàn bộ LFN/thư mục bằng fsck |
| Bộ nạp fallback x64/IA32 | Đúng kiến trúc và EFI Application; hash khớp GRUB trực tiếp của Normal test 1 sau khi bỏ Secure Boot Support |
| Ứng dụng Normal | `/ventoy/ventoy_x64.efi`, 86.016 byte, x64 EFI Application; hash khớp bản đã build |
| Boot log | `/booPhan-BootLog.txt` không có; không thấy log rEFInd, phù hợp đường boot trực tiếp hiện tại |

Đối chiếu hash với proof của gói `627d9d6` (EFI giữ nguyên từ `5d3cd48`):

- `BOOTX64.EFI`: `1e3727163e2eb2f122b7393f5324b7134c13c0aa6ff7a6244ec92275c635c4c2`, khớp `grubx64_real.efi` trong gói hỗ trợ Secure Boot.
- `BOOTIA32.EFI`: `307f850b687d72f9124e94661d876d2a74278f37c10b0eccd7a02e7d8b1c3355`, khớp `grubia32_real.efi`.
- `ventoy_x64.efi`: `84c6e926b26581c6221bb292100bfba7fc308421b0d0c1ac6e56448facf7eda0`.

**Khoanh vùng sau khi có báo cáo:** đã loại được nhầm ba binary được đối chiếu/ghi thiếu các tệp đó trong lượt này. Chuyển console và LoadImage đã qua theo ảnh; không có E01 và không có file boot log. Tập trung kiểm tra lời gọi StartImage, phần khởi tạo trước `VentoyEfiMain`, và `Print` đầu hàm. Chưa xác định lỗi nằm ở firmware hay ở đoạn khởi tạo/xuất console; không suy diễn đã tới đọc ISO/WIM hoặc Windows. Không yêu cầu người dùng cài lại, đổi GPT/MBR, tạo USB phụ hoặc chạy thêm lượt boot chỉ để lặp lại dữ liệu hiện có.

**Bước nghiên cứu tiếp theo đã ghi, chưa triển khai/build:** kiểm tra entry PE và khởi tạo thư viện trước hàm chính; nếu cần gói chẩn đoán tiếp, đặt mốc thực sự trước constructor và hai phía của lần xuất console đầu tiên, không chỉ dùng `Print` trong hàm chính làm bằng chứng entry. Mốc đầu phải dùng `SystemTable` truyền vào và đường console tối thiểu, có kiểm tra con trỏ/trạng thái; không dùng cổng debug chỉ dành cho QEMU trên iMac. Giữ Normal, giữ bố cục/icon đã được duyệt, tách mọi thay đổi thử nghiệm và chỉ đưa vào sản phẩm khi có bằng chứng/kiểm thử tương ứng.

**Icon volume còn thiếu, khác với icon Option đã được duyệt:** vùng dữ liệu không báo tệp icon hỗ trợ ở các đường dẫn chuẩn đã kiểm tra, và FinderInfo xattr không có. ESP có `.VolumeIcon.icns` nhưng chưa có root AppleDouble `._.`; ICNS hash `3708844cfd900995c5d8f491c5c3ca8c9d6338344c4de621557e197ffcbf2c6c` khớp bộ `ICON/VolumeRoot`, chưa phải `ICON/BootVolumeRoot`. Lưu bằng chứng này cho đợt hoàn thiện tự áp dụng hai icon. Khi điều chỉnh asset/metadata, phải kiểm tra lại icon Option đã được duyệt, không đổi đồng loạt làm mất phần đã đạt.

Lượt này chỉ phân tích và lưu kết quả/checklist; chưa sửa EFI/bộ cài, chưa build hoặc push/upload GitHub. Báo cáo ZIP gốc và ảnh cá nhân không được đưa vào repo; chỉ lưu kết luận kỹ thuật cần để tiếp tục.

## Bằng chứng mới

Ảnh `IMG_3149.HEIC` hiện nền Ventoy, dòng phiên bản 1.0.1 và hai thông báo:

- `booPhan: preparing Windows ISO (Normal/WIMBOOT selection unchanged)`
- `booPhan: starting Normal EFI`

Dòng sau nằm ngay trước lệnh GRUB `chainloader .../ventoy_x64.efi`, sau `vt_windows_chain_data` và `ventoy_acpi_param`. Vì vậy lượt này đã qua bước chuẩn bị chain của ISO. Ảnh chưa phân biệt máy treo trong LoadImage, preboot hook, StartImage, phần khởi tạo EFI hoặc trước khi màn hình đổi; không kết luận đã vào Windows hay đã đọc boot.wim.

ISO người dùng để ở gốc phân vùng `ファン`. Máy phát triển có bản sao trên Desktop; chưa so hash trực tiếp với USB đích vì USB không gắn tại môi trường phát triển. Bản sao dài 1.029.810.176 byte, SHA-256 `62c0e3120c2dddcd23dab12544f51f3bb022bb35f40badf4b9fc1b09efb7f39d`; có mục El Torito EFI và bootx64.efi x64. EFI trong bản sao có SHA-256 `b5632b54120f887ec3d1f1f405ad75c71a2c066ddb34e54efa374c4f7190b2c1`. Cùng ISO từng chạy Normal trên HP; WIMBOOT từng vào WinPE trên iMac. Điều này thu hẹp lỗi nhưng không chứng minh nhánh Normal tương thích firmware Apple.

## Giữ nguyên 1.0.1 và nền thử

- Giữ nguyên tag/release `v1.0.1`, commit `c314a10b89a11bd5f186bc30167af1f520adaf39`; không ghi đè EXE/tag hay đổi thành bản thử 1.0.0.
- Nhánh `test-1.0.0-imac-normal` xuất phát từ `3446e15`, nguồn hotfix 1.0.0 đã được gộp trong build `2ae24b1`. Đây là quay về nền 1.0.0 thật, không chỉ đổi số phiên bản 1.0.1.
- Giữ `VERSION=1.0.0`, nhưng tên gói có `normal-test1` và commit; menu nhận diện `Normal test 1`. Không tuyên bố đây là bản ổn định.
- Không mang sang thử nghiệm ép driver ISO cho Apple của 1.0.1 hoặc toàn bộ thay đổi đọc BlockIO mới cùng lúc. Giữ các bản sửa FAT/ESP của nền 1.0.0 và kiểm thử dữ liệu; nhập lại giới hạn xả phím 32 lần. Đây là thay đổi có chủ đích để phép thử ít biến hơn, không phải khẳng định các bản sửa 1.0.1 là sai.

## Thay đổi có căn cứ

Windows Normal cũ chưa gọi `ventoy_cli_console` trước bàn giao EFI, trong khi WIMBOOT và Linux Normal có gọi. Bản thử giải phóng gfxterm và dùng console trước chuẩn bị/chainload Windows Normal. Vẫn đọc ISO theo block, không chép WIM/ISO vào RAM, không tự chọn WIMBOOT.

Không gọi `boot` khi tạo chain hoặc `chainloader` thất bại; WIMBOOT trả về sẽ không rơi tiếp xuống Normal. Giữ mốc cuối trên màn hình khi EFI trả về lỗi và chuyển đúng trạng thái lỗi về GRUB. Thêm mốc màn hình trước/sau hàm firmware, để không phụ thuộc log tệp vốn chỉ có sau khi EFI chạy và mở được FAT. Chưa xác nhận thay console khắc phục được treo trên iMac thật.

## Đọc kết quả một lượt thử

1. Dùng cổng USB đã biết hoạt động, giữ cùng USB và ISO. Với bản thử unsigned này dùng Secure Boot Support OFF như phép thử trước; không đổi chính sách bảo mật firmware.
2. Update bằng đúng gói `1.0.0-normal-test1-<commit>`, không Install để lấy log. Xác nhận menu mới có booPhan và Normal test 1; chọn ISO, Normal.
3. Nếu còn treo, chụp toàn màn hình gồm **dòng BP cuối cùng**. Nếu màn hình chuyển sang Windows/WinPE, ghi lại mốc hoặc thông báo Windows. Chạy bộ thu log macOS sau khi khởi động lại để lấy boot log/hash; không tạo USB phụ trước.

| Mốc cuối | Khoảng cần điều tra tiếp |
|---|---|
| BP-GRUB 00, chưa 01 | Chuyển gfxterm sang console firmware chưa xong |
| G10 read EFI, chưa G20 | Đọc ứng dụng EFI từ ESP/cấp phát/chuẩn bị PE trước LoadImage |
| G20, chưa G21 | Firmware LoadImage chưa trả về |
| G21 thành công, chưa G30 | Xử lý sau LoadImage hoặc các hook GRUB trước callback boot |
| G30, chưa E01 | StartImage, constructor của ứng dụng, hoặc console chưa in được mốc entry |
| E02, chưa E03 | Ghi log/thu thông tin nền tảng ban đầu; chưa tới đọc ISO |
| E04, chưa E05 | Reset/xả hàng đợi bàn phím; giới hạn số lượt đọc không chặn được một hàm firmware tự treo |
| E06, chưa E07 | Phân tích chain/kiểm tra thiết bị |
| E08, chưa E09 | Tìm/đọc USB vật lý |
| B10/B20/B30/B40 thiếu dòng trả về tương ứng | Cài protocol hoặc kết nối driver firmware ở bước tương ứng |
| E12 rồi log `ban_giao_efi_bat_dau` | Đã tới nhánh nạp EFI trong ISO; xem tên file và trạng thái trong log |

Mốc màn hình không được lưu tự động trước khi hệ thống tệp hoạt động. Nếu firmware tự treo trong một hàm, thêm timeout bên ngoài lời gọi đồng bộ đó không thể bảo đảm lấy lại quyền điều khiển. Bởi vậy ảnh dòng cuối và báo cáo sau reboot đều cần thiết.

## Logo/theme và yêu cầu giao diện

Ảnh thật xác nhận 1.0.1 chưa đạt nhận diện boot menu. Nhánh thử có theme boot booPhan tối, logo nguồn riêng và ghi công upstream, được kiểm tra trực tiếp trong ảnh FAT đóng gói. Các icon volume trên Windows/macOS, kích thước logo footer 1,5 lần Refresh, liên kết ẩn phucduckhanh và câu YES ngắn vẫn là tiêu chí chưa nghiệm thu; xem `yeu-cau-ban-tiep-theo.md`. Không coi có file icon là đã hiển thị đúng.

## Kiểm chứng

15 kiểm thử, gồm xác nhận YES đủ tám kiểu hoa/thường và chỉ một hộp xác nhận xóa: mã tạo/cập nhật GPT và FAT cũ; thực thi hàm menu thật với console/chainload/boot được mô phỏng để kiểm tra thứ tự và xử lý lỗi; biên dịch hàm xả phím thật với firmware giả luôn trả thành công, giới hạn thời gian tiến trình kiểm tra. Khi build, kiểm tra config/theme/logo và chuỗi entry mới trong EFI từ ảnh FAT thật, chuyển bộ nạp trực tiếp và chạy fsck FAT. Kiểm thử và build thành công không thay thế kết quả Normal trên iMac.

Nguồn mô tả các giao thức console: [UEFI 2.10, Console Support](https://uefi.org/specs/UEFI/2.10/12_Protocols_Console_Support.html). Nhận định khác biệt Normal/WIMBOOT ở trên dựa trên mã nguồn booPhan, là giả thuyết cần kiểm tra trên thiết bị.

## Bộ thu log đi kèm

Gói `booPhan-Normal-Logs-Mac.zip` chỉ thu log, không chứa chương trình xóa/tạo USB phụ. Có binary universal Intel/arm64 và mã nguồn. Chạy bấm đúp sau khi quay lại macOS. 19 kiểm thử local đã qua khi tính thêm bốn ca kiểm tra bộ đọc GPT/FAT/EFI/log trên ảnh thường; binary Intel cũng đã chạy qua Rosetta và giữ nguyên hash đầu vào. Xem [phạm vi và giới hạn](../../tools/macos-diagnostics/README.md).

### Sửa môi trường build

Lượt build 00474bc đã biên dịch được EFI/GRUB/IPXE; dừng ở CLI vì gọi `mips64el-linux-musl-gcc` không có trong môi trường. Dùng lại cấu hình `mips-linux-gnu-gcc`/strip đã xác minh ở 1.0.1 và bật fail-fast trong script CLI/FAT. Đây là sửa công cụ build, không nhập lại thay đổi firmware Normal của 1.0.1. Kho artifact Actions đầy nên các gói/log thử được lưu trong draft release riêng theo commit; không thay file/tag 1.0.1.

### Phép thử máy ảo bổ sung

Chuẩn bị `tests/uefi_normal_smoke.py` và workflow EFI regression với input `normal_payload`: dựng USB GPT/FAT trên **tệp ảnh thường**, dùng OVMF/QEMU, ISO tổng hợp và EFI nhỏ ghi mốc riêng rồi chủ động trả EFI_ABORTED. Thu ảnh menu/Normal và log sau khi VM dừng. Không ghi thiết bị vật lý hoặc dùng/upload ISO Socola. Phép thử này kiểm tra bàn giao Normal tới EFI và theme thực tế trong OVMF; không chứng minh Apple firmware hoặc đường vá WIM của Windows đã chạy. Chỉ ghi PASS khi đọc được mốc từ EFI trong ISO.

Lượt f29b009 đã build/đóng gói thành công nhưng token CI bị GitHub trả 403 ở thao tác tạo release. Chưa khẳng định nguyên nhân chính sách cụ thể từ riêng mã 403. Chuẩn bị draft bằng tài khoản đã được phép đẩy repo trước khi dispatch, kiểm tra CI đọc được draft ngay đầu job và cache ZIP theo đúng commit trước khi chuyển tệp. Không dùng token rộng hơn trong workflow, không sửa thiết lập bảo mật của repo để xử lý lỗi này.

### Kết quả OVMF đầu tiên và sửa asset

Lượt 47067651013 đã vào menu booPhan và log tới `ban_giao_efi_bat_dau` của EFI trong ISO tổng hợp, nhưng chưa đọc được marker của probe nên chưa coi là PASS. Ảnh menu thật phát hiện logo gốc 1254 px che danh sách ISO dù theme đặt khung 128 px. Chuẩn bị bitmap 128 px trước khi nạp; repack riêng asset vào ảnh FAT, kiểm tra hash toàn bộ 14 EFI giữ nguyên, đọc lại PNG và chạy fsck cả ảnh hỗ trợ Secure Boot lẫn ảnh GRUB trực tiếp. Firmware tiếp tục dùng nguyên byte từ build 5d3cd48.

### Nghiệm thu gói thử 627d9d6

- Build firmware + MSVC/NSIS + ảnh FAT từ 5d3cd48: [47063389125](https://github.com/phucduckhanh/booPhan/actions/runs/47063389125), thành công; 19 kiểm thử.
- Repack duy nhất PNG menu 128 px, hash 14 EFI giữ nguyên; fsck cả ảnh hỗ trợ Secure Boot và ảnh GRUB trực tiếp, build Windows mới: [47071184518](https://github.com/phucduckhanh/booPhan/actions/runs/47071184518), thành công.
- OVMF probe đã vào EFI trong ISO và trả EFI_ABORTED có chủ đích; log ghi `efi_tra_quyen_dieu_khien` và `ung_dung_efi_ket_thuc` với Aborted: [47072564836](https://github.com/phucduckhanh/booPhan/actions/runs/47072564836), thành công. Đây là kiểm tra Windows-dispatch/unknown-image Normal tới EFI tổng hợp; chưa chạy đường vá WIM/Windows thật.
- Ảnh menu thật xác nhận logo ở đầu trang, không che danh sách ISO. Khi OVMF chuyển VGA sang text mode trong môi trường headless, ảnh chụp có thể là 1 px; dùng boot log và marker debug của probe để kiểm tra phần đó.
- Tệp cuối: `booPhan-1.0.0-normal-test1-627d9d6-Windows.exe`, 21.757.435 byte, SHA-256 `b77167573975444ec5fe3055ed49f1e3550995d902fb0b4035f9b68fd00e5188`.
- Giữ nguyên 1.0.1/tag c314a10. Lỗi Normal trên iMac thật vẫn chờ thử lại; không đánh dấu đã khắc phục chỉ từ máy ảo.

Nguồn xác minh cơ chế console trong tar GRUB dùng để build: `grub-core/term/efi/console.c` khởi tạo console bằng `grub_efi_set_text_mode(1)`; `grub-core/term/gfxterm.c` gọi `grub_video_restore()` khi kết thúc gfxterm. Đây là căn cứ cho phép thử chuyển console, chưa phải bằng chứng nguyên nhân trên firmware Apple.
