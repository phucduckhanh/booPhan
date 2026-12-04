# Checklist booPhan 1.0.0

Yêu cầu hiện hành ngày 04/12/2026: hoàn thiện đồng loạt và build bản đầu 1.0.0. Không tăng 1.0.2. Hồ sơ yêu cầu đầy đủ trước đó ở [research/yeu-cau-ban-tiep-theo.md](research/yeu-cau-ban-tiep-theo.md); các câu hoãn ở đó đã hết hiệu lực.

## Đã triển khai trong nguồn, cần qua kiểm tra gói

- [x] Normal giữ đường image-chain, không fallback WIMBOOT; giữ sửa constructor EFI 1.x đã vào ISO trên iMac thật. Bổ sung native I/O, lỗi đọc và cache giới hạn riêng Apple EFI 1.x.
- [x] Icon nhiều frame 16–256 cho EXE tải về, EXE bên trong, cửa sổ/thanh tác vụ. Dùng nhận diện hiện có, không thay logo đã duyệt.
- [x] Footer: booPhan ở trên, Based on Ventoy (longpanda)/GPL v3+ ở dưới; bản quyền; @phucduckhanh bấm tới Telegram, không in URL. Logo góc dưới cao 1.5 lần icon Refresh, nhiều frame và theo DPI.
- [x] Theme giữ bố cục/logo đã duyệt; hiển thị booPhan 1.0.0, @phucduckhanh và ghi công.
- [x] Hai bộ icon riêng cho ファン và booPhan, Windows autorun/ICO, macOS ICNS/custom-icon metadata. Chép tự động cả Install/Update; ẩn tất cả tệp hỗ trợ. Không bắt người dùng sửa Terminal bằng tay.
- [x] ESP ẩn/không tự cấp ký tự; dữ liệu ISO vẫn hiện. Thư mục trên EFI đổi booPhan, giữ fallback cũ và plugin `ventoy/ventoy.json` ở vùng dữ liệu. Không đổi tên hàm/giấy phép nội bộ tùy tiện.
- [x] Update giữ icon tùy chỉnh hợp lệ; nhận diện asset cũ dùng nhầm icon dữ liệu trên EFI và chuyển sang icon boot riêng. Kiểm tra bytes/độ dài/FAT sau thay icon.
- [x] Một hộp nhập YES cho thao tác xóa, nhận đủ 8 kiểu hoa/thường; ô trống, có focus; chỉ đúng từ được xác nhận; hướng dẫn ngắn, không ghi chú hoa/thường; không hỏi xóa lần hai. Update không cảnh báo sai là xóa vùng ISO.
- [x] Cài mới GPT/NTFS, Secure Boot Support OFF với binary chưa ký; lưu lựa chọn ở LocalAppData, nạp lại cả MBR và Secure Boot; Update giữ bảng phân vùng.
- [x] Bộ thu log macOS universal, có hướng dẫn mở riêng qua Gatekeeper và vị trí Reports; log Windows giữ ngoài thư mục tạm của EXE; commit/build/hash phân biệt gói.
- [x] Giữ nghiên cứu, test/log source trên GitHub; không đăng báo cáo/ISO/ảnh cá nhân. Dọn release/nhánh thử khi hết phụ thuộc, không xóa lịch sử nguồn.

## Cổng kiểm tra trước phát hành

- [ ] Unit/regression: entry, FAT/LFN/dotfiles/hidden, GPT, YES, native I/O/cache, collector/audit.
- [ ] Full build EDK2/GRUB/tools; ảnh FAT và direct-EFI qua fsck, hash/icon/metadata đúng; OVMF đi Normal tới ISO probe.
- [ ] MSVC/NSIS thành công; chạy icon writer thật trên NTFS VHD tạm; kiểm tra icon EXE và ảnh giao diện từ gói.
- [ ] Build bộ log universal; gói chung/guide/checksum được đối chiếu tải lại từ GitHub; v1.0.0 trỏ đúng commit.

## Nghiệm thu trên máy thật sau phát hành

- [ ] iMac16,1: cùng ISO/USB/cổng tốt, đo Normal tới desktop, gửi log mới. Bản core trước đã vào nhưng chậm; gói hoàn thiện chưa được người dùng thử.
- [ ] HP Pro SFF 400 G9: đối chứng Normal, Install và Update giữ ISO.
- [ ] Xem hai icon Finder/Explorer, Startup Manager, EXE nhỏ/lớn và DPI thực tế. Kiểm tra cache/chính sách OS nếu metadata đúng mà UI chưa hiện.
- [ ] Các PC UEFI mới, USB-A/C, BIOS/CSM, T2/ARM cần ma trận thử riêng. Chuỗi CA 2011/2023, dbx/SBAT và ký tin cậy chưa được xác nhận; không quảng cáo hỗ trợ Secure Boot mọi máy chỉ dựa vào nút chọn.
