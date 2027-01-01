# Thử font tiếng Việt trong game

Bản mod này chỉ để xem chữ (ticket 06), không phải bản dịch. Nó thay 23 dòng chữ, phần còn lại vẫn là tiếng Anh.
Câu thử không khớp với cảnh là bình thường. Đã thử trong game ngày 2027-01-01, kết quả ở
`docs/tasks/06-font-game-test.md`. Các nhãn như "ĐỒ VẬT" và "Lưu" chỉ để thử chữ: bản dịch giữ nhãn menu bằng tiếng Anh.

Tạo mod: `python3 tools/build_font.py --write`, rồi `python3 tools/build_test_mod.py`. Kết quả là
`dist/font-test-vi.wwhdmod`.

## Cài

1. Sao lưu file save.
2. Tắt mod `wind-waker-vi` nếu đang bật: hai mod thay cùng một file.
3. Cài và bật `font-test-vi.wwhdmod` theo `docs/mod-setup.md`, chọn tiếng Anh, khởi động lại game.
4. Chơi bằng một Quest Log trống.

## Xem và chụp

Ở cảnh Aryll, "câu 1" là câu tiếng Việt đầu tiên. Trước đó cô bé gọi bằng một hai câu tiếng Anh, và giữa chừng cũng có
thể xen câu tiếng Anh.

Mỗi dòng chụp một ảnh. Lỗi thì chụp thêm ảnh phóng to.

| | Chỗ xem | Chữ hiện ra | Cần để ý |
| --- | --- | --- | --- |
| 1 | Màn hình tiêu đề | "Nhấn nút bất kỳ" | Có chữ này là mod đã chạy |
| 2 | Nhập tên | "Nhập tên của bạn." | Bàn phím đủ chữ. Gõ thử một tên, tên hiện đúng |
| 3 | Tên đảo lúc vào game | "Đảo Ễ Ỗ Ẫ Ẵ Ẳ Ử Ợ ữ ợ ẳ ỹ" | Dấu không bị cắt, không dính nhau |
| 4 | Aryll ở tháp canh, câu 1 | 67 chữ thường | Đủ chữ, không có ô vuông |
| 5 | Câu 2 | 67 chữ hoa | Như trên. Dòng đầu không bị cắt dấu phía trên |
| 6 | Câu 3 | "gyqpj" xen với chữ hoa nhiều dấu | Dấu không chạm chân chữ của dòng trên |
| 7 | Câu 4 | A-Z, a-z, số, dấu câu | Chữ gốc vẫn như cũ, chữ Việt đều nét và thẳng hàng với chữ gốc |
| 8 | Câu 5 và 6 | Các dòng A đến H, dài dần | Dòng nào còn thấy dấu `\|` ở cuối, dòng nào bị cắt, tràn khung hay xuống dòng |
| 9 | Câu 7 | "Chữ màu" | Màu đúng chỗ, dấu cùng màu với chữ |
| 10 | Câu 8 | Một dòng quá dài, rồi "Dòng hai." | Game cắt, thu nhỏ hay tự xuống dòng. "Dòng hai." nằm ở đâu |
| 11 | Nói chuyện lại với Aryll | Cả bảng chữ, 3 khung | Chụp lại nếu lỡ các câu trên. Có đủ 3 khung |
| 12 | Nút menu trên màn hình GamePad | "ĐỒ VẬT", "BẢN ĐỒ", "BÌNH THƯ" | Vừa nút, dấu không bị cắt |
| 13 | Tạm dừng | "Tạm dừng" | Không bị cắt hai đầu |
| 14 | Lưu game | "Bạn có muốn lưu không?", "Lưu", "Hủy" | |
| 15 | Hết máu | "KẾT THÚC" | Đủ cả hai từ, kể cả khi chữ bay vào từng cái một |
| 16 | Một câu có biểu tượng nút, vẫn là tiếng Anh, như lúc Aryll chỉ cách dùng Telescope | Biểu tượng nút | Vẫn như cũ |

Nếu sau này chơi tới trò đua thuyền, chụp thêm "BẮT ĐẦU!" (rộng hơn khung khoảng 5%), "Hoàn hảo!" và "Không được
Rupee nào...". Không cần chờ phần này.

## Độ rộng của các dòng A đến H

Đơn vị là tổng độ rộng chữ của `CKingMsg`. Theo file layout, khung chữ rộng khoảng 875.

| A | B | C | D | E | F | G | H | Dòng quá dài |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 804 | 816 | 828 | 842 | 851 | 862 | 879 | 891 | 1385 |

## Gửi lại

- Các ảnh trên, và số thứ tự của câu không hiện ra.
- Phiên bản game, và dòng `[text]` có `permanent_2d_UsEnglish.pack` trong file log.
- Xong thì tắt mod thử này, khởi động lại game.
