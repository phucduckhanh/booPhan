# Phát triển và kiểm thử

## Build bản thay thế cùng số phiên bản

Giữ các release đang dùng trong lúc kiểm tra. Tạo draft candidate riêng trỏ đúng SHA của nhánh, rồi chạy `ci.yml` với input `release_tag` là tag candidate. Cổng `release-context` yêu cầu draft và target đúng GITHUB_SHA, nên không thể vô tình ghi vào release đã công bố. Draft có thể trỏ SHA hoặc tên nhánh; CI quy về commit và vẫn bắt buộc đúng GITHUB_SHA. Ví dụ: `gh workflow run ci.yml --ref <nhánh> -f release_tag=v1.0.0`.

Docker cần nguồn nhận diện đầy đủ: `BOOPHAN_BUILD_SOURCE="$(git rev-parse HEAD)" docker compose up --abort-on-container-exit --exit-code-from ventoy`. Không phụ thuộc Git được cài trong container. Bộ cài ghi VERSION/BUILD_EDITION/source trên EFI; bộ thu đọc lại kể cả EFI đang ẩn.

Chỉ dùng `reuse_boot_source` sau khi bốn job cố định của đúng nguồn lõi đã thành công, toàn bộ đầu vào biên dịch giữ nguyên và cả hai hash artifact khớp validated-core.json. Khi chỉ đóng gói/tài liệu thay đổi, ghi riêng package source và compiled core source; không đổi nhãn binary cũ thành một lõi mới. Giấy phép ZSTD và các thành phần được kèm trong EXE/kit.

Nguồn sản phẩm ở master, phiên bản trong VERSION. Bộ cài phát hành có BUILD-INFO.txt chứa commit/workflow; SHA256SUM.txt xác định đúng tệp. Không ghi đè artifact của commit khác vào cùng một lần phát hành. Hồ sơ nghiên cứu các lượt thử trước nằm trong lịch sử Git.

## Kiểm tra cục bộ

```
python3 -m unittest discover -s tests -v
sh -n INSTALL/ventoy_pack.sh
sh -n INSTALL/tool/ventoy_lib.sh
sh tools/macos-diagnostics/build.sh /tmp/boophan-audit-build
```

Test chỉ dùng RAM/ảnh tệp thường. `tests/verify_windows_yes_dialog.py` chạy modal/resource Windows thật (8 dạng YES, focus, clear/invalid/cancel), không liên kết API đĩa; lưu ảnh OK bật. `tests/verify_windows_volume_icons.py` chạy Windows/MSVC trên NTFS VHD tạm, không chọn ổ vật lý. `verify_packaged_boot.py` chạy hàm chuyển direct-EFI thật trong bộ nhớ, xác minh icon/metadata/FAT. `uefi_normal_smoke.py` tạo ISO EFI probe, boot QEMU/OVMF, giữ ảnh và log; không thay thử Apple/WinPE thật.

## Build/phát hành

Workflow EFI partition regression kiểm tra PR/master. Workflow booPhan CI chạy thủ công trên commit đã chốt: chuẩn bị một draft release trỏ tới commit đó rồi dispatch với `release_tag`. Full build dùng CentOS7/GCC48 và EDK2 stable201911, build GRUB/tools, đóng ảnh và chạy kiểm tra; Windows job biên dịch MSVC, kiểm tra VHD và đóng NSIS. macOS job biên dịch universal/ad-hoc diagnostics. Nhãn macos-15 theo danh sách runner được hỗ trợ; Windows job đầu build cả WinPE helpers Win32/x64, full pack dùng đúng các binary đó thay bản dựng sẵn. Gói dùng release assets thay Actions artifact storage đang đầy.

Chỉ publish draft sau khi các job và kiểm tra gói qua. Lưu build.log, kết quả OVMF, preview UI, BUILD-INFO, checksum ở release. Các image thử lớn không cần phát hành sản phẩm; giữ script tái tạo. Dọn các release thử cũ sau khi không còn workflow phụ thuộc.

`tools/build_windows_icons.py` tạo ICO đa frame từ PNG được duyệt (Pillow). `tools/fat_finder_metadata.py --prepare` chuẩn hóa metadata root và Hidden/System trên tệp FAT thường, không nhận device node. DebugLib Null và entry có marker áp riêng cho Normal và VtoyShim, giữ constructor/destructor, không áp toàn EDK2.

## Khoá Secure Boot

Full build ký các EFI bằng khoá riêng của booPhan, lưu trong secret `BOOPHAN_SB_KEY` của repo (khoá riêng + chứng chỉ, dạng PEM). Thiếu secret thì job `build` dừng. Docker CentOS 7 không có `sbsign`, nên ảnh boot được dựng chưa ký rồi `tools/sign_boot_payload.py` ký trên máy chạy CI (mtools + sbsigntool): ký `grubx64_real.efi`, ghi SHA-256 mới vào `fbx64.efi`, ký `fbx64.efi` và các EFI phụ, chép chứng chỉ thành `ENROLL_THIS_KEY_IN_MOKMANAGER.cer`. `tests/verify_packaged_boot.py` kiểm tra chữ ký và chứng chỉ không phải của Ventoy.

Tạo khoá (một lần, trên máy của chủ repo; giữ bản sao `booPhan-SB.key` an toàn):

```
openssl req -new -x509 -newkey rsa:2048 -nodes -sha256 -days 7300 -subj "/CN=booPhan Secure Boot/" -keyout booPhan-SB.key -out booPhan-SB.crt
cat booPhan-SB.key booPhan-SB.crt | gh secret set BOOPHAN_SB_KEY -R phucduckhanh/booPhan
```

Giữ nguyên khoá qua các phiên bản: đổi khoá thì mọi máy đã nạp phải nạp lại trong MokManager. Input `reuse_boot_source` không ký lại payload cũ.

## Ghi nhận thử phần cứng

Ghi model/firmware/USB/cổng, commit, ISO hash, Normal/WIMBOOT, mốc cuối, thời gian và kết quả. Tách mock/OVMF khỏi phần cứng thật. Không đưa ZIP báo cáo có thông tin cá nhân, ISO hoặc ảnh máy lên repo.

## Đóng gói lại mà không biên dịch lại lõi

Input `reuse_boot_source` chỉ nhận SHA đã ghi trong `tools/validated-core.json`. Công cụ so sánh toàn bộ Git diff: mọi đầu vào biên dịch lõi/GUI/WinPE/icon/VERSION phải giữ nguyên; chỉ tài liệu, test, công cụ đóng gói/preview và diagnostics độc lập được thay đổi. Đối chiếu bốn job cố định compile/native/FAT-OVMF/menu-auto đã pass và SHA-256 của cả payload/native ZIP trước khi dùng lại. Thay mã lõi phải bỏ input này để full build. BUILD-INFO ghi cả source đóng gói và source lõi đã biên dịch.

EFI lấy phiên bản qua header sinh từ VERSION trong EDK2/build.sh. Chốt gói đối chiếu chuỗi nhận diện trong binary, GRUB và log runtime OVMF, kiểm tra có đủ module F5 testspeed. Công cụ icon macOS ghi metadata tách khỏi collector chỉ đọc, có self-test trên thư mục tạm; chạy `booPhan-icons --self-test ICON/VolumeRoot/.VolumeIcon.icns` sau build.

Có cổng `boot-menu-and-auto` riêng, ngoài Normal/FAT: trên ảnh tổng hợp, thêm serial để kiểm tra mở/quay lại F1–F6, list/tree có thư mục, chạy testspeed thật; một VM riêng dùng ảnh ON chưa chuyển direct để kiểm tra nhánh Auto. Ghi bằng chứng `menu-*`/`auto-*`; mô phỏng SecureBoot=1 chỉ kiểm tra policy ở unit, không thay chữ ký/firmware thật. `BooPhanShimEntryPoint` và log SecureBoot giúp phân biệt dừng trước entry/constructor/main/route. Không hạ bốn job cố định bằng dữ liệu proof tùy ý.
