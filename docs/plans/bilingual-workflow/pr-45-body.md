# Giữ nguyên câu thoại đã khoá khi đo hành trình song ngữ

Closes #627

Giai đoạn 2 · [Bổ sung sau công việc 44](giai-doan-2.md) · `fix/bilingual-benchmark-dialogue` → `dev` · nền thực hiện `5f295ecf7340b8f5a946108b8dc78a5053dfd198` · sau PR 44 · dự toán 165 dòng.

Sửa bước chọn câu để thử rút gọn trong công cụ đo ngoại tuyến và cục bộ. Nếu mô hình thêm tên nhân vật, dấu trích hoặc thay dấu câu quanh lời đã khoá, bỏ qua khối ấy và tìm lời tự do tiếp theo. Ghi rõ nếu không có câu phù hợp. Giữ nguyên kết quả đo trước đó, mã ứng dụng, mẫu, prompt và ngưỡng.

- RED dự kiến — `python -m pytest -q tests/test_writing_language_benchmark.py` phát hiện công cụ chọn câu khoá bị bọc thêm lời dẫn hoặc dấu câu.
- GREEN cần đạt — Không gửi lệnh sửa khối chứa lời đã khoá. Chọn đúng câu tự do kế tiếp kể cả ở cảnh khác. Giữ bước bỏ qua cảnh im lặng. Ghi rõ khi thiếu câu phù hợp và không tính là hoàn thành. Thử cả hai tiếng, không gọi mô hình thật.
- Đối chiếu lại trên đầu vào mẫu của đợt đo đã chốt, chỉ kiểm cách chọn, không thay điểm hay trộn cấu hình. Chạy [kiểm tra chung](plan.md) và giữ tổng dưới 500 dòng.
- [x] RED trên `5f295ec` với `python -m pytest -q tests/test_writing_language_benchmark.py` trượt 9/15 ca. Công cụ chọn nhầm câu khoá 8 lần trong bộ kiểm và tính hoàn tất khi thiếu câu tự do. GREEN 126 ca gồm 15 ca công cụ, kiểm nhận diện, góp ý, đích viết và ma trận hai giao diện. Kiểm cả dấu tổ hợp, từ gần giống, nhiều câu trích, chọn sang cảnh khác và cảnh im lặng. Với HTTP giả trên dữ liệu mẫu đã lưu, 63 yêu cầu cũ giữ đúng 55 lựa chọn, chuyển sang câu tự do ở 3 lượt và bỏ qua 5 lượt. Ba ca vốn không có câu phù hợp vẫn bỏ qua. Đối chiếu mã băm 1.366 tệp không đổi. Không gọi mô hình mới, không đổi điểm trong [báo cáo G2](https://github.com/thomasMinh1995/firstframe-ai/blob/dev/docs/evaluations/writing-language/README.md). Toàn bộ backend qua 4.605 ca, bỏ qua 1 bộ lịch sử và có 7 cảnh báo Pydantic từ dữ liệu kiểm thử thoại. Đủ 46 bộ frontend.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Đã chạy toàn bộ `python -m pytest -q` trong backend với SQLite tạm. Tổng +124 / −3. Xem SHA và kiểm tra CI tại PR.
