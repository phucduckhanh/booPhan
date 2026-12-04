> Hồ sơ lịch sử trước lần hoàn thiện 1.0.0. Trạng thái hiện hành: [checklist](../CHECKLIST.md), [triển khai](../DEPLOY.md), [kết luận nghiên cứu](../RESEARCH.md). Các câu hoãn triển khai/treo Normal bên dưới chỉ mô tả thời điểm ghi nhận.

# Triển khai bản sửa Normal iMac — core test 2

Cập nhật 04/12/2026. Mục tiêu duy nhất: cùng USB/ISO Socola chạy Normal trên iMac như HP. Hình thức, icon và các mục checklist còn lại để sau; không thay theme/menu hoặc bộ nạp GRUB trong gói này.

## Tải và kiểm chứng gói đã build

[Release iMac Normal core test 2](https://github.com/phucduckhanh/booPhan/commit/3f460344183b4531d429f8ff255fb63bb3cf0e67); file `booPhan-1.0.0-imac-core-test2-3f46034-Windows.exe`, 18.323.223 byte. SHA-256 `a21a4d982fc60cfde6af02c6c070ebc8bcb6299414ab011854f9b377d194d1c1`.

[Workflow 47191671982](https://github.com/phucduckhanh/booPhan/actions/runs/47191671982) thành công: 4 ca entry, build GCC48, AutoGen không còn DxeDebugLibConstructor, hai ảnh FAT qua fsck, OVMF vào EFI tổng hợp rồi nhận trạng thái trả về, Windows MSVC/NSIS. Proof xác nhận 20 tệp được bảo vệ giữ nguyên; Normal x64 mới có SHA-256 `8903b6f5554e3191c673282ddb4364d6c02d73c61c4607fb6300eafa15db2d4a`. Nguồn gói `3f460344183b4531d429f8ff255fb63bb3cf0e67`; các commit tài liệu sau đó không đổi EXE/tag.

## Thay đổi và căn cứ

Ảnh máy thật dừng ở G30 StartImage, sau LoadImage 0x0, trước E01. Ba hash EFI, GPT và hai bảng FAT đã đối chiếu đúng; bộ thu log v2 đọc USB thật thành công nhưng chưa có boot log.

EDK2 stable201911 đang chọn DebugLib StdErr cho ứng dụng UEFI. [Constructor upstream](https://github.com/tianocore/edk2/blob/edk2-stable201911/MdePkg/Library/UefiDebugLibStdErr/DebugLibConstructor.c) gọi CreateEventEx trước hàm chính mà không kiểm tra hỗ trợ; EFI 1.x không bắt buộc có dịch vụ này. Chưa có báo cáo revision trực tiếp từ iMac này nên đây là hướng sửa có căn cứ, chưa phải nguyên nhân phần cứng đã được xác nhận.

Gói mới chọn Null DebugLib riêng cho ứng dụng Normal, loại bỏ constructor debug đó; log riêng của booPhan vẫn giữ. Thêm entry A00 trước constructors, A10/A11 quanh constructors, A20/A21 quanh hàm chính, A99 khi trả về. Các mốc dùng OutputString trực tiếp, không cấp phát/định dạng bằng Print. Giai đoạn trong ứng dụng cũng dùng chuỗi literal; phiên log ghi `normal_test=2`.

Chỉ biên dịch lại Normal x64 bằng GCC48/CentOS7 giống nền cũ, rồi thay `/ventoy/ventoy_x64.efi` trong payload đã thử. Kiểm tra hash chứng minh GRUB x64/IA32/ARM64, các EFI khác, cấu hình/menu và icon không đổi. Không chuyển sang WIMBOOT hoặc thay cách đọc ISO/WIM.

## Cài lên USB đang dùng

1. Lấy EXE tên `booPhan-1.0.0-imac-core-test2-<commit>-Windows.exe` từ release được liên kết trong PR #8. Đối chiếu SHA-256 với `INSTALLER-SHA256SUMS.txt` đi kèm.
2. Cắm đúng USB hiện tại vào Windows, mở bộ cài, chọn đúng USB theo model/dung lượng. Giữ GPT/MBR hiện có và cấu hình **Secure Boot Support OFF** đã dùng trong lượt đối chứng. Gói EFI tự build chưa có chữ ký được firmware tin cậy.
3. Chọn **Update/Cập nhật** để giữ ISO và dữ liệu. Không cần Install/cài lại/định dạng USB. Chờ thông báo hoàn tất rồi tháo an toàn.
4. Cắm vào cổng iMac đã biết hoạt động, giữ Option, chọn EFI Boot, chọn đúng ISO Socola và **Normal**. Menu giữ nguyên hình thức; gói mới được nhận biết bằng `BP-ENTRY A00 image entry - core test 2` và log `normal_test=2`.

## Xác nhận kết quả trong một lượt

- Đạt trên iMac khi Normal vào được môi trường boot của ISO; menu đẹp, LoadImage thành công hoặc WIMBOOT chạy không thay thế kết quả này. Sau đó kiểm tra lại cùng USB/ISO bằng Normal trên HP để phát hiện hồi quy.
- Nếu còn treo, chụp đúng màn hình cuối rồi quay lại macOS, dùng bộ thu log v2 hiện có một lần. Enter bỏ qua nhãn, nhập mật khẩu Mac nếu được hỏi, lấy ZIP trong Reports. Không tạo USB phụ, đổi GPT/MBR hoặc thử đi thử lại cùng cấu hình chỉ để có thêm ảnh giống nhau.
- G30 rồi không có A00: còn phải phân biệt StartImage với lời gọi console đầu tiên. A10 không có A11: khởi tạo thư viện. A20 rồi E01/E02: đã vào hàm chính, xem mốc cuối/logger để điều tra tiếp. A21/A99/G31: EFI đã trả về, xem mã trạng thái. Không suy diễn treo ở đọc WIM khi chưa tới mốc đó.

## Giới hạn nghiệm thu

Kiểm tra shim bằng firmware giả, build, FAT/readback và OVMF là bằng chứng kỹ thuật, không thay máy iMac thật. Khi gửi gói, phải ghi riêng kết quả các kiểm tra đó và trạng thái phần cứng chưa xác nhận. Không ghi “đã sửa xong iMac” trước kết quả Normal trên chính máy này.

Mã nguồn, workflow, proof hash, build log và gói triển khai được lưu trên GitHub cùng commit để tiếp tục mà không mất dữ liệu nghiên cứu. Các thay đổi giao diện/checklist đã làm dở được giữ riêng, không đưa vào phép thử lõi này.
