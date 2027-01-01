# Hướng dẫn văn phong

Trạng thái: đã duyệt ngày 2027-01-01, kể cả các câu mẫu.

## Giọng văn

- Không khí chung: truyện cổ tích ấm áp, xưng hô theo tuổi tác và quan hệ.
- Hiểu ý cả câu rồi viết lại như người Việt nói, không bám trật tự tiếng Anh.
- Lược chủ ngữ khi đã rõ. Không lặp "cháu", "cậu", "ta" ở mọi câu.
- Dùng trợ từ hợp nhân vật: nhé, đấy, chứ, hả, mà. Không câu nào cũng thêm.
- Hạn chế: "một cách", "điều đó", "hãy" đầu câu, "của" và "được/bị" thừa.
- Mỗi nhân vật chính có 5 câu mẫu đã duyệt (đang bổ sung dần theo từng wave). Đọc câu mẫu trước khi dịch.
- Dịch xong, đọc riêng bản Việt thành tiếng. Vấp chỗ nào thì viết lại chỗ đó.
- Giữ cá tính của từng nhân vật: cách nói, độ tuổi, mức trang trọng.
- Ưu tiên câu ngắn. Khung thoại nhỏ và tiếng Việt thường dài hơn tiếng Anh.
- Không thêm thông tin, lời giải thích hay câu đùa không có trong bản gốc.
- Giữ nguyên các gợi ý cần cho lối chơi: hướng đi, số lượng, tên vật phẩm, nút bấm.

## Xưng hô

- Xưng hô phụ thuộc vào cả người nói lẫn người nghe. Luôn tra `data/pronouns.csv`.
- Chưa rõ người nói hoặc người nghe thì ghi `UNCLEAR` kèm lý do, không đoán.
- Người nghe là `-` khi câu không nói với ai (biển báo, vật phẩm, menu). Câu dành cho người chơi thì bỏ chủ ngữ hoặc dùng "bạn".
- "Ta - ngươi" dành cho thần linh, Ganon và các nhân vật uy nghi khác. "Mày - tao" phải được duyệt riêng; đến nay chỉ được dùng khi các cậu bé Killer Bees nói với nhau, không dùng với Link hay khi cả nhóm nói với Ivan.
- Chưa có cặp xưng hô thì ghi `UNCLEAR` và báo cho agent chính (lead). Chỉ lead thêm dòng mới với trạng thái `proposed` để chờ duyệt.
- Không đổi xưng hô giữa chừng, trừ khi `scope` của dòng đó cho phép. `scope` ghi các id của từng giai đoạn: mỗi câu thuộc đúng một giai đoạn.
- Cột `self` và `address` là cặp mặc định. Được bỏ bớt đại từ khi câu vẫn rõ; không thay bằng cặp khác. Từ gọi kèm như "kiếm sĩ", "nhóc tép", "ngài Tiên" nằm ở cột `notes`.
- "Ta - ngươi": thần linh xa cách, Ganondorf và lời thách thức. Thần và tinh linh hiền hòa với Link dùng "ta - cậu". "Ta - nhóc" là giọng bề trên suồng sã của người thô lỗ hoặc thích ra vẻ, không mang vẻ uy nghi.
- Tiếng Anh gọi tên người nghe thì giữ tên, không thêm tên vào chỗ bản gốc không có.
- Nhân vật chưa rõ giới tính (Namali, Basht, Bisht, Pashli, Skett, Akoot, Butler, hộp thư, chuột): không gọi là anh, chị, ông, bà, chú, cô.

## Lựa chọn của người chơi

- Lựa chọn là lời của Link đáp lại người đang nói. Viết thật ngắn và bỏ chủ ngữ: "Có", "Không", "Để sau".
- Nếu bắt buộc phải có đại từ thì Link xưng "tôi". Chỉ với cặp kiểu họ hàng hoặc thầy trò mới đảo lại: người nói gọi Link là "cháu", "em", "con" hay "anh" thì Link xưng đúng từ đó.

## Tên riêng và thuật ngữ

- Luôn tra `data/glossary.csv`. Gặp thuật ngữ mới thì báo cho lead; chỉ lead thêm dòng với trạng thái `proposed` để chờ duyệt.
- Giữ tiếng Anh cho tên nhân vật, địa danh và vật phẩm, kể cả trong lời thoại: "Telescope", không phải "ống nhòm".
- Biệt danh có nghĩa do nhân vật tự đặt thì dịch: "Aryll's Lookout" là "Đài quan sát của Aryll".
- Chữ hoa trong bản gốc quyết định: "Bombs" là tên vật phẩm nên thành "Bomb", còn "bombs" trong câu là danh từ chung nên thành "bom".
- Tên tiếng Anh không mang "s" số nhiều và không mang "'s" sở hữu: "20 Rupee", "các Korok", "lời nguyền của Ganon". Ngoại lệ: khi chúng nằm trong tên ở `data/glossary.csv`, như "Hero's Bow", "Iron Boots" hay "Killer Bees".
- Không ghi kèm nghĩa trong ngoặc. Được thêm danh từ chung trước tên ngắn, như "đảo Windfall", nhưng không lặp nghĩa: không viết "đảo Windfall Island".
- Giữ tiếng Anh cho nút và nhãn menu: Items, Back, Select, Save, Options. Câu hỏi, hướng dẫn trong menu và mô tả vật phẩm thì dịch.
- Các chữ đã duyệt ở ticket 04, như "Tạm dừng" và "KẾT THÚC", vẫn là tiếng Việt.
- Danh hiệu như "Hero of Time" được quyết định từng cái. Mỗi tên và danh hiệu vẫn là một dòng thuật ngữ cần duyệt.
- Danh xưng đứng trước tên theo đúng dòng trong `data/glossary.csv`: "Công chúa Zelda", "Hoàng tử Komali", "cô Marie".
- Sáu mật khẩu của hải tặc (06967-06972) dịch theo thứ tự: Phù du, Kho báu, Con hà, Lính mới, Thân tình, Thuyền buồm.

## Chính tả và trình bày

- Lưu văn bản ở dạng Unicode NFC.
- Đặt dấu thanh kiểu cũ, trên âm đứng trước khi vần `oa`, `oe`, `uy` không có âm cuối: `hòa`, `khỏe`, `thủy`, `tùy`. Có âm cuối thì đặt trên âm sau: `hoàn`, `khoét`, `huỳnh`. `qu` là phụ âm: `quý`, `quỳ`.
- `i` hay `y`: viết `kỹ`, `lý`, `quý`, `hy vọng`, nhưng `bác sĩ`, `kiếm sĩ`, `hiệp sĩ`.
- Chữ viết hoa toàn bộ để nhấn mạnh thì giữ cách nhấn bằng chữ hoa, nhưng chỉ một hai từ. Dấu ba chấm là ba dấu chấm `...`.
- Số giữ chữ số như bản gốc. Dấu phân cách hàng nghìn là dấu chấm: `10.000 Rupee`.
- Không viết hoa mọi chữ cái đầu như tiêu đề tiếng Anh.
- Dấu câu đứng liền sau chữ, không có khoảng trắng phía trước.

## Giọng của vài nhân vật

- Orca: trang nghiêm, câu ngắn, hay hỏi "Con thấy sao?". Sturgeon: học thức, dài dòng, dễ cáu.
- Tetra: ra lệnh, châm chọc, tốt bụng ngầm. Zelda lúc mới lộ thân phận thì nhẹ và ngập ngừng, rồi trở lại là Tetra.
- King of Red Lions: trang trọng, hơi cổ, nghiêm mà như cha. Ganondorf: uy nghi, khinh miệt, đôi khi buồn.
- Gonzo: ồn ào, thô; với Tetra thì khép nép. Niko: trẻ con, khoe khoang, dễ hoảng.
- Medli: lễ phép, hăng hái. Komali: cộc lốc, rồi cởi mở. Makar và các Korok: trong trẻo, lễ phép.
- Zunari: vồn vã, lặp từ. Beedle: rao hàng to tiếng. Tingle: nịnh, phấn khích, hay tự gọi tên mình.
- Killer Bees: trẻ con ra vẻ giang hồ, dùng tiếng lóng nhẹ, không tục. Candy: 17 tuổi mà nói như thủy thủ già.
- Salvatore: chán chường khi là chính mình. Khi đóng đô đốc có giọng ngoại quốc: nhại nhẹ bằng vài chữ, vẫn phải dễ đọc.
- Tiếng lóng và phương ngữ chỉ gợi bằng từ ngữ, không viết sai chính tả hàng loạt.
- Dùng từ phổ thông, không dùng từ riêng của một vùng: "nhanh" không "lẹ", "dùng" không "xài", "giúp" không "giùm", "trẻ con" không "con nít", "xem" không "coi", "to" không "bự", "nhé" không "ha".

## Mã điều khiển và xuống dòng

- Giữ chính xác mọi mã dạng `<c:...>`, `<e:...>`, `<u:...>`: không sửa, xóa hay thêm.
- Được đổi vị trí mã trong câu khi trật tự từ tiếng Việt yêu cầu, nhưng giữ thứ tự các cặp mở và đóng.
- Mỗi khung thoại có 4 dòng. Bản gốc chèn dòng trống cho đủ 4 dòng để lật sang khung mới. Bản dịch được có số dòng khác bản gốc và được thêm khung khi câu quá dài, nhưng mỗi khung mới phải bắt đầu ở bội số của 4 dòng.
- Lựa chọn, biển báo, thư và menu giữ cách xuống dòng của bản gốc.
- Độ rộng dòng: đã đo trong game, 862 đơn vị còn vừa, 879 bị xuống dòng giữa chữ. Xem `docs/pack-findings.md`.

## Câu mẫu đã duyệt

Đã bỏ mã điều khiển và xuống dòng.

- Aryll (`message_msbt:03006`): Sao? Sao nào?! Anh thích không? Vì anh là anh trai em nên em mới cho mượn món quà đặc biệt này! Anh sướng nhất rồi còn gì?! Hi hi hi!
- Aryll (`message_msbt:03015`): L-Lỡ anh vào rừng rồi bị con chim to đùng đó tấn công thì làm sao?! Anh phải có gì để đánh đuổi nó chứ!!!
- Grandma (`message_msbt:02003`): Đừng xịu mặt thế, cháu ngoan của bà! Cứ mặc thử đi. Hôm nay là ngày vui mà! Từ hôm nay, cháu đã bằng tuổi người anh hùng trẻ trong các truyền thuyết rồi đấy. Chỉ mặc một ngày thôi, đừng ỉu xìu thế. Phải hãnh diện lên chứ, cháu!
- Grandma (`message_msbt:02058`): Quái vật nào lại nỡ bắt đi một đứa bé ngoan hiền, thơ dại như thế chứ?
- Orca (`message_msbt:02383`): Kiếm có thể làm điều thiện, cũng có thể gây điều ác. Nó phản chiếu trái tim người cầm nó. ...Nhưng e là con chưa thể có kiếm khi chưa học xong những điều căn bản!
- Sturgeon (`message_msbt:02420`): Ầm ĩ quá! Chú không im lặng được à!? Đồ đạc trên kệ của tôi rơi hết cả rồi, cái đồ phá làng phá xóm!
- Tetra (`message_msbt:03110`): Còn đứng ngây ra đó làm gì! Đi thôi! Phải trả con chim đó cả vốn lẫn lời!
- Quill (`message_msbt:03205`): Thôi nào! Ý tôi chỉ là, giá mà đám hải tặc to xác, dữ dằn các anh đừng mò đến hòn đảo yên bình này... Thì cô bé tội nghiệp kia đã chẳng bị con chim đó quắp đi.
- Gonzo (`message_msbt:03221`): Nghe này, nhóc tép, cô chủ bảo sao thì là vậy, nên có gì cần làm thì làm cho nhanh, nghe chưa?
- Niko (`message_msbt:03222`): Ê, nhóc tép! Nhóc sắp làm lính mới trên tàu hải tặc bọn anh hả? ...Vì lính mới nào cũng phải nghe lệnh anh đấy!
