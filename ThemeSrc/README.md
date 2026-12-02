# Nguồn giao diện menu khởi động booPhan

Các ảnh trong `INSTALL/grub/themes/ventoy/` được tạo bằng `make_assets.py`:

```sh
python3 ThemeSrc/make_assets.py ThemeSrc/logo_source.png INSTALL/grub/themes/ventoy
python3 ThemeSrc/preview.py INSTALL/grub/themes/ventoy ThemeSrc/preview.png
```

Cần Pillow, font Inter (chữ booPhan) và DejaVu Sans (ảnh xem trước).
`preview.png` chỉ là ảnh mô phỏng gần đúng, không phải ảnh chụp GRUB thật.

Phông chữ menu (`INSTALL/grub/fonts/dejavu_sans_*.pf2`) tạo bằng `grub-mkfont`:

```sh
R="-r 0x20-0x7E,0xA0-0x24F,0x300-0x36F,0x1E00-0x1EFF,0x2010-0x206F,0x20AC-0x20AC,0x2190-0x21FF,0x25A0-0x25FF"
grub-mkfont -s 13 -o dejavu_sans_13.pf2 $R DejaVuSans.ttf
grub-mkfont -s 15 -o dejavu_sans_15.pf2 $R DejaVuSans.ttf
grub-mkfont -s 15 -o dejavu_sans_bold_15.pf2 $R DejaVuSans-Bold.ttf
```

Ký tự ngoài các dải trên (tiếng Trung, Nhật...) vẫn hiển thị nhờ `unicode.pf2`.
