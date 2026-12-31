Refs #894

## P37 · Duyệt phần đầu phim và cảnh trống khi nhập PDF

- `fix/pdf-opening-and-omitted` → `dev` tại `bf83ade4ca072f6015dd57baf2e736adf1417471`. [Kế hoạch P35–P37](p35-p37.md). Dự toán 200–380 dòng.
- Tác giả chọn từng chỉ dẫn trước cảnh đầu hoặc chỉ giữ thông tin ở nguồn. Cho xác nhận và hoàn tác một tiêu đề (OMITTED) trống kèm hai mã khớp. Dùng lại PDF v2 và giữ nguồn gốc tiêu đề sao chép.
- Từ frontend, biên dịch `pdfReview.ts` vào `$OUT`, chạy `node tests/pdf-review.cjs "$OUT"`. Trên nền cũ chưa thể gắn chỉ dẫn hoặc xác nhận cụm trống. Sau sửa giữ đúng thứ tự và chỉ gỡ chặn đúng lựa chọn. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- Từ backend cách ly, chạy `python -m pytest -q tests/test_pdf_api.py -k opening`. Trước sửa tiêu đề sao chép bị gắn cho tác giả. Sau sửa chỉ tiêu đề nhập mới có nguồn tác giả. Kiểm thử lưu, mở, xuất và thử lại.
- Head, diff và bằng chứng · ___
- Kết quả và giới hạn · ___
