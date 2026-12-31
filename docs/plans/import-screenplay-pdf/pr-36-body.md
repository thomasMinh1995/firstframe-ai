Refs #894

## P36 · Nhận tên người nói có chú thích đứng riêng

- `fix/pdf-cue-qualifiers` → `dev` tại `393bb0188b62ceb945ab8bca6b913a9082889365`. [Kế hoạch P35–P37](p35-p37.md). Dự toán 140–260 dòng.
- Chỉ đề xuất vai khi tên, ngoặc và dòng lời kế tiếp cùng khớp. Giữ nguyên nhãn in và yêu cầu tác giả duyệt. Không thay đổi quy tắc thoại cùng dòng hay PDF v2.
- Từ frontend, sau khi biên dịch `pdfReview.ts` vào `$OUT`, chạy `node tests/pdf-review.cjs "$OUT"`. Trên nền cũ, tên và hai dòng lời thành ba dòng hành động. Sau sửa, phải nhận đúng người, nối đủ lời và không cho nhập trước khi duyệt. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- Đối chiếu mọi vai và cảnh báo thay đổi trên A–E, gồm 15 lượt đã chốt của E. Kiểm 26 mẫu trên UI Việt và Anh. Mẫu tổng hợp phải giữ nguyên nội dung khi lưu, mở lại và xuất hai phiên bản.
- Head, diff và bằng chứng · ___
- Kết quả và giới hạn · ___
