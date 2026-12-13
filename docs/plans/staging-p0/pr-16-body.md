Closes #352

## Nghiệm thu qua Workspace
- `qa/verify-staging-brief-to-pdf` → `dev` tại `dcce5bc224ad89ea49161fc6aa04ab62f1384f0e`. 71 dòng thay đổi và ba tệp nhị phân. Dự toán 300 dòng. RED/GREEN N/A vì chỉ cập nhật tài liệu và bằng chứng kiểm thử.
- [Hướng dẫn và bằng chứng](https://github.com/thomasMinh1995/firstframe-ai/blob/qa/verify-staging-brief-to-pdf/docs/testing/staging-352-brief-to-pdf.md) gồm ảnh thật và GIF 9 bước. Google Login qua HTTPS, tạo mới, tải lại đúng nháp, nhận cả hai cảnh, chọn bản và tải PDF. Không góp ý thủ công.
- Đã đối chiếu 6/6 bước với 36 quan sát Langfuse, đúng SHA, 17/17 phản hồi có dữ liệu và 15/15 khối. 429 ở lần góp ý cuối sau khi hai cảnh đã viết xong. PDF một trang đúng bản đã chọn.
- Metric v1 trượt ở dàn cảnh 1 vì thừa một lượt kéo. Cảnh 2 tự khôi phục câu hỏi và dừng đúng. Ước lượng diễn thử 49–75 giây. PR hoàn thành việc kiểm tra và ghi lỗi, không xác nhận kịch bản đạt chất lượng.
- Khi tắt Gemini có sự cố đầy ổ gốc. Đã khôi phục dịch vụ, kiểm SQLite và dữ liệu sau khởi động lại. Không gắn billing.

## Kiểm tra
- `python -m pytest -q` trên SQLite tạm tắt dotenv đạt 1315, bỏ qua 1. Frontend `npm ci`, `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` đạt 37 bộ. Mobile 48/48.
- Kiểm ảnh, liên kết nội bộ, PDF render và phiếu `scripts.metric_v1` trong thư mục QA riêng. Không đưa tệp thô, định danh người dùng hoặc mã trace vào Git.
