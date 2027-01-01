# What is known about the pack

Measured on `original/permanent_2d_UsEnglish.pack` on 2027-01-01. This file holds no game text.

- SHA-256: `fa48e23be34d6c7141a5ebee951afc4bb722ce1e2ecdf515562d4ba0d2a05a7f`
- 221 members, 68 of them message archives with one MSBT each, 5040 messages in all.
- Every MSBT rebuilds byte for byte from the JSON of `tools/extract.py`.
- A pack rebuilt by `tools/build_mod.py` without translations equals the original byte for byte.
- The font test mod was tested in the game on 2027-01-01, with ZeldaWWHDRecomp v0.6.3. No build with a translation has
  been tested yet.

## Message ids

An id is unique within its archive only. `07444` is in both `message3` and `message4`, where the second
one is empty. Layout archives reuse ids such as `T_Btn_00`.

| Dialogue archive | First id | Last id |
| --- | --- | --- |
| `message_msbt` | 00060 | 03235 |
| `message2_msbt` | 03301 | 26510 (all but the Hylian text end before 06566) |
| `message3_msbt` | 06566 | 10761 |
| `message4_msbt` | 07444 | 14509 (all but 7 messages start at 10801) |

## Text boxes

The dialogue style has 4 lines and a width of 700. In 1280 of 1328 cases, text after a blank line starts at
a multiple of 4 lines: blank lines fill up a box so that the next sentence starts a new one. See
"Long lines in the game" for what happens to a line that is too long.

Line width, as the sum of the `CKingMsg` character widths in the main message window (style 298), without
messages that change the text size and without counting icons or values that the game fills in:

| Text | Longest line | 99% of lines are at most |
| --- | ---: | ---: |
| English | 872 | 812 |
| PT-BR 1.0.9 | 889 | 858 |

Use 862 as the limit, the widest line seen to fit in the game (see below). The message layout agrees: its pane is 700 wide and draws `CKingMsg` at 0.8 of
its size, which is 875 of these units.

### Window widths

Measured on 2027-01-01 from the style list of `CKing_msbp.szs` and the layouts. The dialogue windows draw `CKingMsg`
at 0.8 of its size, so a pane holds width / 0.8 units. Only style 298 was tried in the game.

| Style | Window | Pane width | Lines | Units | Widest original line |
| ---: | --- | ---: | ---: | ---: | ---: |
| 298 | main message window | 700 | 4 | 875 | 862 seen to fit |
| 293, 294, 295 | event window (item get and others) | 650 | 4, 1, 2 | 812 | 805 |
| 299 | scroll (signs, posters, letters) | 650 | 4 | 812 | 812 |
| 220, 221 | item menu explanations | 706 | 4 | 882 | 877 with reserves |
| 292 | message without a window | 1100 | 3 | 1375 | 838 |
| 302 | opening narration | 1100 | 2 | 1375 | 808 |
| 403 | warp question | 700 | 4 | 875 | 551 |

The choices of the main window have panes of their own (`T_Choise2_00`, `T_Choise3_00`), 410 wide, which is 512
units. The widest original choice line is 505.

### Values that the game fills in

`tools/linewrap.py` reserves room for them. None of these reserves was checked in the game:

- The player's name: 272 units, 8 characters as wide as "W", the widest letter or digit (34; a few symbols are 35). The
  limit of 8 characters is not in the pack.
- Names of a bidder, items and a password: 461, the widest item name of `data/glossary.csv`. The widest `ItemName`
  message of the original is 354.
- Numbers: 96, 4 digits. Where the sentence around a number has no unit word, the widest form of the unit in
  `unitString` is added (148 for Rupees). The pack does not say which value gets which unit.
- The amount selectors: 269, the widest selector template in `unitString`.
- Icons: 54, the widest advance in `CKingPic`.

A translated unit that is wider than the English one raises its reserve.

### Text size and choices

`<c:0:2:XXXX>` sets the text size in percent. Four choice messages of the original have 5 lines in a box of 4 (07208, 07313,
07316 and 10210); how the game shows them is not checked.

### Long lines in the game

Seen in the game with the font test mod, main message window:

- A line of 862 units fits. A line of 879 wraps, so the limit lies between them, as the 875 of the layout says.
  Widths from 863 to 878 are not tested.
- The game wraps a line at the character that no longer fits, also inside a word: "thuyền" became "thuy" and "ền".
  So the export must break the lines itself.
- The extra line counts for the box: a fourth line that no longer fits moves to the next box.

### How the PT-BR translation handles line breaks

Measured on 2027-01-01 from the published text of https://github.com/fabricioply/Wind-Waker-HD-PT-BR, commit
`ec93ad9bb5104d74805b6de5970b5331c8fa327b`. The repository has no license: nothing was copied from it. Its
wrapping tool is not published, and its authors say that they have not checked every screen in the game.

- Of 3598 messages in the main window, 2776 keep the English line count, 554 have fewer lines and 268 have
  more. 47 need one more text box.
- After a blank line, 25% of its paragraphs do not start at a multiple of 4 lines, against 3% in English. That
  may split sentences between boxes; the effect in the game is unverified.

## Control codes

Names come from the pack's own project file, `CKing_msbp.szs`.

| Token | Meaning |
| --- | --- |
| `<c:0:0:..>`, `<c:0:2:..>`, `<c:0:3:..>` | ruby, text size, text color (`ffff` seems to restore the color) |
| `<c:1:0:>` to `<c:1:1:>` | text between them appears at once |
| `<c:1:2:..>` to `<c:1:6:..>` | return, close, end, step, wait |
| `<c:1:7:..>` to `<c:1:10:..>` | choices |
| `<c:1:11:..>`, `<c:1:12:..>` | capital letter, position in the credits |
| `<c:2:0:..>` | the player's name |
| `<c:2:1:..>` and up | a number or name filled in by the game, such as a price or a score |
| `<c:3:..>` | button and symbol icons |
| `<c:4:..>`, `<c:5:..>`, `<c:6:..>` | sound, camera, character animation |

## Speakers

The first attribute byte is the pack's `CharacterName` value. `tools/extract.py` writes its name as
`speaker`. The four main archives use 141 values in 4284 messages.

It is reliable enough to start from: names fit the text in all sampled lines, including the characters who
introduce themselves. That was a sample, not a check of every line. Its limits:

- `Sturgeon` and `Orca` are swapped: the 115 messages of `Sturgeon` are spoken by Orca, and the 26 of `Orca` by
  Sturgeon. `data/speakers.csv` gives the right name for every value, and `docs/story.md` lists single wrong lines.
- It never names the listener.
- 1013 messages have a system or group value: `-`, `GettingItems`, `ItemName`, `ItemExplanation`,
  `Options`, `OptionExplanation`, `Narration`, `Sign`, `Poster`, `StoneTablet`, `Letter`, `MapScreen`,
  `Figurine`, `AuctionEvent`, `GeneralMessage`, `Postbox`, `GBAconnection` (Tingle and his family),
  `Korog-All-`, `AllPirates` and similar ones.
- `-` also covers a few spoken lines: 03452 to 03454, 05074 and 13943.
- A message can hold both an NPC's line and the player's choices.
- 15 messages are katakana, the Hylian text: 23401 to 23417, 24472, 24474, 25001, 25002, 26510.

## Fonts

All are big-endian BFFNT. Free cells are those after the last glyph. `CKingMsg`, `CKingMain` and `CKingMainL` were
decoded: their free cells are blank. For the other fonts that is not checked, and the format is inferred from
the format number and the sheet size.

| Font | Cell | Sheets | Format | Cells | Free | Kanji | Kana |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| `CKingMsg` | 42x50 | 4 of 1024x1024 | 12, BC4 | 1840 | 9 | 1235 | 177 |
| `CKingMain` | 62x74 | 2 of 1024x1024 | 12, BC4 | 416 | 30 | 75 | 177 |
| `CKingMainL` | 103x125 | 4 of 1024x1024 | 12, BC4 | 288 | 17 | 2 | 170 |
| `CKingZelda` | 42x44 | 1 of 256x1024 | 12, BC4 | 110 | 10 | 0 | 83 |
| `CKingRuby` | 20x19 | 1 of 128x1024 | 12, BC4 | 306 | 139 | 0 | 166 |
| `CKingPic` | 54x54 | 1 of 256x1024 | 14, 32 bits per pixel | 72 | 32 | 0 | 0 |

Of the 134 accented Vietnamese letters:

| Font | Missing | Present |
| --- | ---: | --- |
| `CKingMsg` | 102 | àáãâèéêìíòóõôùúýÀÁÃÂÈÉÊÌÍÒÓÕÔÙÚÝ |
| `CKingMain` | 123 | àáâèéêìíóÁÉ |
| `CKingMainL` | 132 | éÉ |
| `CKingZelda`, `CKingRuby`, `CKingPic` | 134 | none |

The message window layouts use `CKingMsg`, the item menu uses `CKingMsg` and `CKingMain`, and only 5 layouts
(pause, game over, boat race) use `CKingMainL`. `CKingZelda`, `CKingRuby` and `CKingPic` have no Latin
letters at all, so they need no Vietnamese ones.

A layout message id names its text pane, if needed with the parts that hold it (`L_Map_00-T_Deco_00`) or with a
suffix. `tools/bflyt.py` reads the font of each pane. 12 archives have no layout in this pack, so their font is unknown:
`E3ThankYou`, `E3Title`, `EndingEnd`, `Opening`, `SaveData`, `SelectController`, `StaffRoll`, `StartSequeneBG`, `Title`,
`dummyMiiverse`, `rubyString` and `unitString`. 5 messages of `MenuMiiverseContent` use `CafeStd`, which is not in
the pack either; 59 more match no pane there and may use it too.

### Sheet layout

Confirmed on the three Latin fonts by decoding them into complete, readable images. `tools/build_font.py` also
puts every block back and gets the original bytes. That shows that no block is lost; only the readable images
show that the layout is right.

- A BC4 block is 8 bytes for 4x4 pixels. Blocks are in the Wii U's 2D tiling with 2 pipes and 4 banks. The
  sheets are slices of one array texture: sheet N uses the bank number XOR N.
- Sheets are stored upside down. In the upright image, glyph 0 is at the top left, and glyphs run row by row.
  Each cell has a 1 pixel gap on its left and above it.
- BC4 loses precision: a block holds at most 8 gray levels. `tools/bffnt.py` copies blocks without changed
  pixels and encodes only the others. Cells can share a block; there the pixels of the other cell stay exact,
  and the drawn glyph takes the loss.
- A glyph is white (255) with a gray outline (about 128) on 0.
- The width table gives left bearing, glyph width and advance. The glyph width is the right edge of the drawn
  pixels for most glyphs. Glyphs start at the left edge of their cell.
- Free cells have no entry in the width table.

### Room for the Vietnamese letters

The approach is in "Font approach" below. "Unused" means that no message in the pack contains the character.

| Font | Needed | Free cells | Unused kanji | Unused hiragana | Unused katakana |
| --- | ---: | ---: | ---: | ---: | ---: |
| `CKingMsg` | 102 | 9 | 1219 | 57 | 25 |
| `CKingMain` | 123 | 30 | 68 | 57 | 25 |
| `CKingMainL` | 132 | 17 | 2 | 53 | 23 |

- `CKingMsg` has plenty of room. `CKingMain` fits with 25 hiragana cells.
- `CKingMainL` cannot hold all 132 letters without another sheet: it has at most 95 cells to use.
- All three have grave, circumflex, tilde, period and hyphen. Only `CKingMsg` has a separate acute; the
  other two have it only as part of letters such as É.
- Layout files hold their own default text, and some of it is Japanese. `tools/build_font.py` counts those
  characters as used in the font that shows them, together with the characters of all messages. Other packs of the game were not checked.

### How the fonts are built

- The 102 new letters of `CKingMsg` take its 9 free cells and 93 kanji cells. In all three fonts the sheets keep
  their size, count and format.
- White strokes with a gray outline of about 3.6 pixels match the original glyphs of `CKingMsg`. The
  best fit is about 4.8 for `CKingMain` and 4.5 for `CKingMainL`.
- `CKingMain` gets 123 letters: 30 in free cells, 48 in kanji cells and 45 in kana cells.
- `CKingMainL` shows only 5 texts: the pause title, game over, and the start, perfect result and failure of the
  boat race. Their proposed Vietnamese needs 14 new letters, and ợ is built on ơ, so 15 of its 17 free cells are
  used. By calculation "BẮT ĐẦU!" is 526 wide and its pane 500; how the game shows that is not tested.
  The game over and boat race failure layouts also have panes for one character (`T_Char_*`). In the game, "KẾT THÚC"
  shows whole and is animated letter by letter; the boat race texts are not tested. The other texts of those layouts use another font.
- Writing the width and character tables of the three Latin fonts anew gives the original bytes.
- In `CKingMsg`, the white part of a letter can use rows 3 to 46 of the 50 rows. Capitals start at row 11, and lower case
  without ascenders at row 19. So a capital has room for one mark above it: two marks stand side by side, with
  the circumflex or breve centered as in Â and Ă (the user asked for that) and the tone mark to its right.
  A tilde never stands beside another mark (the user ruled that out): Ẵ, Ẫ, Ễ and Ỗ have it centered on top, with
  flatter marks on a letter that is 3 rows shorter in `CKingMsg`, and 6 or 7 rows shorter in `CKingMain`.
- A few edge pixels differ by up to 77 of 255 from the drawn letter, because of the texture format.

### Font approach

- Keep the game's original Latin glyphs unchanged. Do not replace them with a TTF.
- Compose Vietnamese letters from the game's own glyphs plus diacritics.
- Reuse marks already in each font: grave, circumflex, tilde, period, hyphen, and acute in `CKingMsg`.
  `CKingMain` and `CKingMainL` have no separate acute: take it from a letter such as É.
- Take the missing marks from glyphs of the same font, so that they keep its style: in `CKingMsg` the
  hook above from `²`, the breve and horn from parts of `O`; in the menu fonts the hook from `?` without its dot,
  the breve from `(` turned on its side, the horn from the comma. Do not draw them freehand.
- Keep per-letter mark offsets in `fonts/offsets.json` so they can be tuned by hand.
- For stacked capitals, try the tone mark beside the circumflex or breve first, then flatter marks, then
  a slightly shorter base letter. A tilde never stands beside another mark: center it on top.
- Reuse kanji/kana cells only after checking that no message in the pack uses them.
- For CKingMainL, add only the letters its texts need. Ask before adding a sheet.
- Before building, render a PNG per font next to the original a-z and A-Z, and wait for the user's
  approval. Show all 134 letters for `CKingMsg` and `CKingMain`, and only the added letters for
  `CKingMainL`.

## Message counts per speaker value

`Samples` are the first, middle and last message id.

| Id | Messages | Samples |
| ---: | ---: | --- |
| 0 | 30 | 00704, 07450, 14509 |
| 2 | 46 | 02001, 02037, 02061 |
| 3 | 42 | 03001, 03022, 04421 |
| 4 | 19 | 02201, 02210, 03227 |
| 5 | 16 | 02301, 02309, 03226 |
| 6 | 115 | 02381, 02439, 02496 |
| 7 | 26 | 02420, 02513, 02525 |
| 8 | 26 | 02601, 02614, 02626 |
| 9 | 52 | 02701, 02727, 03228 |
| 10 | 16 | 02801, 02810, 02917 |
| 11 | 13 | 02819, 02905, 02915 |
| 12 | 194 | 00102, 00244, 00355 |
| 13 | 22 | 01401, 01412, 01422 |
| 14 | 169 | 01501, 03410, 05772 |
| 15 | 24 | 00801, 00833, 00845 |
| 16 | 91 | 00401, 00451, 00509 |
| 17 | 14 | 01101, 01108, 06964 |
| 18 | 4 | 04107, 04109, 04148 |
| 19 | 80 | 03102, 04213, 06928 |
| 20 | 79 | 00601, 00644, 00703 |
| 21 | 5 | 01702, 01704, 01706 |
| 22 | 11 | 00410, 00468, 00491 |
| 23 | 1 | 00610 |
| 24 | 19 | 01113, 01122, 05611 |
| 25 | 30 | 03106, 06901, 06934 |
| 26 | 5 | 04116, 04118, 04147 |
| 27 | 24 | 04001, 04013, 04024 |
| 28 | 46 | 13501, 13524, 13546 |
| 29 | 3 | 04110, 04111, 04112 |
| 30 | 49 | 03222, 06936, 06966 |
| 31 | 14 | 04113, 06902, 06935 |
| 32 | 105 | 03901, 03954, 04057 |
| 33 | 32 | 01533, 03218, 06307 |
| 34 | 61 | 05001, 05035, 25002 |
| 35 | 42 | 05201, 05409, 05429 |
| 36 | 10 | 05009, 05102, 05312 |
| 37 | 4 | 05109, 05111, 05309 |
| 38 | 8 | 05126, 05130, 05133 |
| 39 | 9 | 05134, 05138, 05310 |
| 40 | 5 | 05112, 05114, 05116 |
| 41 | 4 | 05106, 05108, 05308 |
| 42 | 7 | 05122, 05125, 05313 |
| 43 | 6 | 05117, 05120, 05311 |
| 44 | 30 | 05142, 05157, 05171 |
| 45 | 13 | 03801, 03807, 03813 |
| 46 | 19 | 04301, 04310, 04319 |
| 47 | 10 | 07001, 07006, 07010 |
| 48 | 26 | 07201, 07214, 07227 |
| 49 | 24 | 07501, 07513, 07524 |
| 50 | 39 | 07301, 07321, 07342 |
| 51 | 52 | 07401, 07442, 13237 |
| 52 | 9 | 01452, 01456, 01460 |
| 53 | 34 | 07601, 07629, 07646 |
| 54 | 7 | 03852, 03855, 03858 |
| 55 | 34 | 07701, 07718, 07911 |
| 56 | 28 | 07811, 07825, 07840 |
| 57 | 15 | 07901, 07922, 07929 |
| 58 | 16 | 08901, 08909, 08919 |
| 59 | 59 | 09901, 09930, 09962 |
| 60 | 20 | 03301, 03311, 03320 |
| 61 | 65 | 10001, 10045, 10078 |
| 62 | 7 | 07101, 07104, 07107 |
| 63 | 2 | 00060, 00061 |
| 64 | 29 | 10101, 10115, 10130 |
| 65 | 79 | 03501, 03540, 03579 |
| 66 | 18 | 10202, 10211, 10232 |
| 67 | 82 | 10301, 10348, 10389 |
| 68 | 14 | 02101, 05284, 05290 |
| 69 | 16 | 10401, 10409, 10416 |
| 70 | 20 | 03401, 23401, 23417 |
| 71 | 2 | 06924, 06929 |
| 72 | 6 | 06967, 06970, 06972 |
| 73 | 33 | 06007, 06050, 06066 |
| 74 | 115 | 06101, 06516, 06657 |
| 75 | 34 | 04470, 06217, 06515 |
| 76 | 8 | 06301, 06316, 06319 |
| 77 | 8 | 06303, 06322, 06325 |
| 78 | 6 | 06308, 06327, 06329 |
| 79 | 7 | 06403, 06406, 06409 |
| 80 | 1 | 06401 |
| 81 | 1 | 06402 |
| 82 | 61 | 10501, 10531, 10561 |
| 83 | 67 | 10601, 10634, 10667 |
| 84 | 61 | 10701, 10731, 10761 |
| 85 | 6 | 04472, 24472, 26510 |
| 86 | 55 | 04450, 13612, 13661 |
| 87 | 48 | 05652, 05679, 13670 |
| 88 | 22 | 05672, 13652, 13669 |
| 89 | 6 | 03821, 03824, 03826 |
| 90 | 10 | 04501, 04506, 04510 |
| 91 | 10 | 04551, 04556, 04560 |
| 92 | 17 | 00804, 00816, 00846 |
| 93 | 67 | 06701, 06734, 06767 |
| 94 | 36 | 06801, 06819, 06837 |
| 95 | 11 | 02053, 03325, 06831 |
| 96 | 111 | 10801, 10856, 14221 |
| 97 | 6 | 06310, 06331, 06333 |
| 98 | 8 | 06312, 06336, 06339 |
| 99 | 16 | 06550, 06558, 06565 |
| 100 | 14 | 06251, 06266, 06276 |
| 101 | 18 | 06253, 06270, 06282 |
| 102 | 7 | 05901, 05904, 05907 |
| 103 | 29 | 05250, 05264, 05278 |
| 104 | 9 | 06450, 06454, 06458 |
| 105 | 16 | 12001, 12019, 12026 |
| 106 | 10 | 12008, 12013, 12017 |
| 107 | 28 | 10901, 10915, 10934 |
| 108 | 13 | 10918, 11001, 11007 |
| 109 | 1 | 00800 |
| 110 | 10 | 00066, 00071, 00075 |
| 111 | 21 | 07468, 11105, 13240 |
| 112 | 13 | 07471, 11201, 13241 |
| 113 | 18 | 07474, 11304, 13242 |
| 114 | 53 | 12101, 12127, 12153 |
| 115 | 35 | 07497, 11415, 13244 |
| 116 | 17 | 11502, 11510, 13245 |
| 117 | 21 | 11601, 11611, 13246 |
| 118 | 21 | 11701, 11711, 11721 |
| 119 | 26 | 07465, 11808, 13239 |
| 120 | 21 | 12201, 12211, 12221 |
| 121 | 32 | 07462, 12311, 13238 |
| 122 | 6 | 11901, 11904, 11906 |
| 123 | 17 | 07477, 12404, 13247 |
| 124 | 16 | 12501, 12509, 12516 |
| 125 | 34 | 12407, 12814, 12830 |
| 126 | 52 | 12901, 12927, 12953 |
| 127 | 116 | 12699, 12763, 14120 |
| 128 | 35 | 12601, 12618, 12635 |
| 129 | 2 | 03827, 03828 |
| 130 | 76 | 01584, 13038, 13075 |
| 131 | 35 | 13401, 13418, 13435 |
| 132 | 19 | 13301, 13310, 13319 |
| 133 | 25 | 13701, 13713, 13725 |
| 134 | 8 | 06340, 06344, 06347 |
| 135 | 41 | 13901, 13922, 13942 |
| 136 | 24 | 13801, 13813, 13824 |
| 137 | 10 | 14001, 14006, 14010 |
| 138 | 12 | 07109, 07115, 07120 |
| 139 | 134 | 14301, 14368, 14434 |
| 141 | 1 | 00832 |
| 142 | 4 | 00811, 00829, 00837 |
