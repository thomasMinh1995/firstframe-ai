Refs #356
Refs #353

## Đối chiếu ba nguồn trong góp ý kế hoạch

Nhánh `fix/critic-multiple-sources` vào dev từ `91f6fecbdd9f89b7efc85bee040fd7c62892edde`.

Ở ca 02, Gemini dẫn một thẻ chính cùng hai thẻ ngữ cảnh trong nhận xét nhưng không chọn liên kết phụ. Kiểm xuất bản chặn mã nội bộ. Cần giữ đủ ba nguồn khi có bằng chứng và bảo toàn đích sửa, đề xuất và bản ghi của model.

## Quy tắc đối chiếu

- Khi đánh giá toàn bộ kế hoạch, dùng thẻ chính từ `draft_quote`. Chỉ khôi phục hai nguồn ngữ cảnh nếu cả ba thẻ khác nhau, cùng thuộc một phần bản thảo và trùng với các nguồn được quyết định đang xét xác nhận. Nhận xét và quyết định đều phải báo `mismatch`.
- Đòi hỏi mã thẻ chính đầy đủ trong lý do, một câu trích gắn với thẻ chính và khớp duy nhất trong phần đó, cùng hai mã ngữ cảnh nêu rõ trong nhận xét. Giữ các kiểm tra an toàn, phạm vi và ý định. Chặn khi nguồn mơ hồ, thiếu căn cứ hay đã có liên kết không tương thích.
- Chỉ thay mã nội bộ bằng vị trí đoạn trong bản hiển thị. Giữ bản ghi Gemini, bản thảo, câu trích và đề xuất. Đặt đích sửa trước, hai đoạn đối chiếu theo thứ tự đọc. API và giao diện chấp nhận tối đa ba đích. Giữ nguyên prompt và schema gửi Gemini.

## Kiểm chứng ngoại tuyến

- Trước sửa, phát lại phản hồi gốc và bản ghi chuẩn hóa của ca 02 trên `91f6fecb` đều tái hiện `invalid_card`. Hai kiểm thử mới tiếng Việt và tiếng Anh trượt, 18 kiểm thử chặn dữ liệu sai đạt. Trình đọc giao diện từ chối ba đích.
- Sau sửa, phát lại hai dạng dữ liệu của từng bản `0029bc3e`, `cb77229f`, `91f6fecb` với mạng bị chặn và SQLite cách ly. Cả 6 lượt khớp khóa yêu cầu, đúng lần lượt 2, 2, 3 nguồn, cùng thứ tự và nguyên văn giữa hai dạng. Không có mã nội bộ trong lời góp ý.
- Từ backend, `python -m pytest -q tests/test_critic_multiple_sources.py tests/test_critic_quoted_sources.py tests/test_gemini_feedback_references.py` đạt 77/77, gồm khôi phục sau gián đoạn từ một lần gọi giả lập. Ruff còn 19 cảnh báo trong các tệp đã kiểm, không phát sinh cảnh báo mới so với nền.
- Toàn backend với `python -m pytest -q -rs -n 4 --dist loadfile` đạt 11.563 kiểm thử, bỏ qua một bài chỉ áp dụng cho bản lịch sử, 7 cảnh báo.
- Frontend đạt `pnpm typecheck`, `pnpm lint`, `pnpm test` (62 bộ) và `pnpm build`. Chrome mở được góp ý từ cả ba thẻ tại 1440, 390 và 320 px, không ghi dữ liệu. Bộ mobile đạt 59/62 lần đầu do thiếu tệp phụ trợ trong thư mục kiểm thử tạm. Bổ sung tệp rồi chạy lại riêng ba bài lỗi ở 320 px đạt 3/3, tổng 62/62.
- Không gọi Gemini, không chạy staging. Kiểm tra chỉ đọc xác nhận billing tắt. Giữ #356 và #353 mở tới khi có kết quả nghiệm thu mới.
