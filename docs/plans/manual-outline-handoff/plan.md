# P0 · PR 05 · Từ dàn cảnh đến bản viết tay

Refs #968 · feat/manual-outline-handoff → dev · 31b5cb0ec16e1ffe01a7a1ecbe96b4a2a41ced75 · dự toán 350 dòng.

- Tách nhánh theo yêu cầu. Dùng API hiện có cho đường bình thường. Thử ghép #958 (mẫu khung) và #966 (cảnh báo) trên bản sao riêng. Không sửa API, lịch sử hay PDF. PR 05a xử lý trường hợp chỉ còn lịch sử.
- M05–06. Dùng mẫu Lá thư trong fixture mobile, chỉ trường thiếu, mở đúng cảnh bằng bàn phím, đối chiếu nguồn đã lưu và thay đổi thời lượng. Cho lưu nháp. Giữ thông báo lưu và kiểm tra lại khi mất phản hồi.
- M07–08. Chỉ cho xác nhận sau 422 đúng hợp đồng. Hiện lý do, cho quay lại, ràng buộc phiên bản và mã yêu cầu. Không tự gửi lại khi có lỗi hoặc đổi nguồn. Nhắc số cảnh của bản đọc trước khi tải, kể cả lịch sử.
- Đỏ trên dev rồi xanh với node tests/manual-handoff.cjs <thư mục JS đã biên dịch> và hai ca tu-viet trong pnpm test:browser:screenplay-mobile. Kiểm pnpm typecheck, lint, test, build và git diff --check. Thử Chrome ở 320, 390 và desktop. Dùng CSS, focus và nhãn VI/EN hiện có.
- M01. Trên bản ghép, dùng ý tưởng Chiếc ô của #966, mở lại, tự viết, tải PDF khi tắt AI. Kiểm số cảnh, nội dung, lịch sử và yêu cầu mạng. Dừng nếu mất chữ, sai nguồn hoặc có yêu cầu sinh tự động. Quay lại frontend trước PR và đối chiếu bản lưu, lịch sử, PDF trên bản sao.

## Nghiệm thu trên bản ghép riêng

1. Dùng bản sao backend #966 tại be9b5847 với SQLite mới, AI_PROVIDER=disabled, FIRSTFRAME_SCREENPLAY_IMPORT=false. Dùng frontend PR 05 với thay đổi #958 tại 9fdb2151. Không nạp .env. Theo dõi yêu cầu POST từ Chrome.
2. Tạo dự án mới từ giao diện, nhập “Phim gồm đúng 2 cảnh. Lan mang ô về tiệm.”, chọn Tự viết khung truyện. Chỉ viết Mở đầu rồi Lưu và dàn cảnh. Đóng và mở lại dự án qua URL. Tự thêm Tiệm xe và Bàn làm việc ở 1280 px. Lặp lại ở 390 px, chỉ thêm Tiệm xe.
3. Lưu dàn cảnh. Mở nguồn ở Viết & sửa và bắt đầu. Bản một cảnh cần xác nhận, bản đủ hai cảnh mở ngay. Chỉ nhập hành động, đợi Đã lưu, sang Đọc & xuất. Tải PDF và đọc lại bằng pypdf. Cả hai đã in đúng cảnh và chữ, không có analysis hoặc lệnh sinh nội dung.
4. Hai tab 320 px cùng mở dự án một cảnh. Dùng Space để chọn tạo bản khác, Enter để yêu cầu mở. Tiêu điểm ở Quay lại kiểm tra, Tab tới Vẫn mở bản để tự viết. Chữ trắng trên nền #383e79 đạt 9,84:1. Viền focus #5253ac rộng 3 px trên nền #fffdf7 đạt 6,47:1. Tab xác nhận trước nhận 200. Tab còn lại nhận 409 và không tự thử lại. Bản cũ còn nguyên trong lịch sử và lựa chọn PDF không đổi.
5. Ca nguon-can-doi-chieu trên cả hai chiều rộng phát hiện hai mục đối chiếu khi đã có kịch bản. Chỉ hiện so sánh nguồn dàn cảnh khi chưa có kịch bản hoặc đã chọn bắt đầu bản khác. Giữ đối chiếu kịch bản hiện hành.
