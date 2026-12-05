# Feature — Chỉ rõ nguồn đã đổi và phần cần đối chiếu

- Nhánh `feat/source-change-status`, base `dev`, baseline `5981ef33a07e0da5dd0b03c61b2c206943105352` sau PR #163.
- Một PR độc lập, dự toán 300–460 dòng thêm + xóa. Dùng [pr-1-body.md](pr-1-body.md). Issue [#164](https://github.com/thomasMinh1995/firstframe-ai/issues/164).
- Đối chiếu bản nguồn đã giữ của Dàn cảnh và Kịch bản với nội dung hiện hành. Giữ bản kịch bản, góp ý lịch sử và bản PDF đã chọn theo đúng nguồn của chúng. Tính trạng thái từ dữ liệu đang có, không lưu cờ mới.

## Nghiệm thu

1. Khi Chất liệu, câu hỏi/câu trả lời Làm rõ, ngôn ngữ đầu ra hoặc mục Story plan thay đổi, ghi rõ tên phần đã đổi và báo Dàn cảnh/Kịch bản nào dùng nguồn chung đó. Nguồn chung thay đổi thì đánh dấu cần đối chiếu cả bản, vì dữ liệu chưa chỉ ra một cảnh riêng chịu ảnh hưởng.
2. Khi Dàn cảnh thay đổi, đối chiếu theo ID cảnh. Nêu trường đổi và cảnh kịch bản tương ứng. Thêm cảnh mới, bỏ cảnh và đổi thứ tự được báo ở phạm vi phù hợp. Đổi số phiên bản hoặc revision với nội dung giữ nguyên không tự tạo cảnh báo.
3. Khi xác minh được đích hiện tại, mở đúng mục hoặc trường. Với nguồn mất hoặc nguồn phiên bản khác, vẫn đọc được bản nguồn đã giữ. Việc mở vị trí đối chiếu chỉ đổi màn hình và tiêu điểm, giữ bản đang soạn và không gọi AI.
4. Khi dữ liệu cũ chỉ cho biết nguồn đã khác, nêu mức chắc chắn đó thay vì đoán tên trường. Bản đọc lịch sử và PDF tiếp tục dùng đúng snapshot đã chọn.

## Kiểm chứng

- RED trên dev bằng `pnpm test:browser:screenplay-mobile`. Ca mới tại 320/390 px kiểm sửa một trường của Dàn cảnh chỉ đánh dấu cảnh kịch bản tương ứng, mở nguồn hiện tại, rồi kiểm Story plan và Chất liệu thay đổi khiến cả bản cần đối chiếu. Giữ kỳ vọng toàn bộ ca cũ.
- GREEN bằng cùng ca. Kiểm thêm thay đổi chỉ về metadata và cảnh thêm/bỏ/đổi thứ tự trong test logic nếu browser chưa phủ.
- Dùng SQLite tạm và provider giả của fixture hiện có. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong `frontend/` trước khi mở PR; kiểm số dòng trên diff đã commit.

### Kết quả trên dữ liệu QA

- RED tại `5981ef3`: 16 ca cũ qua. Ca `nguon-can-doi-chieu` đỏ ở cả hai kích thước vì màn Viết thiếu mục báo cảnh kịch bản cần đối chiếu.
- GREEN: 18/18 ca browser qua. Ca mới xác nhận sửa cảnh Mái hiên chỉ đánh dấu cảnh 2, mở đúng diễn tiến hiện tại và quay về cảnh 2. Khi Chất liệu và Story plan đổi, cả bản cần đối chiếu. Bản kịch bản đã lưu vẫn khớp nguồn ban đầu.
- Typecheck, lint, 31 bộ test frontend, production build và `git diff --check` đạt. Test logic kiểm thêm nguồn khác, cảnh thêm/bỏ/đổi thứ tự, lựa chọn dàn cảnh, câu trả lời và mục Story plan đã bỏ.
