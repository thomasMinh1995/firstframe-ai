Refs #356
Refs #353

## Đối chiếu hành động lặp khi Gemini thiếu nguồn phụ

Nhánh `fix/critic-missing-source` vào dev từ `877663b7fee2ecc3439fffa426c013751f276ec7`.

Ca 02 có hai vị trí trong nhận xét nhưng bản ghi có cấu trúc chỉ chứa nguồn chính. Gemini không chọn liên kết phụ. Kiểm tra xuất bản chặn mã nội bộ còn lại với `invalid_card`. Cần phân biệt lỗi này với trường hợp đã khai báo đủ ba nguồn và với lỗi dịch vụ 503.

## Căn cứ để khôi phục liên kết

- Chỉ xét nhận xét về hành động lặp có nêu rõ vị trí chính và vị trí trước đó, trong lượt đánh giá toàn bộ kế hoạch. Cả nhận xét và quyết định phải báo `mismatch`, nguồn chính phải khớp `draft_quote`. Không thay thế liên kết đã có hoặc danh sách bằng chứng mâu thuẫn.
- Kiểm cụm từ chỉ hành động theo ranh giới từ trong ràng buộc tác giả, lý do và bản thảo. Phải khớp đúng hai thẻ được dẫn, đúng thứ tự trong cùng phần. Không lấy lời thoại, câu hỏi hoặc ý định chưa thực hiện làm chứng cứ. Giữ bộ kiểm tra xuất bản và an toàn hiện tại.
- Bản hiển thị dùng vị trí dễ đọc, giữ đích sửa ở nguồn chính và liên kết đến nguyên văn đoạn trước. Không sửa phản hồi gốc, đề xuất, bản thảo, prompt, schema hay số lượt gọi. Các cách diễn đạt chưa nhận diện được vẫn qua điều kiện kiểm tra cũ.

## Kiểm thử ngoại tuyến

- Môi trường cách ly, chặn mạng trong tiến trình Python và giới hạn SQLite ở thư mục tạm. Từ backend, `python -m pytest -q tests/test_critic_missing_source.py` trên mã gốc có 4 bài trượt và 33 bài đạt. Ba bài tái hiện `invalid_card`, một bài qua API trả 502. Mã sửa đạt 37/37, gồm lưu và mở lại theo đúng phiên bản gốc.
- Chạy thêm `tests/test_critic_multiple_sources.py`, `tests/test_critic_quoted_sources.py` và `tests/test_gemini_feedback_references.py` cùng bộ mới, tổng 114/114 đạt.
- Phát lại ngoại tuyến cả dữ liệu gốc và dữ liệu chuẩn hóa của ca 02. Đối chiếu khóa yêu cầu, đích sửa, thứ tự, trích dẫn, quyết định, đề xuất và dữ liệu sau khi tuần tự hóa qua API. Không có mã thẻ nội bộ trong góp ý.

| Bản lưu | Nguồn đúng trên phản hồi gốc | Nguồn đúng trên bản ghi chuẩn hóa |
|---|---:|---:|
| 0029bc3e | 2/2 | 2/2 |
| cb77229f | 2/2 | 2/2 |
| 91f6fecb | 3/3 | 3/3 |
| 877663b7 | 2/2 | 2/2 |

- Toàn backend với `python -m pytest -q -rs -n 4 --dist loadfile` đạt 11.599 bài, bỏ qua một bài chỉ dành cho phiên bản lịch sử, 7 cảnh báo. Bài bổ sung về lưu và mở lại qua API đã chạy riêng trong bộ 114 bài sau khi bộ toàn phần bắt đầu.
- Frontend đạt `pnpm typecheck`, `pnpm lint`, `pnpm test` (62 bộ), `pnpm build` và `git diff --check`. Bộ `feedback-target-reading.browser.cjs` trên Chrome với dữ liệu giả đạt ở 320, 390 và 1440 px. Ruff không phát sinh cảnh báo mới trong mã đã kiểm.
- Không gọi Gemini, không chạy staging. Billing được xác nhận tắt qua truy vấn chỉ đọc. Chờ nghiệm thu riêng trước khi kết luận cho #356 và #353.
