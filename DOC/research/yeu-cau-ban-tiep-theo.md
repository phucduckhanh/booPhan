> Hồ sơ lịch sử trước lần hoàn thiện 1.0.0. Trạng thái hiện hành: [checklist](../CHECKLIST.md), [triển khai](../DEPLOY.md), [kết luận nghiên cứu](../RESEARCH.md). Các câu hoãn triển khai/treo Normal bên dưới chỉ mô tả thời điểm ghi nhận.

> **Ưu tiên mới nhất 04/12/2026:** chỉ giải quyết Normal trên iMac với cùng USB/ISO đã chạy trên HP. Hoãn mọi việc hình thức và các mục checklist còn lại đến khi giải quyết Normal; giữ nguyên phần đã được duyệt. Đã tạo [gói sửa lõi và hướng dẫn](huong-dan-trien-khai-imac.md), build/kiểm tra thành công; chưa xác nhận trên iMac thật với gói mới. Các chỉ dẫn triển khai đồng loạt hình thức bên dưới là kế hoạch sau, không phải phạm vi hiện tại.

> **Chỉ dẫn mới nhất, 03/12/2026:** người dùng yêu cầu **đẩy toàn bộ nguồn, nghiên cứu/checklist và các gói chẩn đoán lên GitHub ngay**; chỉ dẫn này thay thế phần chờ đợt hoàn thiện mới push ở các ghi chú lịch sử. Coi dự án đang dần hoàn thiện bản đầu tiên. Được bỏ 1.0.0 cũ và 1.0.1 khi không dùng hoặc không còn cần đối chiếu, không phải giữ vô thời hạn. Xem [trạng thái phát triển và quy ước dọn bản cũ](trang-thai-phat-trien.md).

> **Kết quả test mới nhất:** icon Option và bố cục menu booPhan đã được duyệt; giữ lại nhận diện này. Normal vẫn treo G30 sau LoadImage thành công. Báo cáo bộ thu log v2 đã đọc đúng USB, đối chiếu GPT/FAT và hash EFI; không có boot log. Đồng bộ GitHub không đồng nghĩa đã sửa Normal hoặc tạo bộ cài mới.

> **Nền tiếp tục:** giữ nguyên 1.0.1 để đối chiếu, hoàn thiện trên nền 1.0.0. Cổng USB hỏng đã được phát hiện; ưu tiên phần cứng là treo Normal. Các yêu cầu nhận diện dưới đây vẫn chưa nghiệm thu đầy đủ. Số phiên bản tương lai trong nội dung lịch sử không tự tăng thành 1.0.2. Xem [bản thử Normal 1.0.0](normal-imac-1.0.0-test.md).

# Yêu cầu hoàn thiện cho bản booPhan tiếp theo

> **Cập nhật cuối 02/12/2026:** người dùng xác nhận USB booPhan gốc đã hiện EFI Boot trên iMac Late 2015 và vào thẳng menu booPhan, không qua rEFInd. USB phụ ghi ảnh EFI Probe không hiện. Với cùng `Socola's Boot.ISO`, Normal treo khi màn hình vẫn ở menu; WIMBOOT vào được môi trường boot. Cùng ISO chạy Normal trên HP Pro SFF 400 G9. Đây là lỗi ở đường Normal sau khi đã vào menu; không còn được mô tả là USB gốc hoàn toàn không được firmware nhận. Kết quả cũ bên dưới là lịch sử, không phải trạng thái hiện tại.

> **Lịch sử 1.0.1:** bản này đã phát hành để thử, có thay đổi đọc UEFI/driver ISO trên Apple, giới hạn xả phím, hộp YES và nhận diện. Người dùng vẫn báo treo Normal và thiếu logo/theme. Không coi các mục dự định trong 1.0.1 là đã nghiệm thu. Giữ nguyên tag `v1.0.1` tại `c314a10b89a11bd5f186bc30167af1f520adaf39` để đối chiếu; không đưa toàn bộ thay đổi của bản này vào nhánh thử 1.0.0 cùng lúc.


Ghi nhận từ 02/12/2026, rà soát bổ sung 03/12/2026. **Trạng thái hiện tại: đã có ảnh test USB, đang thu log Normal để chuẩn bị lần hoàn thiện chung.** Các mục dưới đây là tiêu chí nghiệm thu; chỉ duyệt đúng phạm vi người dùng xác nhận, không suy rộng icon Option thành icon Explorer/Finder đã đạt.

## Danh mục phải kiểm tra cùng nhau, tránh bỏ sót

**Cập nhật báo cáo v2:** `Mac-20261203-171512` đã đọc được USB thật; GPT và hai bảng FAT khớp, ba hash EFI đối chiếu đúng Normal test 1, chưa có file boot log. Normal vẫn chưa đạt; tiếp tục khoanh vùng StartImage/khởi tạo trước mốc E01. Giữ các ghi nhận trước thời điểm này bên dưới làm lịch sử, không coi câu “chưa có báo cáo v2” là trạng thái hiện tại. [Chi tiết bằng chứng và bước nghiên cứu tiếp](normal-imac-1.0.0-test.md#báo-cáo-v2-mac-20261203-171512-đã-đọc-được-usb-thật). Theo chỉ dẫn mới nhất, nguồn/kết quả/gói chẩn đoán đã được đồng bộ lên GitHub; các hạng mục sản phẩm còn thiếu vẫn theo checklist, chưa coi là đã làm xong.

| Phạm vi | Nội dung phải giữ trong lần hoàn thiện | Trạng thái hiện tại |
|---|---|---|
| File EXE và ứng dụng Windows | Logo đúng trên file bộ cài, `booPhan.exe`, cửa sổ và thanh tác vụ; ảnh sắc nét ở nhiều kích thước | Đã có khai báo icon trong nguồn; chưa nghiệm thu đủ các vị trí/kích thước |
| Giao diện bộ cài | booPhan ở trên, Based ở dưới; bản quyền, logo cạnh thông tin, liên hệ `@phucduckhanh` có link ẩn | Còn phải hoàn thiện chung |
| Icon trong Startup Manager (Option) | Giữ đúng icon boot mà người dùng vừa duyệt | Người dùng xác nhận đã ưng ngày 03/12/2026; không đồng nghĩa icon volume Windows/macOS đã đạt |
| Theme/menu boot | Giữ logo/bố cục đã duyệt; rà các thông tin, liên hệ và ghi công còn thiếu | Người dùng duyệt hình thức menu trên iMac thật trong IMG_3154; thông tin bổ sung tiếp tục theo checklist |
| Hai phân vùng USB | Hai logo riêng; tự áp dụng, có sẵn tệp/đường dẫn, ẩn tệp hỗ trợ; đúng cả Windows/macOS | Người dùng vẫn báo chưa hiện; chưa đạt |
| Hộp YES | Một lần xác nhận, nhận mọi kiểu hoa/thường, hướng dẫn ngắn, con trỏ sẵn ở ô trống | Bản thử có xử lý YES; focus và nội dung giao diện còn trong danh sách hoàn thiện |
| Windows Normal trên iMac | Normal mặc định như HP, không tự đổi WIMBOOT; có mốc/log hữu ích khi treo | Vẫn treo trên máy thật: G21 LoadImage 0x0, G30 StartImage begin; chưa thấy E01/G31 |
| Mặc định và tương thích | Ít phải tinh chỉnh, giữ dữ liệu/cấu hình khi Update, kiểm tra Secure Boot và máy đời mới | Mục tiêu kiểm thử; chưa cam kết mọi máy |
| Phiên bản và bằng chứng | Giữ nguyên 1.0.1, phân biệt từng gói 1.0.0 bằng tên/build/hash; ghi kết quả thật | Tiếp tục dùng bản thử hiện có; chưa tạo bản mới |

Tên và liên hệ phải thống nhất ở **EXE, giao diện bộ cài và theme/menu boot**, không chỉ thêm vào README hoặc để trong thư mục icon. Thông tin sản phẩm là `booPhan`; tác giả/liên hệ `@phucduckhanh`; đích Telegram `https://t.me/phucduckhanh`; ghi công `Based on Ventoy (longpanda)` và GPL v3+.

## Trình tự tiếp tục sau khi có kết quả test USB

- Đã nhận kết quả USB: menu hiện `booPhan 1.0.0 - Normal test 1`; Normal vẫn treo. Gói thử đã gửi là `booPhan-1.0.0-normal-test1-627d9d6-Windows.exe`; ảnh menu không tự xác nhận hash của bộ cài. Giữ cùng USB/ISO để thu log, không đổi đối tượng thử giữa chừng.
- Bản thử có SHA-256 `b77167573975444ec5fe3055ed49f1e3550995d902fb0b4035f9b68fd00e5188`. Giữ release/tag `v1.0.0-normal-test1` riêng với `v1.0.1`; không ghi đè cả hai bằng bản tiếp theo.
- Với cùng ISO Socola, HP đã chạy Normal; iMac Late 2015 đã chạy WIMBOOT nhưng Normal treo. Mục tiêu vẫn là **Normal hoạt động như HP**, không chọn WIMBOOT tự động hoặc gọi WIMBOOT là đã sửa Normal. Không chép toàn bộ WIM/ISO vào RAM để thay thế đường Normal mà không nói rõ.
- Hai iMac cùng đời đã thử cùng một USB và cấu hình. Máy trước đây không hiện USB được người dùng xác định lỗi cổng; dùng cổng tốt đã vào menu. Không tiếp tục chẩn đoán GPT/MBR/Secure Boot là nguyên nhân đã xác nhận cho sự cố cổng đó.
- USB phụ EFI Probe/rEFInd trước đây không hiện trên cả hai máy; USB booPhan gốc đã vào thẳng menu, không qua rEFInd. Không mặc định yêu cầu tạo lại USB phụ để lấy log khi đã có đường nhanh hơn trên USB gốc.
- Nếu còn treo, dùng ảnh toàn màn hình có mốc BP cuối cùng và bộ thu log macOS sẵn có; ưu tiên thu log thuận tiện, giảm các lệnh Terminal phải nhập lại. Lệnh chẩn đoán không phải bước sửa tay bắt buộc sau mỗi lần cài.
- Ảnh `IMG_3149.HEIC` và thông báo trước chainloader chưa xác định chính xác hàm firmware nào treo. Kết quả OVMF đã tới EFI tổng hợp rồi trả về có chủ đích; chưa chứng minh Socola/Windows Normal chạy được trên firmware Apple thật.
- Sau kết quả thử, rà toàn bộ danh mục trong tài liệu này, sửa một lượt, kiểm tra và build gói phân biệt được bằng phiên bản/build/hash. Không chỉ sửa icon hoặc một vị trí giao diện rồi bỏ các mục còn lại.

## Một lần xác nhận xóa bằng YES

- Giữ bước nhập từ `YES` để xác nhận thao tác làm mất dữ liệu: cài mới, cài lại hoặc xóa booPhan.
- **Bổ sung 03/12/2026, cho lần hoàn thiện sau:** ngay khi hộp xác nhận mở ra, tự đặt focus vào ô nhập YES và hiện con trỏ nhập liệu để người dùng gõ ngay, không cần bấm chuột vào ô trước. Ô bắt đầu trống để người dùng tự nhập xác nhận. Giữ một lần xác nhận và chấp nhận mọi kiểu hoa/thường như yêu cầu bên dưới.
- So sánh không phân biệt hoa/thường: `yes`, `YES`, `Yes`, `yEs`, `YeS`, `yES`, `YEs`, `yeS` đều được chấp nhận.
- **Bổ sung 03/12/2026, cho lần build sau:** tại ô nhập chỉ cần hướng dẫn ngắn như “Nhập YES để xác nhận”; bỏ phần giải thích hiển thị “(chữ hoa/thường đều được)” hoặc tương đương. Chỉ bỏ câu giải thích trên giao diện, **vẫn giữ nguyên xử lý không phân biệt hoa/thường**.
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

**Phân biệt Secure Boot với lượt thử hiện tại:** người dùng đã hỏi tác dụng, mặc định và báo giao diện không bật sẵn. Dòng bật mặc định cho USB đa máy trong bảng trên là đề xuất kỹ thuật đã lưu, cần kiểm chứng khi hoàn thiện; không ghi thành lựa chọn đã được người dùng xác nhận chỉ từ câu hỏi đó. Riêng phép thử Normal 1.0.0 đang giữ **Secure Boot Support OFF** theo lượt đối chứng, không tự đổi biến này trong lúc chờ test. Đây là hỗ trợ bộ nạp trên USB, khác với chính sách Secure Boot trong firmware; bộ cài không tự đổi chính sách firmware máy. Đối chiếu mặc định thực tế của giao diện, giá trị đã lưu và chuỗi bộ nạp, không chỉ nhìn dấu chọn.

## Logo của file EXE và ứng dụng Windows

**Bổ sung rõ ngày 03/12/2026 theo nhắc lại của người dùng:** logo file EXE là hạng mục riêng, không được bỏ sót vì đã có logo trên USB hoặc trong cửa sổ cài đặt.

- Dùng đúng bộ nhận diện booPhan đã thống nhất cho **file bộ cài Windows tải về** và **`booPhan.exe` bên trong**. Kiểm tra icon file ở Explorer, icon tiêu đề cửa sổ và thanh tác vụ; không chỉ kiểm tra icon của một tệp ICO rời.
- Chuẩn bị nguồn ảnh đủ nét, đúng tỷ lệ/độ trong suốt và nhiều frame ICO phù hợp kích thước hiển thị/DPI. Không coi một frame lớn duy nhất là bằng chứng icon nhỏ đã sắc nét; không thay bằng logo Ventoy hoặc icon EXE mặc định.
- Đồng bộ tên sản phẩm, mô tả, phiên bản/build và ghi công/liên hệ trong thông tin EXE với gói đang phát hành. Giữ bản quyền upstream; không coi chỉ có URL trong trường Comments là đã có liên hệ dễ thấy trên giao diện.
- Kiểm tra **EXE đã đóng gói thực tế**, bao gồm lớp bộ cài và chương trình được mở ra. Ghi lại kết quả ở chế độ icon nhỏ/lớn và các mức DPI được hỗ trợ; lưu ảnh để đối chiếu.
- Rà nguồn hiện tại: bộ cài NSIS có `Icon "${ICON_PATH}"`; workflow đang trỏ tới `ICON/VolumeRoot/booPhan.ico`. Chương trình bên trong dùng `Ventoy2Disk/Ventoy2Disk/Res/booPhan.ico`. Hai tệp ICO đó hiện chỉ có một frame 256×256; đây là điểm cần kiểm tra/cải thiện khi triển khai, chưa kết luận riêng nó là nguyên nhân mọi lỗi hiển thị.

## Giao diện bộ cài: bản quyền, logo và liên hệ

**Ghi nhận bổ sung ngày 03/12/2026, dành cho phiên bản sau 1.0.1. Chỉ lưu yêu cầu; chưa sửa giao diện, thay asset hay build lại.** Người dùng báo logo trong giao diện bộ cài 1.0.1 quá nhỏ, thiếu nét và bị vỡ.

- Sắp lại footer thành hai dòng: dòng **booPhan ở trên**, dòng **Based on Ventoy (longpanda) | GPL v3+ ở dưới**. Giữ thông tin bản quyền/ghi công phucduckhanh và upstream.
- Hiển thị liên hệ **`@phucduckhanh`** với liên kết ẩn có thể bấm, đích vẫn là `https://t.me/phucduckhanh`. Người dùng nhắc lại dạng `@phucduckhanh` ngày 03/12/2026; giữ đúng tài khoản/đích liên kết đã thống nhất. Không in chuỗi URL, `https://` hay `t.me/` trên giao diện. Yêu cầu này thay thế yêu cầu cũ hiển thị toàn bộ URL.
- Đặt logo ở góc dưới, cạnh nhóm thông tin/liên hệ (vị trí khu vực t.me trước đây), giữ đúng tỷ lệ ảnh. **Thước đo mới nhất ngày 03/12/2026: logo lớn gấp 1,5 lần hình Refresh/tìm lại USB**, tính theo phần hình nhìn thấy và cùng mức DPI, không chỉ tăng khung control hoặc khoảng trong suốt. Kích thước mới này được ưu tiên nếu khác yêu cầu chiều cao bằng hai dòng trước đó; bố cục chữ vẫn là booPhan ở trên và Based ở dưới.
- Dùng đúng bộ nhận diện hiện có và nguồn ảnh đủ độ phân giải. Khi triển khai cần chọn kích thước ảnh/frame ICO phù hợp DPI, tránh phóng lớn ảnh nhỏ hoặc kéo méo làm logo mờ, răng cưa hay vỡ.
- Bố trí đủ rộng để không cắt chữ, logo hoặc ghi công, không che nút thao tác/thanh tiến trình. Kiểm tra hiển thị thực tế ở DPI 100%, 125%, 150%, 200% và các ngôn ngữ được hỗ trợ; bấm `@phucduckhanh` phải mở đúng liên kết Telegram.
- Phản hồi này áp dụng cho logo/footer **trong giao diện bộ cài**; tiếp tục giữ hai bộ logo phân vùng riêng theo mục bên dưới.

**Khoảng còn thiếu trong nguồn 1.0.0 đang thử:** control liên hệ còn ghi `t.me/phucduckhanh`, dù thao tác bấm đã trỏ đúng Telegram. Chưa được coi là đã đạt yêu cầu tên liên hệ có URL ẩn. Việc lưu yêu cầu lần này không sửa control hoặc thay ảnh.

## Theme/menu boot: logo, thông tin và liên hệ

**Bổ sung rõ ngày 03/12/2026:** người dùng yêu cầu nhớ cả nội dung đã thống nhất trong **themes và giao diện**, không chỉ logo file EXE hay icon phân vùng.

- Theme mặc định phải mang nhận diện **booPhan** và đúng logo đã chọn, kèm tên/phiên bản của bản đang chạy. Với bản thử phải phân biệt được bản test; không chỉ đổi tên file tải về trong khi menu vẫn hiện phiên bản cũ.
- Đồng bộ tác giả/liên hệ **`@phucduckhanh`**, thông tin **Based on Ventoy (longpanda)** và GPL v3+ với giao diện bộ cài. Giữ ghi công upstream, đồng thời phân biệt thương hiệu booPhan và thông tin hỗ trợ của dự án.
- Link liên hệ của dự án luôn trỏ `https://t.me/phucduckhanh`; giao diện hỗ trợ liên kết bấm thì bấm tên/handle để mở đích, không hiện nguyên URL dài. Chưa coi nhãn chữ trong GRUB là đã có chức năng mở liên kết như ứng dụng Windows.
- Logo phải nét, đúng tỷ lệ, không bị vỡ hoặc quá lớn che danh sách ISO; chữ và menu dễ đọc, không chồng vùng hướng dẫn/phím tắt/trạng thái Normal/WIMBOOT. Không áp dụng máy móc kích thước logo footer Windows vào theme boot vì hai nơi dùng bố cục khác nhau.
- Kiểm tra theme thực sự được đóng gói, được chọn mặc định và xuất hiện sau cả Install/Update. Tôn trọng cấu hình/theme riêng đã có trên USB; không xóa cấu hình của người dùng để ép nhận diện mới.
- Rà cả phần chữ do bộ nạp sinh ngoài `theme.txt`: tiêu đề/menu chữ, footer phiên bản, hướng dẫn và chế độ boot. Không chỉ sửa hình nền mà để sót thông tin nhận diện/liên hệ cũ ở các phần khác; vẫn giữ các ghi công/bản quyền cần thiết.
- **Trạng thái mới nhất:** người dùng báo 1.0.1 thiếu logo/theme trước đây; nay đã duyệt hình thức menu 1.0.0 Normal test 1 trên iMac thật qua `IMG_3154.HEIC`. Giữ theme tối, vị trí logo và bố cục đang được duyệt, không thiết kế lại khi sửa Normal. `theme.txt` hiện ghi `phucduckhanh | Based on Ventoy (longpanda)`; các mục thông tin/liên hệ/GPL đã thống nhất vẫn cần rà đủ. Footer `www.ventoy.net` còn thấy trên ảnh thật, là phần thông tin cần rà, không phải lý do đổi bố cục đã duyệt.

## Hai logo riêng cho hai phân vùng, hiển thị trên Windows và macOS

- **Phản hồi thử 1.0.1 ngày 03/12/2026:** người dùng thấy tệp icon booPhan trên phân vùng tiếng Nhật `ファン` nhưng tệp chưa được ẩn; Windows chưa hiện icon của volume này, chuyển qua macOS cũng chưa thấy icon. Đây là phản hồi chưa đạt yêu cầu hiển thị, không coi việc có tệp icon hoặc qua kiểm tra metadata là đã nghiệm thu.
- Người dùng nhắc lại phạm vi bắt buộc: **cả phân vùng dữ liệu `ファン` và EFI `booPhan`, trên cả Windows và macOS**. Kiểm tra đủ bốn trường hợp sau Install và Update, sau tháo/cắm lại; ghi riêng kết quả từng trường hợp.
- Ẩn các tệp hỗ trợ biểu tượng khỏi giao diện duyệt tệp thông thường của cả hai hệ điều hành, gồm ICO, PNG và các tệp cấu hình/metadata đi kèm; vẫn bảo đảm hệ điều hành đọc được icon. Khi triển khai phải kiểm tra kết quả đặt thuộc tính ẩn và ghi lỗi cụ thể, không bỏ qua kết quả API. Không thay đổi tùy chọn hiển thị tệp ẩn toàn hệ thống của người dùng.
- Người dùng báo logo volume vẫn chưa hiện như đã thống nhất. Yêu cầu áp dụng cho **cả phân vùng dữ liệu/ISO và phân vùng EFI booPhan**, ngoài logo trong giao diện bộ cài.
- **Hai logo riêng, đã được người dùng làm rõ:** phân vùng dữ liệu/ISO dùng bộ `ICON/VolumeRoot`; phân vùng EFI booPhan dùng bộ `ICON/BootVolumeRoot`. Giữ riêng đúng ảnh nguồn và độ trong suốt của từng bộ.
- Với mỗi logo, chuẩn bị đầy đủ `autorun.inf`, `booPhan.ico`, `.VolumeIcon.icns` và ảnh nguồn tại vị trí cần thiết trên volume tương ứng. Logo giữa hai phân vùng khác nhau; các định dạng ICO/ICNS trên cùng một phân vùng phải xuất phát từ đúng logo của phân vùng đó.
- Kiểm tra mã hiện tại có bước đưa icon vào ảnh FAT trong `INSTALL/ventoy_pack.sh`; chưa tìm thấy bước tương ứng chép bộ icon vào vùng dữ liệu trong các đường cài/cập nhật Windows và Linux đã rà soát. Có asset trong repo hoặc trong một ảnh EFI chưa đáp ứng yêu cầu hiển thị trên cả hai phân vùng.
- `ICON/VolumeRoot` và `ICON/BootVolumeRoot` hiện có PNG/ICNS khác hash là phù hợp với hai bộ riêng; không thay thế hai bộ bằng cùng một logo. Bước đóng gói ảnh EFI hiện lấy `ICON/VolumeRoot`, cần chuyển sang đúng `ICON/BootVolumeRoot` trong bản sau.
- Hoàn thiện cả cài mới và Update USB cũ, giữ ISO/cấu hình người dùng. Kiểm tra tệp ẩn `.VolumeIcon.icns` cũng được đóng gói và chép đúng; rà soát metadata/cách nhận icon trên macOS.
- **Tiêu chí bắt buộc:** cả hai logo phải hiển thị đúng trên **Windows Explorer và macOS Finder** của các phiên bản hệ điều hành được công bố hỗ trợ. Nghiệm thu đủ bốn trường hợp: dữ liệu trên Windows, EFI trên Windows, dữ liệu trên macOS, EFI trên macOS; chủ động gắn EFI khi kiểm tra vì phân vùng này không tự hiện mặc định.
- Bộ cài tự chép đúng bộ icon và thiết lập metadata/cấu hình hiển thị phù hợp trong Install/Update; người dùng không phải chạy Terminal hoặc chép icon thủ công cho quy trình sử dụng thông thường. Kiểm tra cả USB mới và USB nâng cấp, sau tháo/cắm lại, đồng thời rà soát cache icon.
- **Làm rõ mới nhất ngày 03/12/2026:** người dùng từng yêu cầu tạo sẵn tệp và đường dẫn trên USB để có thể thao tác tay, sau đó hỏi “Sao không đưa vào luôn mà phải làm thủ công?”. Kết luận phạm vi là **tích hợp tự động vào bộ cài**; các tệp/đường dẫn có sẵn là phần hỗ trợ, không thay thế tự động hóa và không đẩy thao tác thường dùng sang người dùng. Hiện chỉ ghi chú theo yêu cầu chờ test, chưa thêm mã tự áp dụng.
- Vị trí đích chuẩn trên từng volume là gốc phân vùng: `autorun.inf`, `booPhan.ico`, `.VolumeIcon.icns`, `booPhan.png` và metadata tương ứng. Ghi rõ vị trí của hai bộ trong tài liệu hỗ trợ; không chỉ để bộ tham khảo trong thư mục tạm của EXE rồi coi là đã chép vào USB.
- Xác nhận bằng hiển thị thực tế, ghi phiên bản hệ điều hành và chính sách icon đang dùng. Nếu hệ điều hành/chính sách chưa hiển thị thì yêu cầu chưa đạt trên cấu hình đó; không đánh dấu xong chỉ dựa trên tên tệp hoặc icon của file EXE. Tách kiểm tra icon trong Startup Manager vì firmware có cách hiển thị riêng.

### Bằng chứng từ log người dùng gửi ngày 03/12/2026

- Tệp `booPhan-InstallerLog.txt` ghi ứng dụng 1.0.1 chạy trên Windows 11 Pro 64-bit, build 26100.4349; USB `MWR Memorette Spin` khoảng 8 GB, phân vùng dữ liệu `E:` là NTFS, bắt đầu tại byte 1.048.576.
- Log kết thúc sau khởi tạo giao diện/nhận diện ổ. Không có bản ghi bắt đầu/kết thúc Install hoặc Update, cũng không có kết quả chép icon/metadata. Chưa đủ bằng chứng xác định nguyên nhân icon không hiện hoặc kết luận đã đặt thuộc tính ẩn thành công.
- Log đọc trạng thái USB là `SecureBoot:1` / `SecureBootSupport=1`. Đây là trạng thái hỗ trợ bộ nạp trên USB ở lượt đọc đó, không chứng minh Secure Boot trong firmware máy đang bật và không chứng minh đã áp dụng một lần Update sau khi bỏ chọn.
- Rà soát nguồn 1.0.1: `BooPhanCopyVolumeIcons` chủ động không đặt Hidden/System cho `booPhan.png`; các lệnh `SetFileAttributesA` cũng chưa kiểm tra kết quả. Đây là những điểm phải xử lý ở bản sau; chưa kết luận tệp cụ thể người dùng thấy là ICO hay PNG, hoặc loại trừ ảnh hưởng của chế độ hiển thị tệp ẩn.
- Lần build sau cần log mã nguồn/build ID, thao tác Install/Update, từng tệp đích, kết quả thuộc tính ẩn, metadata và kết quả đọc lại để phân biệt “đã chép tệp” với “hệ điều hành đã hiện icon volume”. Không lưu nguyên đường dẫn tài khoản cá nhân trong tài liệu repo.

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

### Lưu nghiên cứu và các gói chẩn đoán trên GitHub

**Yêu cầu mới nhất ngày 03/12/2026: đẩy tất cả lên GitHub ngay.** Đoạn chỉ ghi checklist/chờ hoàn thiện trước đó là lịch sử, đã được người dùng thay thế. Lưu cả nguồn, kết quả nghiên cứu và gói chẩn đoán để lần sau có thể tiếp tục với những trường hợp khác; không coi việc push là đã hoàn thiện mọi tính năng.

- [x] Đưa lên repo cả kết quả nghiên cứu, mã nguồn sửa lỗi, mã nguồn bộ thu log, kiểm thử và hướng dẫn build/chạy; không chỉ lưu trong chat hoặc trên máy phát triển.
- [x] Lưu các gói đã build để thử/kiểm tra log, gồm bộ thu log macOS và các bản thử liên quan; mỗi gói có tên/phiên bản riêng, commit nguồn, SHA-256, hướng dẫn sử dụng và liên kết tới báo cáo điều tra tương ứng. Ghi rõ gói nào chỉ chẩn đoán, gói nào là bộ cài sản phẩm.
- [x] Ghi lại bằng chứng, giả thuyết, nguyên nhân đã xác nhận/chưa xác nhận, thay đổi đã thử, kết quả và bước tiếp theo; giữ riêng kết quả máy ảo và máy thật. Mục tiêu là tiếp tục được với các máy/trường hợp khác mà không phải điều tra lại từ đầu.
- [x] Lưu cách tái hiện và kết quả kiểm thử để có thể kiểm tra lại khi thay bộ nạp, FAT, phần cứng hoặc hệ điều hành; không chỉ ghi “đã build thành công”.
- [x] Giữ lịch sử và khả năng đối chiếu: không ghi đè nội dung mới vào tên gói/tag cũ. Tóm tắt điểm khác nhau giữa các gói thử; được dọn cả 1.0.0 cũ và 1.0.1 khi không còn dùng/cần đối chiếu, sau khi giữ kết luận và nguồn cần thiết, kiểm tra phụ thuộc và sửa liên kết tải.
- [x] Đưa kết luận kỹ thuật và bằng chứng đã lọc thông tin cá nhân lên repo; không tự đăng nguyên ảnh máy, ZIP báo cáo cá nhân hoặc ISO của người dùng. Chỉ giữ dữ liệu cần thiết để tái hiện/đối chiếu.
- [x] Kiểm tra tài liệu, liên kết tải và checksum đúng với tệp thực tế khi đẩy đồng bộ lên GitHub trong đợt hoàn thiện.

**Đã đồng bộ ngày 03/12/2026:** nguồn/checklist/kết quả điều tra ở nhánh `test-1.0.0-imac-normal`, [PR #8](https://github.com/phucduckhanh/booPhan/pull/8); checkpoint nghiên cứu cũ `5cc4dae` cũng đã đẩy lên nhánh `fix-imac-efi-discovery`. [Release công cụ/nghiên cứu](https://github.com/phucduckhanh/booPhan/commit/f14e5aff436a08f42d3fa491ce2619f403fc9c41) chứa bộ thu log v2, BUILD-INFO nguồn `f14e5aff436a08f42d3fa491ce2619f403fc9c41`, hướng dẫn/checksum, Probe cũ và log build thất bại 00474bc. Cả 9 asset đã đối chiếu SHA-256 trên GitHub. ZIP v2 giữ nguyên hash `db2c4463ff63aa94835810384dcb2719f81eda21fd6428f722f031d4f37f65f6`, đã đọc được USB thật; 24 kiểm thử local đã qua. Chưa sửa Normal hoặc tạo bộ cài sản phẩm mới. Draft 00474bc dư đã xóa sau khi chuyển/kiểm tra log; draft 5d3cd48 và các gói 1.0.0/1.0.1 còn phục vụ đối chiếu/đầu vào workflow nên tạm giữ. Xem [trạng thái phát triển](trang-thai-phat-trien.md).

### Phần cứng

| Nhóm máy | Trạng thái hiện tại / yêu cầu tiếp theo |
|---|---|
| HP Pro SFF 400 G9 Desktop PC | Người dùng đã báo dùng ổn; cần lưu thêm bản build, firmware, Secure Boot và ISO của từng lượt thử. |
| iMac Late 2015 | Icon Option và hình thức menu 1.0.0 Normal test 1 đã được duyệt; Normal vẫn treo tại G30 sau LoadImage thành công trong IMG_3155. V2 đã đọc đúng USB, GPT/FAT và hash EFI; không có boot log. WIMBOOT đã chạy ở lượt trước; chưa thử lại ở lượt ảnh mới. Giữ nguyên 1.0.1. |
| PC UEFI Intel/AMD đời mới | Cần có máy/model/firmware cụ thể; thử cài mới và Update, Secure Boot, bộ nạp CA 2023 và các ISO trong phạm vi hỗ trợ. |

Chỉ ghi “đã xác nhận” khi có kết quả trên tổ hợp máy + firmware + bản build + chế độ boot cụ thể. Xem [báo cáo phần cứng](ket-qua-thu-phan-cung.md) và [kiểm tra ảnh boot iMac](kiem-tra-anh-boot-imac.md).

Nguồn kỹ thuật cho kế hoạch chứng thư: [Microsoft — Secure Boot 2023 Certificate Transition Guidance](https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/linux-distribution-guidance-handling-2023keys?view=windows-11).
