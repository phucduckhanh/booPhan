# Phát triển và kiểm thử

Nguồn sản phẩm ở master, phiên bản trong VERSION. Bộ cài phát hành có BUILD-INFO.txt chứa commit/workflow; SHA256SUM.txt xác định đúng tệp. Không ghi đè artifact của commit khác vào cùng một lần phát hành. Lịch sử Git giữ các mốc nghiên cứu cũ.

## Kiểm tra cục bộ

```
python3 -m unittest discover -s tests -v
sh -n INSTALL/ventoy_pack.sh
sh -n INSTALL/tool/ventoy_lib.sh
sh tools/macos-diagnostics/build.sh /tmp/boophan-audit-build
```

Test chỉ dùng RAM/ảnh tệp thường. `tests/verify_windows_volume_icons.py` chạy Windows/MSVC trên NTFS VHD tạm, không chọn ổ vật lý. `verify_packaged_boot.py` chạy hàm chuyển direct-EFI thật trong bộ nhớ, xác minh icon/metadata/FAT. `uefi_normal_smoke.py` tạo ISO EFI probe, boot QEMU/OVMF, giữ ảnh và log; không thay thử Apple/WinPE thật.

## Build/phát hành

Workflow EFI partition regression kiểm tra PR/master. Workflow booPhan CI chạy thủ công trên commit đã chốt: chuẩn bị draft v<VERSION> với targetCommitish bằng SHA đầy đủ rồi dispatch. Full build dùng CentOS7/GCC48 và EDK2 stable201911, build GRUB/tools, đóng ảnh và chạy kiểm tra; Windows job biên dịch MSVC, kiểm tra VHD và đóng NSIS. macOS job biên dịch universal/ad-hoc diagnostics. Nhãn macos-15 theo danh sách runner được hỗ trợ; Windows job đầu build cả WinPE helpers Win32/x64, full pack dùng đúng các binary đó thay bản dựng sẵn. Gói dùng release assets thay Actions artifact storage đang đầy.

Chỉ publish draft sau khi các job và kiểm tra gói qua. Lưu build.log, kết quả OVMF, preview UI, BUILD-INFO, checksum ở release. Các image thử lớn không cần phát hành sản phẩm; giữ script tái tạo. Dọn các release thử cũ sau khi không còn workflow phụ thuộc.

`tools/build_windows_icons.py` tạo ICO đa frame từ PNG được duyệt (Pillow). `tools/fat_finder_metadata.py --prepare` chuẩn hóa metadata root và Hidden/System trên tệp FAT thường, không nhận device node. DebugLib Null chỉ áp cho ứng dụng Normal; giữ entry shim constructor/destructor, không áp toàn EDK2.

## Cập nhật bằng chứng

Ghi model/firmware/USB/cổng, commit, ISO hash, Normal/WIMBOOT, mốc cuối, thời gian và kết quả. Tách mock/OVMF khỏi phần cứng thật. Không đăng nguyên ZIP báo cáo có thông tin cá nhân, ISO hoặc ảnh máy; tóm tắt kỹ thuật trong RESEARCH.md và duy trì checklist phần cứng.

## Đóng gói lại mà không biên dịch lại lõi

Input `reuse_boot_source` chỉ nhận SHA đã ghi trong `DOC/research/validated-core.json`. Công cụ so sánh toàn bộ Git diff: mọi đầu vào biên dịch lõi/GUI/WinPE/icon/VERSION phải giữ nguyên; chỉ tài liệu, test, công cụ đóng gói/preview và diagnostics độc lập được thay đổi. Đối chiếu ba job gốc compile/native/FAT-OVMF đã pass và SHA-256 của cả payload/native ZIP trước khi dùng lại. Thay mã lõi phải bỏ input này để full build. BUILD-INFO ghi cả source đóng gói và source lõi đã biên dịch.
