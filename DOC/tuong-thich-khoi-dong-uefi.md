# Tương thích khởi động UEFI của booPhan

> **Cập nhật cuối 02/12/2026:** người dùng xác nhận USB booPhan gốc đã hiện EFI Boot trên iMac Late 2015 và vào thẳng menu booPhan, không qua rEFInd. USB phụ ghi ảnh EFI Probe không hiện. Với cùng `Socola's Boot.ISO`, Normal treo khi màn hình vẫn ở menu; WIMBOOT vào được môi trường boot. Cùng ISO chạy Normal trên HP Pro SFF 400 G9. Đây là lỗi ở đường Normal sau khi đã vào menu; không còn được mô tả là USB gốc hoàn toàn không được firmware nhận. Kết quả cũ bên dưới là lịch sử, không phải trạng thái hiện tại.

> **Bản 1.0.1 đang triển khai/build:** giữ Normal mặc định; sửa căn chỉnh và báo lỗi đọc UEFI, dùng driver ISO/UDF đi kèm trên firmware Apple cho Windows Normal, giới hạn việc xả phím; đưa lại một hộp YES không phân biệt hoa/thường, logo riêng hai phân vùng và đường dẫn ESP `booPhan`. Chưa xác nhận Normal đã chạy thành công trên iMac thật với bản mới. Không dùng kết quả kiểm tra mã/ảnh đĩa để thay thế phép thử đó.


Tài liệu này xác định cấu hình hợp lý để hướng tới iMac Intel Late 2015, PC cũ còn BIOS/CSM và bo mạch chủ UEFI mới. Không thể bảo đảm mọi ISO khởi động trên mọi firmware chỉ bằng một lựa chọn MBR/GPT hay một công tắc Secure Boot. Cần tách khả năng firmware chạy booPhan khỏi khả năng booPhan khởi chạy từng ISO.

## Kết luận cấu hình

| Hạng mục | Mặc định đề xuất | Lựa chọn tương thích bổ sung |
|---|---|---|
| Kiểu bảng phân vùng USB | GPT | MBR cho máy BIOS/CSM cũ đã kiểm chứng |
| Phân vùng khởi động | EFI System Partition, FAT16 32 MiB hiện có, có `EFI/BOOT/BOOTX64.EFI` | FAT32 cần kích thước/định dạng phù hợp và sửa đồng bộ đường cài/cập nhật; Legacy có bộ nạp riêng |
| Phân vùng ISO/dữ liệu | NTFS theo yêu cầu dự án | Định dạng khác chỉ khi người dùng chọn và đã kiểm tra trên cả Windows/macOS |
| Secure Boot | Chuỗi ký số phải được cập nhật, xác nhận theo CA mà firmware tin cậy | Hướng dẫn tắt Secure Boot chỉ như phương án khắc phục có giải thích rủi ro |
| Kiến trúc chung cho iMac 2015 và PC hiện đại | UEFI x64 | Bản EFI x86/ARM là bản riêng, không dùng chéo kiến trúc |

**Lý do chọn GPT:** iMac Intel và PC UEFI hiện đại phù hợp với GPT/ESP; GPT cũng không bị giới hạn bốn phân vùng chính và giới hạn dung lượng 2 TiB của MBR. UEFI có thể xử lý thiết bị theo GPT hoặc MBR, nhưng firmware và hệ điều hành đích có khác biệt triển khai. GPT là cấu hình mặc định phù hợp hơn cho USB đa dụng hướng tới UEFI; MBR vẫn nên được giữ như một chế độ cài riêng cho máy BIOS/CSM cũ. Không nên tạo hybrid MBR như cách “bao phủ mọi máy” vì làm cấu trúc đĩa khó dự đoán và khó bảo trì.

**Tình trạng mã nguồn:** cấu hình mới của bộ cài Windows GUI/CLI, Linux GUI/CLI và môi trường LiveCD mặc định GPT; người dùng vẫn chọn được MBR cho Legacy/CSM. Hồ sơ cấu hình cũ đã lưu MBR tiếp tục được tôn trọng. Cần kiểm tra cả lượt cài mới lẫn cập nhật để bảo đảm phân vùng boot GPT giữ loại ESP. Mã nguồn GTK/WebUI dùng chung phần tạo GPT, nhưng các tệp GUI Linux dựng sẵn cần được biên dịch lại riêng; pipeline đóng gói hiện chỉ tự dựng lại WebUI. Không coi thay đổi mã nguồn là kết quả đã chạy trên USB thật.

Ảnh boot hiện có kích thước 32 MiB và được tạo bằng FAT16. UEFI cho phép FAT16 trên thiết bị tháo rời; không kết luận FAT16 gây lỗi chỉ vì Startup Manager không hiện USB. Không chỉ đổi `mkfs.vfat -F 16` thành `-F 32` trên ảnh 32 MiB: số cluster có thể không đạt ngưỡng FAT32. Tăng dung lượng cần sửa đồng bộ các bộ cài, GRUB, EFI và bảo vệ đường cập nhật USB 32 MiB cũ.

## Secure Boot: tình trạng cần xử lý trước khi tuyên bố hỗ trợ máy mới

Secure Boot xác thực chữ ký của từng EFI trước khi chạy; đây không phải lựa chọn bảng phân vùng. Bật hỗ trợ Secure Boot trong bộ cài booPhan không đồng nghĩa với việc mọi bo mạch chủ đều tin chuỗi ký số đó, cũng không làm Secure Boot của firmware tự bật/tắt.

Đã kiểm tra chữ ký PE của `INSTALL/EFI/BOOT/BOOTX64.EFI` trong repo: đây là shim có chứng thư phát hành Microsoft với issuer **Microsoft Corporation UEFI CA 2011**. Microsoft thông báo quy trình ký UEFI chuyển sang các CA 2023 từ ngày 26/06/2026. Theo hướng dẫn Microsoft, shim chỉ ký bởi CA 2011 không khởi động được trên thiết bị chỉ tin CA 2023; chiều ngược lại cũng vậy nếu firmware chỉ tin CA 2011. Một số firmware tin cả hai, nhưng không thể giả định điều đó cho mọi bo mạch chủ mới. Mã nguồn installer hiện đặt hỗ trợ Secure Boot bật mặc định; điều đó không khắc phục khác biệt CA nói trên.

Do đó, trạng thái hiện tại **chưa đủ cơ sở để cam kết Secure Boot hoạt động trên mọi PC mới**. Cần có bộ nạp được ký qua quy trình tin cậy phù hợp với CA 2023, kiểm tra việc duy trì tương thích với máy chỉ có CA 2011, cập nhật các thành phần bị thu hồi trong DBX/SBAT, rồi thử trên firmware thật. Không thể khắc phục chênh lệch CA bằng cách tự ký EFI bằng khóa của dự án: firmware không có khóa công khai đó trong cơ sở tin cậy.

Trên iMac Late 2015, Apple xác định chính sách Secure Boot của Startup Security Utility chỉ áp dụng cho máy Mac có chip T2. iMac Late 2015 không thuộc nhóm T2; vì thế mục tiêu boot USB của máy này là UEFI x64 và Startup Manager, không phải dựa vào Secure Boot kiểu T2 của Apple. Máy vẫn có thể bị giới hạn bởi firmware password. Chính sách cho phép boot ngoài trong Startup Security Utility của Mac T2 không áp dụng cho iMac 2015. Xem [phân biệt Secure Boot Support và Secure Boot firmware](../SecureBoot.md).

### Cách triển khai Secure Boot an toàn

1. Không đổi công tắc trong giao diện thành một lời hứa chung kiểu “tương thích mọi Secure Boot”. Hiển thị rõ trạng thái chứng thư/bản ký đang dùng và phạm vi đã kiểm tra.
2. Chuẩn bị, nếu quy trình ký cho phép, các chuỗi EFI cho cả hệ firmware chỉ tin CA 2011 và hệ chỉ tin CA 2023; nếu không thể cung cấp một chuỗi được cả hai chấp nhận, phát hành lựa chọn riêng và hướng dẫn chọn đúng mục EFI theo firmware.
3. Mặc định ưu tiên khởi động có Secure Boot khi chuỗi phù hợp đã được ký và xác nhận. Nếu chưa có bộ nạp CA 2023, ghi rõ giới hạn; không quảng cáo hỗ trợ Secure Boot trên máy mới chỉ dựa vào nút đang có.
4. Giữ phương án tắt Secure Boot để chẩn đoán, nhưng cảnh báo đây là giảm bảo vệ chuỗi khởi động và có thể bị chính sách của tổ chức chặn.
5. Secure Boot chỉ xác thực chuỗi EFI; nó không sửa lỗi chainload/Normal của ISO Windows, WinPE hay Linux.

## Đường boot UEFI và Legacy

- Mục tiêu iMac Late 2015 và PC x64 hiện đại: UEFI x64, ESP FAT và đường fallback `EFI/BOOT/BOOTX64.EFI`. Ảnh hiện tại dùng FAT16 32 MiB; khả năng nhận diện phải thử trên firmware thật. UEFI không chạy bộ nạp chéo kiến trúc.
- Mục tiêu máy cũ: BIOS/Legacy cần mã khởi động Legacy riêng. Nhiều bo mạch chủ mới không còn CSM, nên không thể lấy Legacy làm cấu hình mặc định.
- MBR/GPT mô tả cách chia đĩa, không tự quyết định máy chạy UEFI hay Legacy. Cần ghi rõ chế độ firmware của từng lượt thử.
- Phân vùng chính NTFS chứa ISO không nhất thiết được firmware đọc trực tiếp. Bộ nạp booPhan phải đọc phân vùng này sau khi firmware đã chạy EFI từ ESP FAT32.

## Boot ISO là lớp riêng

- **Khởi động booPhan:** firmware tìm và chạy bộ nạp EFI/Legacy trên USB.
- **Khởi động ISO sau khi chọn:** booPhan chuyển quyền điều khiển sang hệ điều hành trong ảnh. ISO có thể treo dù menu booPhan đã chạy bình thường; nguyên nhân có thể là cấu trúc ảnh, cách giả lập thiết bị hoặc firmware cụ thể.

Trong mã nguồn hiện tại, bộ xử lý Windows chỉ bật WIMBOOT khi người dùng chọn chế độ này hoặc bộ nhận diện đánh dấu ảnh không tương thích. Với lỗi treo Normal đã được báo, hướng hợp lý là đặt WIMBOOT mặc định cho Windows 10/11 chính thức và WinPE đã xác nhận tương thích, đồng thời giữ Normal làm phương án thay thế. WIMBOOT không phải giải pháp phổ quát cho mọi WinPE tùy biến.

Không thể tự chuyển Normal sang WIMBOOT sau khi ISO treo cứng: sau khi bàn giao quyền điều khiển, booPhan không còn cách phát hiện đáng tin cậy trạng thái treo. Hãy cho phép người dùng chọn lại chế độ sau khi khởi động lại và ghi log trước khi bàn giao.

## Ma trận xác nhận trước khi phát hành

Ghi lại model máy/bo mạch chủ, phiên bản firmware, GPT/MBR, UEFI/Legacy, USB/cổng/adapter, Secure Boot, CA tin cậy nếu biết, tên và SHA-256 ISO, Normal/WIMBOOT, bước cuối trong `booPhan-BootLog.txt`, kết quả và thời gian khởi động/treo.

| Nền tảng | Thiết lập cần thử | Nội dung thử |
|---|---|---|
| iMac Late 2015 | GPT và lượt đối chiếu MBR, UEFI x64, Startup Manager bằng Option/Alt, các cổng USB trực tiếp; ghi lại firmware password nếu có | Trước tiên xác nhận hiện USB và vào được menu; sau đó thử Windows 10/11, WinPE, Linux; bộ cài macOS tạo theo hướng dẫn Apple |
| Bo mạch chủ UEFI mới Intel/AMD | GPT, UEFI x64, Secure Boot bật; thử CA 2011, CA 2023 hoặc cấu hình OEM thực tế; thử USB-A/USB-C riêng | Cùng ISO chuẩn; thêm WinPE tùy biến thuộc phạm vi hỗ trợ |
| PC Legacy/CSM cũ | MBR, Legacy/CSM bật; thử riêng GPT Legacy nếu dự kiến hỗ trợ | ISO chỉ có BIOS boot và các công cụ cứu hộ |

Chỉ ghi “đã xác nhận” cho tổ hợp máy + firmware + kiểu phân vùng + CA Secure Boot + ISO + chế độ đã chạy thật. Cụm “hỗ trợ bo mạch chủ mới nhất” cần danh sách model/firmware, không thể suy ra chỉ từ việc mã nguồn có bộ nạp UEFI.

## Tài liệu tham khảo chính thức

- [Apple: thông số iMac Retina 5K 27-inch Late 2015](https://support.apple.com/en-vn/112035)
- [Apple: Startup Manager trên Mac Intel bằng Option/Alt](https://support.apple.com/en-us/102603)
- [Apple: chính sách Secure Boot của máy Mac Intel có chip T2](https://support.apple.com/guide/security/boot-process-sec5d0fab7c6/1/web/1)
- [UEFI Forum: Removable Media Boot Behavior, UEFI 2.10](https://uefi.org/specs/UEFI/2.10/03_Boot_Manager.html)
- [Microsoft Learn: chuyển chứng thư Secure Boot CA 2023 cho Linux và bootloader bên thứ ba](https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/linux-distribution-guidance-handling-2023keys?view=windows-11)
- [Microsoft Learn: yêu cầu Secure Boot cho thiết bị Windows 11 25H2 trở lên](https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/windows-secure-boot-key-creation-and-management-guidance?view=windows-11)
- [Microsoft Learn: bảng phân vùng UEFI/GPT](https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/configure-uefigpt-based-hard-drive-partitions?view=windows-11)
