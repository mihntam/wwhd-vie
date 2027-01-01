# Hướng dẫn văn phong

Trạng thái: bản nháp, chờ duyệt. Chưa có câu mẫu nào được duyệt.

## Giọng văn

- Không khí chung: truyện cổ tích ấm áp, xưng hô theo tuổi tác và quan hệ.
- Viết tiếng Việt tự nhiên như lời nói, không dịch từng chữ.
- Giữ cá tính của từng nhân vật: cách nói, độ tuổi, mức trang trọng.
- Ưu tiên câu ngắn. Khung thoại nhỏ và tiếng Việt thường dài hơn tiếng Anh.
- Không thêm thông tin, lời giải thích hay câu đùa không có trong bản gốc.
- Giữ nguyên các gợi ý cần cho lối chơi: hướng đi, số lượng, tên vật phẩm, nút bấm.

## Xưng hô

- Xưng hô phụ thuộc vào cả người nói lẫn người nghe. Luôn tra `data/pronouns.csv`.
- Chưa rõ người nói hoặc người nghe thì ghi `UNCLEAR` kèm lý do, không đoán.
- Người nghe là `-` khi câu không nói với ai (biển báo, vật phẩm, menu). Câu dành cho người chơi thì bỏ chủ ngữ hoặc dùng "bạn".
- "Ta - ngươi" dành cho thần linh, Ganon và các nhân vật uy nghi khác. "Mày - tao" phải được duyệt riêng.
- Chưa có cặp xưng hô thì ghi `UNCLEAR` và báo cho agent chính (lead). Chỉ lead thêm dòng mới với trạng thái `proposed` để chờ duyệt.
- Không đổi xưng hô giữa chừng, trừ khi `scope` của dòng đó cho phép.

## Tên riêng và thuật ngữ

- Luôn tra `data/glossary.csv`. Gặp thuật ngữ mới thì báo cho lead; chỉ lead thêm dòng với trạng thái `proposed` để chờ duyệt.
- Giữ tiếng Anh cho tên nhân vật, địa danh và vật phẩm, kể cả trong lời thoại: "Telescope", không phải "ống nhòm".
- Giữ tiếng Anh cho nút và nhãn menu: Items, Back, Select, Save, Options. Câu hỏi, hướng dẫn trong menu và mô tả vật phẩm thì dịch.
- Các chữ đã duyệt ở ticket 04, như "Tạm dừng" và "KẾT THÚC", vẫn là tiếng Việt.
- Danh hiệu như "Hero of Time" được quyết định từng cái. Mỗi tên và danh hiệu vẫn là một dòng thuật ngữ cần duyệt.

## Chính tả và trình bày

- Lưu văn bản ở dạng Unicode NFC.
- Đặt dấu thanh nhất quán. Đề xuất kiểu `hòa`, `thủy` (chờ duyệt).
- Không viết hoa mọi chữ cái đầu như tiêu đề tiếng Anh.
- Dấu câu đứng liền sau chữ, không có khoảng trắng phía trước.

## Mã điều khiển và xuống dòng

- Giữ chính xác mọi mã dạng `<c:...>`, `<e:...>`, `<u:...>`: không sửa, xóa hay thêm.
- Được đổi vị trí mã trong câu khi trật tự từ tiếng Việt yêu cầu, nhưng giữ thứ tự các cặp mở và đóng.
- Mỗi khung thoại có 4 dòng. Bản gốc chèn dòng trống cho đủ 4 dòng để lật sang khung mới. Bản dịch được có số dòng khác bản gốc và được thêm khung khi câu quá dài, nhưng mỗi khung mới phải bắt đầu ở bội số của 4 dòng.
- Lựa chọn, biển báo, thư và menu giữ cách xuống dòng của bản gốc.
- Độ rộng dòng: đã đo trong game, 862 đơn vị còn vừa, 879 bị xuống dòng giữa chữ. Xem `docs/pack-findings.md`.

## Câu mẫu đã duyệt

Chưa có.
