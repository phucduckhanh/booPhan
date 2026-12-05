# Checklist booPhan 1.0.2

## Bản hoàn thiện 20261205-r2

- [x] Giữ 1.0.0 và 1.0.1; hoàn thiện tiếp 1.0.2, không đổi thành 1.0.1.
- [x] Bỏ chữ “(Auto)”, không thay cơ chế Secure Boot đã có; mặc định OFF.
- [x] Bỏ label UTF-8 khỏi autorun để Windows dùng nhãn Unicode thực; giữ hai bộ icon riêng và các tệp hỗ trợ ẩn.
- [x] Icon macOS qua NSWorkspace setIcon và kiểm FinderInfo; lối mở ở thư mục chính kit; bộ log riêng chỉ đọc.
- [x] Logo cửa sổ bộ cài 48 → 72 px theo DPI, nằm bên phải; mặc định tiếng Anh, giữ lựa chọn ngôn ngữ chủ động.
- [x] Đối chiếu master/v1.1.19 ddea24e; bổ sung NixOS/Plugson/ZSTD còn thiếu, giữ các bản vá đã có và sửa iMac Normal.
- [x] Ghi Edition/source lên EFI để phân biệt các lượt cùng số phiên bản; collector đọc lại từ EFI ẩn.
- [x] Full compile a94d3066 (run 47504482189) và gói cuối 61bee30c (run 47507355816) qua đủ 8 job; tải lại kiểm CRC/SHA, quyền chạy, marker EFI ẩn, EXE trong kit, tiếng Anh/logo và giấy phép. Bộ bằng chứng tải lại khớp cả 57 mục; giữ nguyên ZIP bằng chứng lượt đầu bên trong.
- [ ] Nghiệm thu Finder/Tuxera, ON và tốc độ WinPE trên máy thật; không suy ra từ mock/CI.

[Hồ sơ bản hoàn thiện](research/1.0.2-refresh.md). Các mục dưới đây ghi lại lượt 1.0.2 đầu.

- [x] Giữ OFF trực tiếp; ON chọn theo SecureBoot 0/absent/1, trạng thái lỗi không tự coi là OFF; không tắt firmware Secure Boot.
- [x] Bộ nạp phụ có entry/DebugLib cho EFI cũ, marker và log riêng; first-stage shim được giữ.
- [x] F6 có menu mặc định, giữ ưu tiên cấu hình riêng; rà F1–F6 và tham chiếu menu con.
- [x] Sửa hiển thị phần cứng và điều kiện firmware setup; phép đo tốc độ giữ helpers console.
- [x] Collector full/filtered fallback, thử lại, xác minh identity và phân biệt USB-visible-no-block-disk; tiếp tục chỉ đọc.
- [x] Full compile, native Windows, FAT/Normal OFF, menu/ON Auto QEMU, macOS, checksum/UI/đóng gói: run 47484603036 qua đủ bảy job, source 081874ff. Đã tải lại kiểm CRC/SHA/quyền chạy, đối chiếu EXE trong kit, bảy frame icon trên cả hai PE và ảnh giao diện. Bộ bằng chứng tải lại khớp cả 98 tệp trong manifest.
- [ ] Nghiệm thu ON/OFF trên iMac và HP thật; không hứa tự cứu khi treo trước bộ nạp phụ hoặc vượt kiểm tra chữ ký firmware.
- [ ] Tốc độ Normal sau Windows handoff và Finder/Tuxera vẫn cần đo/quan sát trên máy thật.

[Nghiên cứu 1.0.2](research/1.0.2-follow-up.md). Các yêu cầu icon/ẩn tệp/YES/theme/liên hệ và bằng chứng 1.0.1 bên dưới tiếp tục là mốc đối chiếu.

[Danh mục xác minh 1.0.2](research/1.0.2-validation.json). Bộ test, nghiên cứu, log/ảnh CI và các lượt kiểm tra chưa đạt được giữ trên GitHub; không đưa ISO, ảnh cá nhân hoặc báo cáo phần cứng gốc của người dùng vào bản phát hành.

---

# Checklist booPhan 1.0.1

Yêu cầu hiện hành 05/12/2026: rà soát, hoàn thiện và build 1.0.1. Giữ 1.0.0 làm mốc đối chiếu. [Nghiên cứu và bằng chứng mới](research/1.0.1-follow-up.md).

## Đã triển khai trong nguồn, cần qua kiểm tra gói

- [x] Normal giữ đường image-chain, không fallback WIMBOOT; giữ sửa constructor EFI 1.x đã vào ISO trên iMac thật. Bổ sung native I/O, lỗi đọc và cache giới hạn riêng Apple EFI 1.x.
- [x] Icon nhiều frame 16–256 cho EXE tải về, EXE bên trong, cửa sổ/thanh tác vụ. Dùng nhận diện hiện có, không thay logo đã duyệt.
- [x] Footer: booPhan ở trên, Based on Ventoy (longpanda)/GPL v3+ ở dưới; bản quyền; @phucduckhanh bấm tới Telegram, không in URL. Logo góc dưới cao 1.5 lần icon Refresh, nhiều frame và theo DPI.
- [x] Theme giữ bố cục/logo đã duyệt; hiển thị booPhan 1.0.1, @phucduckhanh và ghi công.
- [x] Hai bộ icon riêng cho ファン và booPhan, Windows autorun/ICO, macOS ICNS/custom-icon metadata. Chép tự động cả Install/Update; ẩn tất cả tệp hỗ trợ. Không bắt người dùng sửa Terminal bằng tay.
- [x] ESP ẩn/không tự cấp ký tự; dữ liệu ISO vẫn hiện. Thư mục trên EFI đổi booPhan, giữ fallback cũ và plugin `ventoy/ventoy.json` ở vùng dữ liệu. Không đổi tên hàm/giấy phép nội bộ tùy tiện.
- [x] Update giữ icon tùy chỉnh hợp lệ; nhận diện asset cũ dùng nhầm icon dữ liệu trên EFI và chuyển sang icon boot riêng. Kiểm tra bytes/độ dài/FAT sau thay icon.
- [x] Một hộp nhập YES cho thao tác xóa, nhận đủ 8 kiểu hoa/thường; ô trống, có focus; chỉ đúng từ được xác nhận; hướng dẫn ngắn, không ghi chú hoa/thường; không hỏi xóa lần hai. Update không cảnh báo sai là xóa vùng ISO.
- [x] Cài mới GPT/NTFS, Secure Boot Support OFF với binary chưa ký; lưu lựa chọn ở LocalAppData, nạp lại cả MBR và Secure Boot; Update giữ bảng phân vùng.
- [x] Bộ thu log macOS universal, có hướng dẫn mở riêng qua Gatekeeper và vị trí Reports; log Windows giữ ngoài thư mục tạm của EXE; commit/build/hash phân biệt gói.
- [x] Giữ nghiên cứu, test/log source trên GitHub; không đăng báo cáo/ISO/ảnh cá nhân. Dọn release/nhánh thử khi hết phụ thuộc, không xóa lịch sử nguồn.

## Cổng kiểm tra trước phát hành 1.0.1

- [x] Unit/regression: entry, FAT/LFN/dotfiles/hidden, GPT, YES, native I/O/cache, collector/audit.
- [x] Full build EDK2/GRUB/tools; ảnh FAT và direct-EFI qua fsck, hash/icon/metadata đúng; OVMF đi Normal tới ISO probe.
- [x] MSVC/NSIS thành công; chạy icon writer thật trên NTFS VHD tạm; kiểm tra icon EXE và ảnh giao diện từ gói.
- [x] Build bộ log universal; gói chung/guide/checksum được đối chiếu tải lại từ GitHub; v1.0.1 trỏ đúng commit.

## Nghiệm thu trên máy thật sau phát hành

- [x] iMac16,1: người dùng xác nhận 1.0.0 Normal đã tới desktop, còn chậm; log 080601 khớp bản phát hành.
- [ ] 1.0.1: đo F5 + Normal tới desktop trên iMac/HP; chưa kết luận tốc độ đã sửa.
- [ ] Finder NTFS/Tuxera: ICNS đúng hash nhưng root FinderInfo thiếu; thử công cụ kích hoạt native và kiểm tra hiển thị thực tế.
- [ ] HP Pro SFF 400 G9: đối chứng Normal, Install và Update giữ ISO.
- [ ] Xem hai icon Finder/Explorer, Startup Manager, EXE nhỏ/lớn và DPI thực tế. Kiểm tra cache/chính sách OS nếu metadata đúng mà UI chưa hiện.
- [ ] Các PC UEFI mới, USB-A/C, BIOS/CSM, T2/ARM cần ma trận thử riêng. Chuỗi CA 2011/2023, dbx/SBAT và ký tin cậy chưa được xác nhận; không quảng cáo hỗ trợ Secure Boot mọi máy chỉ dựa vào nút chọn.

## Bằng chứng mốc 1.0.0 (lịch sử)

Pipeline [47352060695](https://github.com/phucduckhanh/booPhan/actions/runs/47352060695) qua đủ sáu job, source đóng gói `158575d864ef2897eff0e99e145ed9af62fdb5f5`. Lõi được biên dịch tại `d03922deb73445eeae9d819a7ad920dbf3107458`; mọi đầu vào lõi/GUI/WinPE được đối chiếu giữ nguyên, SHA-256 payload/native trùng, các cổng compile/native/FAT-OVMF của run gốc đã pass. Chỉ đóng gói/preview/diagnostics/tài liệu thay đổi.

Đã tải lại và đối chiếu ba SHA trong gói; ZIP CRC đúng, có COPYING/hướng dẫn, script và binary macOS giữ quyền chạy, EXE trong kit trùng EXE tải riêng. Cả EXE NSIS và ứng dụng bên trong có bảy frame icon đúng byte nguồn. Ảnh UI thực tế có @phucduckhanh, hai dòng booPhan/Based và logo; mặc định GPT/NTFS. Bộ log universal được kiểm tra chữ ký, hai kiến trúc và đọc ảnh GPT/FAT không thay đổi hash.

Các ô phần cứng ở trên vẫn để trống có chủ đích: chưa có lượt thử tốc độ/hiển thị cuối của người dùng với chính gói hoàn thiện này.

## Sửa bổ sung 1.0.1

- [x] Nhánh EN_CHANGE bật/tắt OK theo từ nhập; test modal Windows thực và ảnh minh chứng, không thao tác đĩa.
- [x] Tiêu đề booPhan ver x.x.x; resource EXE đồng nhất VERSION.
- [x] F5 đo đường đọc USB, log CPU/RAM máy boot; không fallback WIMBOOT.
- [x] Icon native macOS riêng có đọc lại, collector tiếp tục chỉ đọc; log Windows không che lỗi truy vấn filesystem.
- [x] Chốt bằng chứng từ gói build, cập nhật release/checksum và tải lại đối chiếu.

## Bằng chứng bản 1.0.1

Full build [47467044794](https://github.com/phucduckhanh/booPhan/actions/runs/47467044794) qua đủ sáu job, nguồn `213fcf2461c76954ae8e9299b2604e9aecd4bf16`. Phiên bản trên binary/GRUB/log runtime đồng nhất 1.0.1. Đã tải lại và đối chiếu SHA/CRC/quyền chạy, hai PE có đủ bảy frame icon đúng nguồn. [Danh mục xác minh và giới hạn](research/1.0.1-validation.json). Tốc độ WinPE và hiển thị Finder/Tuxera trên máy thật vẫn để nghiệm thu, không đánh dấu hoàn tất chỉ từ CI.

## Lỗi được báo sau phát hành

- [ ] Secure Boot Support ON: người dùng báo iMac treo ngay khi chọn booPhan (05/12). Giữ OFF; dùng Update để đổi lại, giữ ISO. Khoanh vùng chuỗi nạp ON trước menu/Normal, cần log/hash và kiểm thử firmware riêng; chưa kết luận loader/hàm lỗi. [Hồ sơ](research/1.0.1-follow-up.md#báo-cáo-bổ-sung-0512-secure-boot-support-on-treo-sớm).
