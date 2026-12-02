# Yêu cầu hoàn thiện cho bản booPhan tiếp theo

> **Cập nhật cuối 02/12/2026:** người dùng xác nhận USB booPhan gốc đã hiện EFI Boot trên iMac Late 2015 và vào thẳng menu booPhan, không qua rEFInd. USB phụ ghi ảnh EFI Probe không hiện. Với cùng `Socola's Boot.ISO`, Normal treo khi màn hình vẫn ở menu; WIMBOOT vào được môi trường boot. Cùng ISO chạy Normal trên HP Pro SFF 400 G9. Đây là lỗi ở đường Normal sau khi đã vào menu; không còn được mô tả là USB gốc hoàn toàn không được firmware nhận. Kết quả cũ bên dưới là lịch sử, không phải trạng thái hiện tại.

> **Bản 1.0.1 đang triển khai/build:** giữ Normal mặc định; sửa căn chỉnh và báo lỗi đọc UEFI, dùng driver ISO/UDF đi kèm trên firmware Apple cho Windows Normal, giới hạn việc xả phím; đưa lại một hộp YES không phân biệt hoa/thường, logo riêng hai phân vùng và đường dẫn ESP `booPhan`. Chưa xác nhận Normal đã chạy thành công trên iMac thật với bản mới. Không dùng kết quả kiểm tra mã/ảnh đĩa để thay thế phép thử đó.


Ghi nhận ngày 02/12/2026. **Trạng thái: người dùng đã yêu cầu triển khai và build.** Các mục dưới đây là tiêu chí nghiệm thu; chỉ đánh dấu phần cứng đã đạt sau khi thử bản mới.

## Một lần xác nhận xóa bằng YES

- Giữ bước nhập từ `YES` để xác nhận thao tác làm mất dữ liệu: cài mới, cài lại hoặc xóa booPhan.
- So sánh không phân biệt hoa/thường: `yes`, `YES`, `Yes`, `yEs`, `YeS`, `yES`, `YEs`, `yeS` đều được chấp nhận.
- Chỉ đúng từ YES mới xác nhận; chuỗi rỗng, `y` hoặc từ khác không được coi là đồng ý.
- Cùng một hộp thoại phải có tên/model/dung lượng ổ đích, cảnh báo sẽ xóa dữ liệu, ô nhập YES và nút xác nhận/hủy.
- Sau khi nhập hợp lệ và xác nhận, tiến hành thao tác. Bỏ các hộp hỏi lại lần hai kiểu “sẽ xóa dữ liệu, bạn chắc chắn chưa?”. Không thay bước nhập YES bằng riêng một nút Yes/No.
- Thao tác Update giữ vùng ISO cần được phân biệt với thao tác xóa/cài lại; không hiển thị lời cảnh báo sai rằng Update luôn xóa dữ liệu người dùng.

**Khác biệt với hotfix đã gửi:** file `booPhan-1.0.0-2ae24b1-Windows.exe` hiện chỉ giữ một cảnh báo Yes/No; chưa thực hiện yêu cầu giữ ô nhập YES nêu trên. Bản sau cần đưa lại hộp nhập YES, nhận mọi kiểu hoa/thường và loại bỏ các cảnh báo lặp phía sau.

## Mặc định để giảm số lần tinh chỉnh

| Hạng mục | Mặc định đề xuất cho cài mới | Cách xử lý cấu hình đã có |
|---|---|---|
| Bảng phân vùng | GPT, ưu tiên UEFI | Giữ MBR như lựa chọn tương thích Legacy/CSM; Update không tự đổi MBR/GPT. |
| Bộ nạp | Ưu tiên UEFI x64 cho nhóm Intel/AMD hiện tại; có đúng tệp fallback EFI | Đọc đúng kiến trúc và cấu hình USB; không coi x64 bao phủ ARM hoặc Apple silicon. |
| Secure Boot Support | Bật mặc định cho USB đa máy | Cho phép lựa chọn bộ nạp trực tiếp khi cần; không tự thay chính sách Secure Boot trong firmware máy. |
| Vùng ISO/dữ liệu | NTFS theo cấu hình dự án, hỗ trợ tệp ISO lớn | Giữ vùng dữ liệu và vị trí phân vùng trong Update. |
| Phân vùng boot | ESP, FAT hợp lệ; áp dụng bản sửa LFN và đồng bộ các bảng FAT16 | Không ép FAT32 lên ảnh 32 MiB; thay đổi dung lượng/định dạng phải sửa đồng bộ và kiểm thử cập nhật USB cũ. |
| Lựa chọn người dùng | Dùng mặc định hợp lý ở lần đầu | Lưu lựa chọn đã đổi và nạp lại cấu hình đúng; giảm việc phải chọn lại trong các lần dùng sau. |

Đây là cấu hình mục tiêu cho bản sau, không phải kết quả đã thử thành công trên mọi máy. Cần xác nhận cả cài mới, cài lại và Update từ các USB đang dùng cấu hình cũ.

## Giao diện bộ cài: bản quyền, logo và liên hệ

- Bổ sung phần thông tin bản quyền/ghi công và giấy phép trong giao diện cài đặt.
- Ghi rõ booPhan do `phucduckhanh` phát triển/duy trì; nêu nền tảng Ventoy của longpanda và giấy phép GPL-3.0-or-later. Giữ các thông báo bản quyền gốc trong mã nguồn và thành phần đi kèm.
- Dòng ghi công đề xuất: **“booPhan — phucduckhanh • Dựa trên Ventoy (longpanda) • GPL-3.0-or-later”**. Đối chiếu nội dung bản quyền chính xác của từng thành phần trước khi phát hành.
- Thêm logo booPhan ở góc dưới, cạnh khu vực liên hệ đang có `t.me`. Dùng bộ nhận diện hiện có, như `ICON/VolumeRoot/booPhan.ico` hoặc `booPhan.png`.
- Phần liên hệ bên trái hiển thị đầy đủ **`https://t.me/phucduckhanh`**, không rút thành `t.me/` hoặc làm mất tên tài khoản.
- Link có thể bấm và mở đúng `https://t.me/phucduckhanh` trong ứng dụng/trình duyệt mặc định.
- Bố trí footer đủ rộng để không cắt link, logo hoặc bản quyền; không che nút thao tác và thanh tiến trình. Kiểm tra DPI 100%, 125%, 150%, 200% và các ngôn ngữ được hỗ trợ.

## Hai logo riêng cho hai phân vùng, hiển thị trên Windows và macOS

- Người dùng báo logo volume vẫn chưa hiện như đã thống nhất. Yêu cầu áp dụng cho **cả phân vùng dữ liệu/ISO và phân vùng EFI booPhan**, ngoài logo trong giao diện bộ cài.
- **Hai logo riêng, đã được người dùng làm rõ:** phân vùng dữ liệu/ISO dùng bộ `ICON/VolumeRoot`; phân vùng EFI booPhan dùng bộ `ICON/BootVolumeRoot`. Giữ riêng đúng ảnh nguồn và độ trong suốt của từng bộ.
- Với mỗi logo, chuẩn bị đầy đủ `autorun.inf`, `booPhan.ico`, `.VolumeIcon.icns` và ảnh nguồn tại vị trí cần thiết trên volume tương ứng. Logo giữa hai phân vùng khác nhau; các định dạng ICO/ICNS trên cùng một phân vùng phải xuất phát từ đúng logo của phân vùng đó.
- Kiểm tra mã hiện tại có bước đưa icon vào ảnh FAT trong `INSTALL/ventoy_pack.sh`; chưa tìm thấy bước tương ứng chép bộ icon vào vùng dữ liệu trong các đường cài/cập nhật Windows và Linux đã rà soát. Có asset trong repo hoặc trong một ảnh EFI chưa đáp ứng yêu cầu hiển thị trên cả hai phân vùng.
- `ICON/VolumeRoot` và `ICON/BootVolumeRoot` hiện có PNG/ICNS khác hash là phù hợp với hai bộ riêng; không thay thế hai bộ bằng cùng một logo. Bước đóng gói ảnh EFI hiện lấy `ICON/VolumeRoot`, cần chuyển sang đúng `ICON/BootVolumeRoot` trong bản sau.
- Hoàn thiện cả cài mới và Update USB cũ, giữ ISO/cấu hình người dùng. Kiểm tra tệp ẩn `.VolumeIcon.icns` cũng được đóng gói và chép đúng; rà soát metadata/cách nhận icon trên macOS.
- **Tiêu chí bắt buộc:** cả hai logo phải hiển thị đúng trên **Windows Explorer và macOS Finder** của các phiên bản hệ điều hành được công bố hỗ trợ. Nghiệm thu đủ bốn trường hợp: dữ liệu trên Windows, EFI trên Windows, dữ liệu trên macOS, EFI trên macOS; chủ động gắn EFI khi kiểm tra vì phân vùng này không tự hiện mặc định.
- Bộ cài tự chép đúng bộ icon và thiết lập metadata/cấu hình hiển thị phù hợp trong Install/Update; người dùng không phải chạy Terminal hoặc chép icon thủ công cho quy trình sử dụng thông thường. Kiểm tra cả USB mới và USB nâng cấp, sau tháo/cắm lại, đồng thời rà soát cache icon.
- Xác nhận bằng hiển thị thực tế, ghi phiên bản hệ điều hành và chính sách icon đang dùng. Nếu hệ điều hành/chính sách chưa hiển thị thì yêu cầu chưa đạt trên cấu hình đó; không đánh dấu xong chỉ dựa trên tên tệp hoặc icon của file EXE. Tách kiểm tra icon trong Startup Manager vì firmware có cách hiển thị riêng.

## Thư mục ventoy còn hiện trên phân vùng booPhan

- Người dùng báo phân vùng booPhan vẫn có thư mục `ventoy`; ghi nhận phần nhận diện này chưa được hoàn thiện.
- Thư mục đang chứa dữ liệu bộ nạp và được tham chiếu bằng đường dẫn cố định: `INSTALL/grub/grub.cfg` dùng `/ventoy/ventoy.cpio`, `ventoy_wimboot.img`, `ventoy_vhdboot.img`; mã GRUB còn tìm `/ventoy/ventoy_efiboot.img.xz` và cấu hình `/ventoy/ventoy.json`.
- Nếu đổi thư mục hiển thị sang `booPhan`, phải đổi đồng bộ đường dẫn trong GRUB, thành phần EFI, plugin, đóng gói, bộ cài Windows/Linux và tài liệu; duy trì đọc cấu hình USB cũ hoặc có bước chuyển cấu hình rõ ràng. Không đổi tên/xóa riêng thư mục trên USB hiện có vì có thể làm hỏng boot/plugin.
- Thử cài mới, Update từ USB cũ, vào menu, khởi động ISO và tải plugin trước khi phát hành. Việc thay tên sản phẩm không thay thế các ghi công/bản quyền Ventoy cần giữ.

## Tương thích máy đời mới và duy trì về sau

Mục tiêu là dùng được với cấu hình mặc định trên các nhóm máy đã công bố, hạn chế việc phải đổi bảng phân vùng hoặc tắt Secure Boot thủ công. Không cam kết mọi máy chưa ra mắt sẽ hoạt động chỉ dựa vào mặc định GPT/Secure Boot Support.

- Cập nhật shim/bộ nạp ký số phù hợp Microsoft UEFI CA 2023; duy trì kiểm tra máy chỉ tin CA 2011 và máy chỉ tin CA 2023 theo chuỗi ký thực tế. Một bộ nạp được CA 2011 ký không tự được máy chỉ tin CA 2023 chấp nhận, và ngược lại.
- Kiểm tra trạng thái thu hồi dbx/SBAT cùng chữ ký; nút Secure Boot Support bật không thay thế việc kiểm tra chuỗi tin cậy.
- Thử PC Intel/AMD UEFI hiện đại với Secure Boot bật theo thiết lập OEM, USB-A/USB-C và bộ điều khiển USB khác nhau. Ghi rõ mọi thao tác cài khóa/chỉnh firmware nếu vẫn bắt buộc.
- Tách kiểm thử UEFI x64, Legacy/CSM và các kiến trúc khác. Mac Intel có T2 và Apple silicon là các nhóm riêng; không suy rộng kết quả iMac 2015 sang các nhóm đó.
- Duy trì kiểm thử FAT: LFN/SFN qua ranh giới sector/cluster, các bản FAT16 khớp nhau, hash EFI trước/sau chuyển bộ nạp, `fsck.fat` và kiểm tra macOS.
- Biên dịch lại các công cụ/GUI có chứa thư viện FAT đã sửa; không chỉ sửa nguồn rồi tiếp tục phát hành binary dựng sẵn cũ.

## Điều kiện xác nhận trước bản phát hành sau

| Nhóm máy | Trạng thái hiện tại / yêu cầu tiếp theo |
|---|---|
| HP Pro SFF 400 G9 Desktop PC | Người dùng đã báo dùng ổn; cần lưu thêm bản build, firmware, Secure Boot và ISO của từng lượt thử. |
| iMac Late 2015 | Hotfix `2ae24b1` vẫn không hiện với cả shim và GRUB trực tiếp (USB gốc đã xác minh hash/GPT và có kiểm tra FAT mã 0). USB thứ hai cài cùng cấu hình cũng không hiện theo báo cáo, trong khi USB khởi động khác vẫn hiện. Đã chuẩn bị ảnh chẩn đoán EFI độc lập với ESP đầu ổ FAT32 256 MiB/rEFInd; chưa thử ảnh này trên iMac, chưa khắc phục. |
| PC UEFI Intel/AMD đời mới | Cần có máy/model/firmware cụ thể; thử cài mới và Update, Secure Boot, bộ nạp CA 2023 và các ISO trong phạm vi hỗ trợ. |

Chỉ ghi “đã xác nhận” khi có kết quả trên tổ hợp máy + firmware + bản build + chế độ boot cụ thể. Xem [báo cáo phần cứng](ket-qua-thu-phan-cung.md) và [kiểm tra ảnh boot iMac](kiem-tra-anh-boot-imac.md).

Nguồn kỹ thuật cho kế hoạch chứng thư: [Microsoft — Secure Boot 2023 Certificate Transition Guidance](https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/linux-distribution-guidance-handling-2023keys?view=windows-11).
