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
- Giữ tiếng Anh cho tên nhân vật, giống loài và quái vật, kể cả trong lời thoại. Cũng giữ Wind Waker, Master Sword, Triforce và Rupee. Ngoại lệ: King of Red Lions dịch là "Vua Sư Tử Đỏ", Helmaroc King là "Đại Quái Điểu Helmaroc", Great Fairy là "Đại Tinh Linh", Queen of Fairies là "Nữ Hoàng Tinh Linh". Tên vật phẩm có ghi chú "Capital on every word" trong glossary thì viết hoa từng chữ ở mọi chỗ.
- Dịch tên các vật phẩm, hải đồ và bài nhạc khác: "Telescope" là "kính viễn vọng". Trong câu thì viết thường, làm nhãn thì viết hoa chữ cái đầu. Phần tên riêng vẫn viết hoa: "lá Deku".
- Địa danh thì dịch theo `data/glossary.csv` và viết hoa từng chữ, như "Lâu Đài Hyrule", "Thánh Điện Gió". Chỉ giữ tiếng Anh phần tên riêng: Hyrule, Windfall, Outset, Tingle, Ganon, Beedle.
- Biệt danh có nghĩa do nhân vật tự đặt thì dịch: "Aryll's Lookout" là "Đài quan sát của Aryll".
- Tên tiếng Anh không mang "s" số nhiều và không mang "'s" sở hữu: "20 Rupee", "các Korok", "lời nguyền của Ganon". Ngoại lệ: khi chúng nằm trong tên ở `data/glossary.csv`, như "Killer Bees".
- Không ghi kèm nghĩa trong ngoặc. Được thêm danh từ chung trước tên ngắn, như "đảo Windfall", nhưng không lặp nghĩa: không viết "đảo Đảo Windfall".
- Giữ tiếng Anh cho nút và nhãn menu: Items, Back, Select, Save, Options, Sea Chart. Câu hỏi, hướng dẫn trong menu và mô tả vật phẩm thì dịch.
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

- Aryll: lanh lợi, trẻ con, từ đơn giản; tiếng gọi "'Hoy" là "Anh ơiii!". Grandma: ấm áp, câu ngắn.
- Orca: ông thầy già thẳng thắn, hào sảng, câu ngắn; không dùng từ kiếm hiệp. "What say you?" khi rủ học kiếm là "Con học chứ?"; nếu câu trước đã hỏi "con có muốn học" thì là "Con thấy sao?". Sturgeon: học thức, dài dòng, dễ cáu.
- Tetra: ra lệnh, châm chọc, tốt bụng ngầm. Zelda lúc mới lộ thân phận thì nhẹ và ngập ngừng, rồi trở lại là Tetra.
- King of Red Lions: trang trọng, hơi cổ, nghiêm mà như cha. Ganondorf: uy nghi, khinh miệt, đôi khi buồn.
- Quill: lịch sự, khô khan. Gonzo: ồn ào, thô nhưng trung thành; với Tetra thì khép nép. Niko: trẻ con, khoe khoang, dễ hoảng.
- Medli: lễ phép, hăng hái. Komali: cộc lốc, rồi cởi mở. Makar và các Korok: trong trẻo, lễ phép.
- Zunari: vồn vã, lặp từ. Beedle: rao hàng to tiếng. Tingle: nịnh, phấn khích, hay tự gọi tên mình.
- Killer Bees: trẻ con ra vẻ giang hồ, dùng tiếng lóng nhẹ, không tục. Candy: 17 tuổi mà nói như thủy thủ già.
- Salvatore: chán chường khi là chính mình. Khi đóng đô đốc có giọng ngoại quốc: nhại nhẹ bằng vài chữ, vẫn phải dễ đọc.
- Tiếng lóng và phương ngữ chỉ gợi bằng từ ngữ, không viết sai chính tả hàng loạt.
- Giọng trung tính, hiện đại, dễ nghe cho mọi miền. Tránh từ cũ: "xịu mặt", "ỉu xìu", "sướt mướt", "tép riu", "trò trống".
- Mỗi câu thoại có nhiều nhất một thành ngữ hoặc từ khẩu ngữ mạnh. Ưu tiên từ đơn giản.
- Câu hướng dẫn thao tác ngắn gọn, cùng một thao tác thì viết giống hệt nhau: "gạt", "nhấn".
- Dùng từ phổ biến, cả nước nghe quen. Không cấm từ gốc miền Nam: từ nào phổ biến thì cứ dùng, như "coi như". Chỉ tránh từ mà người vùng khác khó hiểu hoặc nghe lạc giọng nhân vật.

## Mã điều khiển và xuống dòng

- Giữ chính xác mọi mã dạng `<c:...>`, `<e:...>`, `<u:...>`: không sửa, xóa hay thêm.
- Được đổi vị trí mã trong câu khi trật tự từ tiếng Việt yêu cầu, nhưng giữ thứ tự các cặp mở và đóng.
- Mỗi khung thoại có 4 dòng. Bản gốc chèn dòng trống cho đủ 4 dòng để lật sang khung mới. Bản dịch được có số dòng khác bản gốc và được thêm khung khi câu quá dài, nhưng mỗi khung mới phải bắt đầu ở bội số của 4 dòng.
- Lựa chọn, biển báo, thư và menu giữ cách xuống dòng của bản gốc.
- Độ rộng dòng: đã đo trong game, 862 đơn vị còn vừa, 879 bị xuống dòng giữa chữ. Xem `docs/pack-findings.md`.

## Câu mẫu đã duyệt

Đã bỏ mã điều khiển và xuống dòng.

- Aryll (`message_msbt:03006`): Sao? Sao nào?! Anh thích không? Vì anh là anh trai em nên em mới cho mượn món quà đặc biệt này! Anh thấy mình may mắn chưa?! Hi hi hi!
- Aryll (`message_msbt:03010`): Người đưa thư trông cứ kỳ kỳ, anh nhỉ?
- Aryll (`message_msbt:03015`): L-Lỡ anh vào rừng rồi bị con chim to đùng đó tấn công thì làm sao?! Anh phải có gì để đánh đuổi nó chứ!!!
- Aryll (`message_msbt:03030`): Vậy nên bà mới đợi anh về nhà! Bà đợi lâu lắm rồi...
- Aryll (`message_msbt:03032`): Hay anh về nhà xem bà cần gì đi?
- Grandma (`message_msbt:02003`): Đừng thất vọng thế, cháu ngoan của bà! Cứ mặc thử đi. Hôm nay là ngày vui mà! Từ hôm nay, cháu đã bằng tuổi người anh hùng huyền thoại rồi. Chỉ mặc một ngày thôi, đừng buồn nữa. Phải tự hào lên chứ, cháu!
- Grandma (`message_msbt:02007`): Đẹp quá, [Link]! Hợp với cháu lắm! Vừa khít! Tối nay bà sẽ mời cả làng đến mừng sinh nhật cháu, nên giờ bà phải lo chuẩn bị thôi. Bà sẽ nấu món súp cháu thích nhất! Ưmmm! Chắc cháu mong lắm rồi! Giờ cháu đi gọi em Aryll về cho bà nhé.
- Grandma (`message_msbt:02025`): Aryll đâu? Bà biết con bé ngoan, biết nghe lời, nhưng nó còn nhỏ lắm. Cháu đừng rời mắt khỏi em nhé.
- Grandma (`message_msbt:02030`): Sao vậy cháu? Có gì không ổn à? Chuyện gì mà đến bà cũng không kể được sao?
- Grandma (`message_msbt:02058`): Quái vật nào mà nỡ bắt đi một đứa bé ngoan hiền như vậy chứ?
- Orca (`message_msbt:02383`): Kiếm có thể làm điều thiện, cũng có thể gây điều ác. Nó phản chiếu trái tim người cầm. ...Nhưng phải học xong căn bản thì con mới được có kiếm!
- Orca (`message_msbt:02387`): Nhưng... nếu thấy cần luyện thêm thì cứ đến gặp ta.
- Orca (`message_msbt:02403`): Sẵn sàng chưa? Chạy thật nhanh rồi nhấn [nút] để ra đòn lăn. Hiểu rồi thì thử lăn vào tường xem. Làm đi con!
- Orca (`message_msbt:02422`): Thôi, bỏ chuyện đó đi, [Link]! Ta nhìn là biết con có tố chất. Nhưng ở đời này, có tài thôi chưa đủ. Con còn phải gan dạ nữa! Vậy nên ta sẽ dạy con kiếm thuật. Con học chứ?
- Orca (`message_msbt:02426`): Từ nay ngày nào cũng phải luyện tập. Nhân tiện, [Link], con có muốn học kiếm không? ~ Con thấy sao?
- Sturgeon (`message_msbt:02420`): Ồn ào quá! Chú im lặng một chút không được à!? Chú làm rơi hết đồ trên kệ của tôi rồi, đồ phá phách!
- Tetra (`message_msbt:03103`): Chà. Ăn mặc kiểu gì vậy? Mà thôi, kệ. Đây là đâu...?
- Tetra (`message_msbt:03109`): Chà, nó tử tế quá nhỉ!
- Tetra (`message_msbt:03110`): Còn đứng đó làm gì! Đi thôi! Phải cho con chim đó biết tay!
- Tetra (`message_msbt:03217`): Nhanh lên nào! Còn lề mề nữa là bọn tôi đi luôn đấy! Đừng tưởng bọn tôi không dám!
- Tetra (`message_msbt:03234`): Chà, khiên gì mà cũ nát vậy... Có chắc là còn dùng được không? Lỡ bị dằm đâm rồi khóc nhè thì sao? Mà thôi, kệ... Sẵn sàng rồi thì đi!
- Quill (`message_msbt:03205`): Thôi nào! Ý tôi chỉ là, nếu đám hải tặc to xác, đáng sợ các anh không đến hòn đảo yên bình này... Thì cô bé tội nghiệp kia đã không bị con chim đó bắt đi.
- Quill (`message_msbt:03218`): Chuyện này thật khủng khiếp, [Link]... Tôi thật sự rất tiếc. Tôi không thể đi thay cậu... nhưng nếu có chuyện gì, cứ đến đảo của tôi. Tôi sẽ cố hết sức giúp cậu.
- Gonzo (`message_msbt:03221`): Nghe này, nhóc tép, cô chủ nói gì thì cứ thế mà làm. Cần làm gì thì làm nhanh lên, rõ chưa?
- Gonzo (`message_msbt:03225`): Nhóc tép! Đã lên tàu hải tặc thì phải sẵn sàng làm hải tặc, rõ chưa? Còn nếu sợ rồi khóc lóc xin bọn ta thả xuống đâu đó thì chỉ có làm mồi cho cá mập!
- Niko (`message_msbt:03222`): Ê, nhóc tép! Nhóc sắp làm lính mới trên tàu hải tặc bọn anh hả? ...Lính mới nào cũng phải nghe lệnh anh hết!
- Niko (`message_msbt:03223`): Xin chàoooooo, lính mới hải tặc! Vĩĩĩĩĩnh biệt đống quần lót bẩn của hải tặc!
