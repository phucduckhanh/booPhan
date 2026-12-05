# Normal iMac: kết luận nghiên cứu

## Dữ kiện đã xác nhận

- Cùng USB/cấu hình/ISO: HP Pro SFF 400 G9 chạy Normal; iMac Late 2015 từng treo ở GRUB `G30 StartImage`, LoadImage trả 0, chưa vào E01. WIMBOOT chạy được. Một lỗi không thấy USB là cổng USB hỏng; USB phụ EFI Probe không hiện, không dùng làm bằng chứng lỗi GPT chung.
- iMac16,1 có revision EFI `0x0001000A` (1.10). SDK EDK2 stable201911 `UefiDebugLibStdErr/DxeDebugLibConstructor` gọi CreateEventEx trước main. Đây không phải dịch vụ bắt buộc trên EFI 1.x.
- Sửa riêng module Normal: `DebugLib=BaseDebugLibNull`, entry shim giữ hợp đồng constructor/destructor, marker OutputString không cấp phát trước constructor/main. Không thay WIMBOOT, không nạp cả WIM/ISO vào RAM.
- Core test 2, nguồn `3f460344183b4531d429f8ff255fb63bb3cf0e67`, đã build/OVMF thành công. Người dùng báo vào được ISO bằng Normal nhưng chậm. Báo cáo 04/12 xác nhận `che_do_image_chain`, phiên test 2, Apple EFI 1.10; từ EFI entry đến handoff khoảng 1 giây. Không đo được toàn bộ giai đoạn GRUB hoặc đọc WIM sau handoff.
- ISO Socola: 1,029,810,176 byte; SHA-256 `62c0e3120c2dddcd23dab12544f51f3bb022bb35f40badf4b9fc1b09efb7f39d`. Không lưu ISO/ảnh hoặc ZIP cá nhân vào repo.

## Hoàn thiện đường đọc cho 1.0.0

Đọc extent theo byte rồi quy về BlockSize/IoAlign thực tế; không làm mất nửa sector 4K, giới hạn mỗi lượt firmware 128 KiB. Bỏ vùng tạm lớn cho toàn yêu cầu và chỉ căn chỉnh tại từng lượt native. Truyền lỗi đọc qua nhánh vùng thực/ảo/remap; vùng đệm ảo chưa ánh xạ được điền 0. Đọc trước 64 KiB chỉ trên Apple EFI 1.x, giữ nguyên đường Normal; hủy cache khi ghi, đổi media hoặc đổi phiên. Không cache dữ liệu sau ISO override.

Mock BlockIo nghiêm ngặt kiểm tra 512/1024/2048/4096, IoAlign tới 16 KiB, ISO phân mảnh, ranh giới media, lỗi I/O/cấp phát và rò bộ nhớ. Với 32 yêu cầu tuần tự 2 KiB, cache giảm 32 lượt firmware còn 1 và byte trả về khớp. **Chưa chứng minh thời gian boot thực tế được cải thiện tương ứng**; cần thử lại gói hoàn thiện trên cùng iMac/USB/ISO.

Không ghi log trong mỗi lượt đọc hoặc tại ExitBootServices: tránh thêm I/O/cấp phát làm sai phép đo và memory map. Log ở các ranh giới an toàn trước bàn giao/được trả quyền; bộ thu đọc lại mà không sửa USB.

## Mốc đối chiếu

| Mốc | Commit | Kết quả |
|---|---|---|
| Nghiên cứu cũ 1.0.1 | c314a10b89a11bd5f186bc30167af1f520adaf39 | Có thay đổi I/O/ISO driver Apple; chưa giải quyết treo. Không nhập lại toàn bộ. |
| Normal test 1 | 627d9d6932a63c478a4a0da876275fc944ee0f38 | G30 treo trước entry; FAT/GPT/hash hợp lệ. |
| Core test 2 | 3f460344183b4531d429f8ff255fb63bb3cf0e67 | Entry fix; người dùng vào ISO Normal; chậm. |
| Thu log v2 | f14e5aff436a08f42d3fa491ce2619f403fc9c41 | Fallback diskutil text khi plist thiếu Whole; đã đọc USB thật. |

Các binary thử cũ có thể được dọn sau khi bản 1.0.0 mới được kiểm tra và phát hành; kết luận, source commits và kiểm thử được giữ. [Hồ sơ chi tiết](research/normal-imac-1.0.0-test.md), [checklist lịch sử](research/yeu-cau-ban-tiep-theo.md). Không coi một bản build/OVMF thành công là đã thử mọi máy/Windows ISO.

## Bản 1.0.0 hoàn thiện

Source đóng gói `158575d864ef2897eff0e99e145ed9af62fdb5f5`, core compile `d03922deb73445eeae9d819a7ad920dbf3107458`; pipeline 47352060695 qua sáu job. Các lần thử pipeline trước không đạt do công cụ kiểm tra/đóng gói (linker test library, VHD đã tháo, unzip hỏi ghi đè, cách đọc text control từ process khác, quyền đọc Actions), không được ghi thành lỗi boot phần cứng. Core compile/FAT/OVMF đã pass ở run 47347545733; đóng gói lại chỉ được phép sau đối chiếu toàn bộ đầu vào biên dịch và hash artifact.

EXE phát hành SHA-256: `b85eb8493f3099dcadf2aec153062422636a7cd78d8a6972868e61583eafa880`. Test/evidence không chứa ISO hoặc báo cáo cá nhân. Tốc độ iMac thật còn cần đo theo DEPLOY.md; chưa coi cache mock hay OVMF là đã sửa xong mọi trường hợp chậm.

Nguồn các nhánh thử cũ được giữ bằng tag `research/<tên-nhánh>`. Danh mục artifact cũ/hash/source và checkpoint ở [retired-builds.json](research/retired-builds.json); có thể bỏ release/tag phiên bản thử mà không mất nguồn đối chiếu.

Kết quả CI được lưu độc lập thời hạn giữ log ở [1.0.0-validation.json](research/1.0.0-validation.json). Bộ test/log cũ (kể cả nguồn/license Probe và log build 00474bc) đã được đối chiếu SHA và chuyển nguyên vẹn vào Test-Evidence/Legacy-Research trước khi xóa release cũ. Chỉ còn release sản phẩm v1.0.0 và nhánh master; tám checkpoint research giữ nguồn thử.

## Kết quả 05/12 và bản 1.0.1

1.0.0 đã vào desktop bằng Normal trên iMac; còn chậm. ICNS data trùng nguồn nhưng Tuxera chưa cung cấp FinderInfo root. Hộp YES thiếu xử lý sự kiện nên OK bị khóa; test validator cũ không đủ. Chi tiết, giới hạn và cách đo tiếp được lưu ở [hồ sơ 1.0.1](research/1.0.1-follow-up.md).

## Bản 1.0.2

[Nghiên cứu menu và Secure Boot Auto](research/1.0.2-follow-up.md) ghi ảnh F6 thiếu cấu hình, báo cáo IORegistry thấy USB nhưng danh sách filtered rỗng, sửa entry/DebugLib riêng VtoyShim, policy trạng thái firmware và kiểm tra menu. Kết quả 1.0.1 vẫn là mốc đối chiếu, không suy ra tính năng ON mới đã được thử trên iMac thật.
