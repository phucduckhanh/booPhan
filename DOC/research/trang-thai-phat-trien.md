> Hồ sơ lịch sử trước lần hoàn thiện 1.0.0. Trạng thái hiện hành: [checklist](../CHECKLIST.md), [triển khai](../DEPLOY.md), [kết luận nghiên cứu](../RESEARCH.md). Các câu hoãn triển khai/treo Normal bên dưới chỉ mô tả thời điểm ghi nhận.

# Trạng thái phát triển booPhan và cách tiếp tục

Cập nhật 03/12/2026 theo yêu cầu người dùng: **coi đây là giai đoạn hoàn thiện bản đầu tiên**, dần sửa và nghiệm thu. Giữ `VERSION=1.0.0` ở nền đang làm; không tự tăng thành 1.0.2 chỉ vì trước đây từng có gói thử 1.0.1.

## Điểm bắt đầu cho lần làm tiếp

- Nhánh hiện tại: [`test-1.0.0-imac-normal`](https://github.com/phucduckhanh/booPhan/tree/8fb8e5b). Xuất phát từ hotfix 1.0.0 thật; không nhập nguyên thay đổi đọc BlockIO/ép driver ISO của 1.0.1 vào phép thử cùng lúc.
- [Checklist đã thống nhất](yeu-cau-ban-tiep-theo.md): nơi ghi đầy đủ yêu cầu logo EXE, giao diện, liên hệ, theme, hai logo phân vùng, YES, mặc định và kiểm thử phần cứng.
- [Điều tra Normal trên iMac](normal-imac-1.0.0-test.md): ảnh/mốc treo được chép lại thành kết luận kỹ thuật, các hash đã xác minh, kết quả OVMF và giả thuyết cần kiểm chứng.
- [Báo cáo phần cứng](ket-qua-thu-phan-cung.md): phân biệt lỗi cổng USB đã xác định với treo Normal sau khi vào menu.
- [Mã nguồn bộ thu log](../../tools/macos-diagnostics/README.md), [kiểm thử collector](../../tests/test_macos_collector.py) và [kiểm thử đọc ảnh GPT/FAT](../../tests/test_macos_audit.py).

## Những gì đã biết

Icon Startup Manager khi giữ Option và hình thức menu booPhan đã được người dùng duyệt trên iMac. Giữ bố cục/logo này khi sửa Normal. Icon volume trong Explorer/Finder và các mục nhận diện còn thiếu vẫn chưa được nghiệm thu.

Normal chạy với ISO Socola trên HP, treo trên iMac Late 2015. Lượt Normal test 1 dừng ở `G30 UEFI StartImage begin`; LoadImage trả `0x0`, chưa thấy E01. Báo cáo thu log v2 đã đọc đúng USB: GPT CRC/bản dự phòng đúng, hai bảng FAT khớp, ba hash bộ nạp/ứng dụng EFI đúng bản thử; không có boot log. Chưa chốt nguyên nhân là StartImage, khởi tạo thư viện hay xuất console đầu tiên. Không coi WIMBOOT chạy hoặc OVMF vào EFI tổng hợp là đã sửa Normal trên iMac.

Bước nghiên cứu tiếp là đường entry trước `VentoyEfiMain`, constructor và lần `Print` đầu tiên. Không sửa đường ISO/WIM theo suy đoán, không yêu cầu tạo lại USB chỉ để lặp dữ liệu đã có.

## Gói thử, nguồn và khả năng đối chiếu

| Gói | Mục đích / trạng thái |
|---|---|
| [Normal test 1](https://github.com/phucduckhanh/booPhan/commit/627d9d6932a63c478a4a0da876275fc944ee0f38) | Gói Windows đã thử; firmware `5d3cd48`, đóng gói `627d9d6`. Giữ để đối chiếu treo G30; chưa ổn định. |
| [Bộ thu log macOS v2](https://github.com/phucduckhanh/booPhan/commit/f14e5aff436a08f42d3fa491ce2619f403fc9c41) | Đã đọc được USB thật sau khi v1 bỏ sót trường Whole; ZIP, SHA-256 và thông tin nguồn đi kèm release. Không thay bộ cài/EFI trên USB. |
| [Gói thử 1.0.1](https://github.com/phucduckhanh/booPhan/commit/c314a10b89a11bd5f186bc30167af1f520adaf39) | Mốc nghiên cứu cũ `c314a10`; không phải bản nền hiện tại, tạm giữ để so sánh thay đổi UEFI và bộ cài. |
| Nhánh `fix-imac-efi-discovery` | Lưu nghiên cứu trước khi quay lại nền 1.0.0, gồm checkpoint `5cc4dae`; không tự gộp vào nhánh hiện tại hoặc master. |

Nguồn và kiểm thử phải nằm trong Git. Các ZIP/EXE dùng để thử nằm ở GitHub Releases, có checksum, commit và hướng dẫn; không dựa vào artifact Actions ngắn hạn hay đường dẫn máy cá nhân để làm tiếp. Giữ riêng tên gói chẩn đoán và tên bộ cài sản phẩm.

## Dọn các bản cũ khi không còn cần

Người dùng cho phép **bỏ cả các bản 1.0.0 cũ và 1.0.1** nếu không dùng hoặc về sau không còn cần. Điều này thay thế yêu cầu cũ giữ 1.0.1 vô thời hạn. Hiện các mốc Normal test 1/1.0.1 còn có ích cho đối chiếu; chưa xóa chỉ để đổi cách gọi bản đầu tiên.

Khi dọn, giữ lại kết luận nghiên cứu, commit nguồn và kiểm thử cần thiết; kiểm tra không còn workflow hoặc hướng dẫn phụ thuộc asset/tag đó; sửa các liên kết tải trỏ tới bản thay thế. Không cần giữ mọi gói thử như bản sản phẩm lâu dài, cũng không xóa lịch sử Git để làm lại từ đầu.

## Kiểm chứng lần đồng bộ này

Đã qua 24 kiểm thử trong `tests/test_*.py`, cú pháp collector và manifest/checksum ZIP. Những kiểm tra này xác nhận hành vi mã/ảnh đĩa và bộ thu log; Normal trên iMac vẫn chờ được sửa và thử trên máy thật. Không phát hành một EXE mới chỉ vì cập nhật tài liệu hoặc đồng bộ GitHub.

## Trạng thái đồng bộ GitHub ngày 03/12/2026

- Nguồn/checklist/kết quả: nhánh hiện tại và [PR #8](https://github.com/phucduckhanh/booPhan/pull/8), chưa gộp vào master. Checkpoint cũ 5cc4dae cũng đã đẩy lên nhánh nghiên cứu cũ; PR #7 ghi rõ vai trò đối chiếu.
- Release `diagnostics-macos-v2` đã xuất bản dạng prerelease, không đặt Latest sản phẩm. Nguồn gói v2 là `f14e5aff436a08f42d3fa491ce2619f403fc9c41`; ZIP đã gửi người dùng giữ nguyên byte. Chín asset gồm gói log, nguồn/thông tin build, hướng dẫn/checksum, Probe cũ và log build 00474bc đã đối chiếu SHA-256 từ GitHub.
- Hai gói thử Normal test 1/1.0.1 đã có chú thích kết quả mới và vai trò lịch sử. Không có EXE sản phẩm mới được build trong lần đồng bộ.
- Đã chuyển log build 00474bc sang release nghiên cứu rồi xóa draft dư đó. Draft `normal-test1-build-5d3cd48` vẫn là đầu vào được workflow dùng nên giữ; 1.0.1 và Normal test 1 vẫn dùng so sánh cho lỗi chưa giải quyết. Dọn tiếp khi các điều kiện ở trên thỏa mãn.
- Báo cáo máy gốc, ảnh cá nhân và ISO không được đưa lên GitHub. Các kết luận đã lọc và hash cần đối chiếu nằm trong tài liệu repo.

## Ưu tiên hiện tại — 04/12/2026

Người dùng yêu cầu chỉ giải quyết HP chạy Normal nhưng iMac treo; hoãn hình thức và các mục checklist khác đến khi giải quyết được Normal, tiết kiệm lượt thử/usage. Các chỉnh sửa hình thức đã làm dở được lưu riêng, không nằm trong gói lõi.

Đã push và build release `imac-core-test2-3f46034`, nguồn `3f460344183b4531d429f8ff255fb63bb3cf0e67`. Thay riêng ứng dụng Normal x64: bỏ StdErr debug constructor trước main và thêm entry markers không cấp phát. 20 tệp bảo vệ trong ảnh boot giữ nguyên byte. Bốn ca entry, build GCC48, hai ảnh FAT/fsck, OVMF synthetic Normal và Windows MSVC/NSIS đều qua; EXE đã tải lại và đối chiếu digest GitHub. Hướng dẫn, checksum, bộ thu log v2 và toàn bộ bằng chứng có trên release.

**Chưa xác nhận đã hết treo trên iMac thật.** Việc Root CreateEventEx có phải nguyên nhân trên đúng firmware đó cần kết quả triển khai gói này. Nếu vẫn treo, dùng mốc A00/A10/A11/A20/E01 và log normal_test=2 để khoanh vùng; không quay lại chỉnh giao diện hoặc lặp lại GPT/MBR/USB phụ. Xem [hướng dẫn triển khai](huong-dan-trien-khai-imac.md).

## Kết quả triển khai core test 2 — 04/12/2026

Đã có kết quả máy thật thay cho trạng thái chờ ở trên: người dùng báo vào được ISO trên iMac16,1/EFI 1.10. Báo cáo Mac-20261204-113638 xác nhận đúng EFI core test 2 và Normal image-chain, không tự đổi WIMBOOT. Điểm treo trước entry đã qua ở lượt này; tốc độ chậm hơn WIMBOOT còn chưa đạt, phải tập trung đo I/O sau bàn giao. Log entry → bàn giao khoảng một giây không đo tổng thời gian khởi động ISO/WinPE. Chưa thay I/O hoặc build gói mới chỉ từ suy đoán; hình thức/checklist khác vẫn hoãn.
