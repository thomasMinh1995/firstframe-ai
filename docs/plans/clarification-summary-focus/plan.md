# P2 · Đưa tiêu điểm tới phần FirstFrame đã hiểu sau Làm rõ

- Loại `fix`. Theo dõi tại [issue 255](https://github.com/thomasMinh1995/firstframe-ai/issues/255).
- Nhánh `fix/clarification-summary-focus` từ `origin/dev` tại `7746763bd5a0d56b8cf24e632f46a0acad0ed703`. PR độc lập vào `dev`. Dự toán 75–175 dòng thêm và xóa, tối đa 499.
- Mục 4/8 của đợt rà Workspace theo ý đồ tác giả. Có thể kiểm thử và review trên dev hiện tại. Dùng [mẫu thân PR](pr-1-body.md).

## Hiện trạng và nghiệm thu

Sau lần Làm rõ đầu tiên ở 320 px, tiêu điểm tới ô trả lời và phần AI đã hiểu nằm phía trên màn hình.

Sau lần phân tích đầu, đưa tiêu điểm nhìn thấy tới Điều FirstFrame đã hiểu. Tab tới Chỉnh ý tưởng và điều muốn giữ rồi tới các câu trả lời theo thứ tự. Giữ cách chọn câu hỏi mới khi tác giả yêu cầu Làm rõ thêm.

## Kiểm thử

1. RED tại SHA nền với `node tests/clarification-summary-focus.browser.cjs`. Fixture SQLite tạm và Chrome ở 320×900, 390×900, 1440×900. Ca kiểm chờ đúng dự án trước khi thao tác.
2. GREEN sau khi sửa hành vi với cùng lệnh và cùng kỳ vọng. Rà cách trình bày theo [DESIGN.md](../../../DESIGN.md).
3. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` cùng bộ browser mobile và các bộ có liên quan. Kiểm toàn bộ diff cho giới hạn dòng.
4. Tự review diff trên GitHub, theo dõi toàn bộ check áp dụng trên đúng SHA head.

## Kết quả kiểm thử

- RED tại `7746763` với cùng ca trình duyệt. The first clarification must focus the understanding summary before its questions.
- GREEN trên Chrome với SQLite QA tạm ở 320×900, 390×900 và 1440×900.
- Qua chuỗi `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, gồm 31 bộ test frontend. Bộ browser mobile qua 46/46 ca.

## Theo dõi lỗi CI sau đồng bộ dev

- Head `942f9d9`, nền `92e87d6`. [Job browser](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/47856638842/job/146759263934) thấy phần tóm tắt nhưng kiểm tiêu điểm thất bại ở ca 320 px.
- Tái hiện bằng bản production và fixture trước khi sửa. Kiểm thứ tự hiển thị kết quả, bỏ khóa biểu mẫu và chuyển tiêu điểm. Giữ nguyên các kỳ vọng về tiêu điểm nhìn thấy và thứ tự Tab ở cả ba kích thước.
- Cập nhật cùng PR #264, chạy lại các kiểm tra liên quan, xác nhận CI rồi mới squash merge.
- Tái hiện ở 320 px khi làm chậm trình duyệt. Tiêu điểm được gọi lúc khối Làm rõ còn khóa bằng `inert`. Bản sửa hiển thị kết quả, mở khóa và chuyển tiêu điểm trong cùng lần cập nhật giao diện.
- Qua lại ca gốc ở 320×900, 390×900, 1440×900 và tám lượt khi làm chậm trình duyệt. Qua các kiểm tra frontend và 46/46 ca browser mobile.
