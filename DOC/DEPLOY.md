# Cài đặt, thử Normal và lấy log

## Tải và triển khai

Bản 1.0.1 mang Edition **20261207-r1** trong BUILD-INFO và `booPhan-Build.txt` trên EFI. Lần đầu mở bộ cài dùng tiếng Anh; sau đó lựa chọn ngôn ngữ chủ động được lưu lại. Secure Boot Support mặc định **ON**.

Tải **booPhan-1.0.1.zip** tại [bản phát hành 1.0.1](https://github.com/phucduckhanh/booPhan/releases/tag/v1.0.1), giải nén ra một thư mục. Gói gồm bộ cài Windows, bộ thu log macOS và hướng dẫn. Có thể tải riêng EXE hoặc ZIP Diagnostics-macOS nếu chỉ cần một phần.

- Windows: chạy `booPhan-1.0.1-Windows.exe`. Chọn đúng USB theo model/dung lượng. **Install xóa dữ liệu**; sao lưu trước. Chỉ nhập YES một lần, nhận mọi kiểu hoa/thường, ô nhập bắt đầu trống và có sẵn con trỏ. Update giữ vùng ISO và không chuyển MBR/GPT.
- Giữ mặc định GPT/NTFS và **Secure Boot Support ON**: khởi động qua shim có chữ ký Microsoft; máy tắt Secure Boot thì tự đi thẳng vào menu, máy bật thì cần nạp khoá booPhan một lần (mục bên dưới). **OFF** (chỉ dùng cho máy luôn tắt Secure Boot): firmware chạy thẳng GRUB booPhan; chỉ boot được khi Secure Boot của máy đang tắt (máy bật sẽ báo lỗi xác thực, ví dụ HP: "Selected boot image did not authenticate"). Đổi ON/OFF: chọn lại rồi Update, giữ ISO. Tùy chọn USB không tắt Secure Boot trong firmware.

## Máy bật Secure Boot

Cài USB với **Secure Boot Support ON** (mặc định). Lần đầu boot trên mỗi máy:

1. Màn hình xanh **Shim UEFI key management** hiện ra: nhấn một phím bất kỳ trong 10 giây.
2. Chọn **Enroll key from disk**.
3. Chọn phân vùng **booPhan** (FAT), thường là dòng thứ hai. Không chọn dòng đầu (ổ ファン hiện thành ký tự lạ): MokManager không đọc được NTFS.
4. Tệp đầu tiên trong danh sách là **ENROLL_THIS_KEY_IN_MOKMANAGER.cer**: chọn nó → **Continue** → **Yes** → **Reboot**.
5. Boot lại từ USB: vào thẳng menu booPhan. Máy đó không hỏi lại, kể cả sau khi Update USB lên bản mới (cùng khoá).

Khoá này là khoá riêng của booPhan (từ 1.0.1), khác khoá Ventoy. Sau menu booPhan, ISO vẫn phải hợp lệ với Secure Boot: Windows và các bản Linux lớn có chữ ký; WinPE/công cụ cứu hộ không có chữ ký sẽ bị máy chặn, khi đó phải tắt Secure Boot trong BIOS (HP: F10 → Advanced → Secure Boot Configuration).
- Chép `Socola's Boot.ISO` vào thư mục gốc **ファン**; không chép vào EFI booPhan. NTFS có thể chỉ đọc trên macOS: chép ISO bằng Windows hoặc trình điều khiển NTFS đã có quyền ghi.
- iMac Intel: cắm trực tiếp cổng USB tốt, giữ Option khi khởi động → chọn icon USB **booPhan** → ISO → **Normal**. HP: chọn USB UEFI trong boot menu.
- Đo thời gian từ lúc chọn Normal đến khi thấy desktop WinPE. Ghi cùng USB/ISO, cổng, model máy, chế độ và thời gian; đối chiếu WIMBOOT chỉ khi cần. Normal không có cơ chế tự chuyển WIMBOOT.

## Icon và tệp ẩn

Trên macOS, mở **booPhan-macOS.command** ngay trong thư mục chính của kit để áp dụng icon qua API của macOS. Driver NTFS cần cho phép ghi metadata. Đây là chức năng của phần mềm, không cần tự nhập lệnh; macOS không tự chạy công cụ chỉ vì cắm USB. Bộ thu log riêng vẫn chỉ đọc. Tên ổ Windows lấy từ nhãn filesystem Unicode; autorun mới chỉ đặt icon, không ghi đè tên bằng chuỗi UTF-8.

Hai phân vùng dùng hai bộ icon khác nhau. Các tệp icon, autorun và metadata được chép tự động, đặt Hidden/System. EFI là ESP không tự cấp ký tự ổ. Vùng ISO vẫn hiện để dùng bình thường. Khi bật xem tệp ẩn/protected files, bạn vẫn có thể thấy tệp hỗ trợ; không cần xóa chúng.

Finder/Explorer có cache và chính sách icon riêng: tháo USB an toàn rồi cắm lại để xem. Trên macOS, `booPhan-macOS.command` áp icon cho cả ファン và EFI booPhan (EFI được gắn tạm rồi tháo ra để vẫn ẩn); icon EFI chỉ thấy khi chủ động gắn phân vùng đó. Icon trong menu Option là vị trí khác.

Nếu ổ **ファン** chưa hiện icon trên macOS/Tuxera, bấm đúp **Diagnostics-macOS/Ap-dung-icon-macOS.command**. Công cụ áp dụng icon bằng API native của macOS qua driver hiện tại, giữ các trường FinderInfo khác và kiểm tra đọc lại. Chỉ nhận volume USB ngoài tên ファン/booPhan có sẵn hai tệp icon; không định dạng hoặc tự gắn EFI. Đây là thao tác ghi metadata riêng, **Thu-log-booPhan.command vẫn chỉ đọc**. Nếu driver NTFS từ chối ghi hoặc icon vẫn chưa hiện, gửi `Reports/Icons-*.txt` cùng báo cáo; chưa coi việc đọc lại metadata là đã nghiệm thu hiển thị Finder trên mọi driver.

## Đối chiếu tốc độ iMac và HP

Trong menu booPhan nhấn **F5 → booPhan - USB read-speed test**. Phép thử chỉ đọc 32 MiB trên phân vùng dữ liệu ba lần với cỡ đọc 32/128/512 KiB; không ghi USB và không cần USB phụ. Chụp kết quả trên hai máy, dùng cùng chiếc USB/cùng ISO và cổng tốt. Kết quả chỉ hiện trên màn hình, không tự lưu. Phép thử đo đường đọc firmware trước Windows; không đại diện toàn bộ tốc độ giải nén WIM hay desktop WinPE.

Sau đó chọn cùng ISO → **Normal**, đo thời gian tới desktop và thu log. Log mới ghi CPU/RAM của **máy thực sự boot**, tách khỏi thông số MacBook dùng thu log. Chưa kết luận chip/RAM là nguyên nhân chỉ từ việc iMac chậm. Giữ đường Normal và chính sách đọc đã chạy được trên iMac.

## Hiện mốc chẩn đoán trên màn hình

Boot bình thường không in các mốc `BP-GRUB 00–03` và `BP-EFI E01–E99`/`B10–B41`. Khi cần khoanh vùng máy bị treo hoặc chậm, nhấn **Ctrl+D** ở menu booPhan để bật chế độ debug rồi chọn ISO → Normal; các mốc hiện lại và chụp màn hình như trước. Mốc `BP-ENTRY A00–A99` cũng chỉ hiện ở chế độ debug; `BP-SHIM` ghi vào `booPhan-SecureBootLog.txt`. `booPhan-BootLog.txt` vẫn được ghi ở cả hai chế độ.

## Lấy log trên macOS

**Thu log trước khi Update hoặc đổi ON/OFF**, vì Update có thể thay các log đang nằm trong EFI. Sau khi máy treo, trở lại macOS rồi chạy bộ thu; không cần tạo USB phụ.

1. Sau lượt thử, khởi động lại vào macOS và cắm USB. Mở thư mục **Diagnostics-macOS** trong gói đã giải nén; **không tìm log trong thư mục gốc ファン**.
2. Bấm đúp `Thu-log-booPhan.command`. Nếu macOS chặn: chọn **Done**, vào **System Settings → Privacy & Security → Open Anyway** đúng tệp vừa tải rồi mở lại. Không chọn Move to Trash, không tắt Gatekeeper toàn máy.
3. Ở `Nhan may (A hoac B, Enter neu bo qua)`, nhập A/B để phân biệt máy, hoặc nhấn Enter. Nhập mật khẩu quản trị khi yêu cầu; Terminal không hiện ký tự mật khẩu là bình thường.
4. Đợi thông báo hoàn tất. ZIP nằm ngay trong **Diagnostics-macOS/Reports/Mac-YYYYMMDD-HHMMSS.zip**. Gửi ZIP và ảnh mốc cuối nếu treo; kèm thời gian Normal tới desktop nếu đã vào được.

Công cụ tự đọc USB ngoài vật lý, GPT/FAT, hash EFI/icon và `booPhan-BootLog.txt` kể cả EFI chưa gắn. Không định dạng, sửa hệ thống tệp, mount/unmount, đổi NVRAM/SIP hoặc tự upload. Không thu serial/Hardware UUID của máy; báo cáo có tên USB/volume. Không cần tạo USB phụ.

Log EFI bắt đầu khi ứng dụng Normal chạy; lỗi xảy ra trước đó có thể chưa có log. Dòng `che_do_image_chain` xác nhận Normal; `normal_io` ghi chính sách I/O và số hit/miss trước bàn giao. Các số này không đo toàn bộ quá trình tải Windows sau bàn giao. Bộ thu không thể khôi phục mọi trạng thái khi mất điện/treo; ảnh mốc cuối vẫn có giá trị.

## Lấy log Windows

Đóng booPhan sau khi cài/Update. `booPhan-InstallerLog.txt` được giữ cạnh EXE; nếu thư mục đó không ghi được thì ở `%TEMP%`. Tệp ghi commit/build, thiết bị được chọn, kết quả ghi và icon. Gửi kèm báo cáo macOS nếu lỗi liên quan iMac.

## Phím và menu

- F1: hướng dẫn; Esc quay lại. Memdisk là phím d/Ctrl+d, dùng cho ảnh nhỏ và cần đủ RAM.
- F2: duyệt phân vùng/tệp; F3: đổi danh sách/cây thư mục.
- F4: tìm hệ điều hành/bộ nạp trên đĩa. Không có hệ điều hành phù hợp thì báo không tìm thấy, không phải lỗi USB.
- F5: công cụ, phần cứng, bàn phím, nguồn và đo tốc độ USB. Mục vào firmware setup chỉ hiện khi firmware hỗ trợ.
- F6: menu riêng nếu đã có cấu hình; nếu chưa có thì mở menu booPhan tích hợp với phần cứng/công cụ/đĩa cục bộ/hướng dẫn lấy log. Không cần tự tạo file để dùng F6.

Nếu bộ log chưa đọc được USB, phiên bản mới đối chiếu cả danh sách đầy đủ và thử lại. `USB_VISIBLE_NO_VERIFIED_BLOCK_DISK` nghĩa là nhìn thấy thiết bị USB nhưng chưa xác minh được ổ khối; chuyển USB từ máy ảo về macOS và chạy lại khi thiết bị sẵn sàng. Không suy ra USB chưa cắm chỉ từ danh sách lọc rỗng. Log `booPhan-SecureBootLog.txt` và hash fbx64 cũng được đọc từ EFI ẩn nếu có; log Normal vẫn chỉ bắt đầu sau khi chọn ISO/Normal.
