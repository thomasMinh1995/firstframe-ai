# SEC-04 · Bảo vệ nội dung ghi từ AI

- Issue [#251](https://github.com/thomasMinh1995/firstframe-ai/issues/251).
- Nhánh `fix/private-ai-recordings`, PR vào `dev`, baseline `7746763bd5a0d56b8cf24e632f46a0acad0ed703`.
- Dự toán 110–180 dòng thêm và xóa. Độc lập với SEC-03.

## Nghiệm thu

- Ghi dataset mặc định tắt. Chỉ bắt đầu ghi khi cấu hình rõ `DATASET_RECORDING=on` cho môi trường thu thập dữ liệu đã có sự đồng ý của tác giả.
- Luồng AI và lưu dự án vẫn hoạt động khi tắt ghi. Môi trường được bật ghi vẫn tạo và duyệt mẫu như cũ.
- Adapter OpenAI gửi `store: false` cùng yêu cầu Responses.
- Xác nhận với provider giả và SQLite tạm trong checkout sạch, dotenv tắt.

## Kiểm chứng

- Chạy RED rồi GREEN cho `tests/test_dataset_export.py::test_generation_does_not_record_dataset_by_default` và `tests/test_openai_provider.py::test_provider_sends_structured_request_and_parses_valid_json_output`.
- Baseline RED: lượt tạo thử ghi vào thư mục dataset và yêu cầu OpenAI thiếu `store`. Sau khi sửa, cả hai test đều xanh.
- Kiểm tiến độ stream khi bật và khi tắt ghi bằng `tests/test_scene_suggestions.py::test_stream_progress_and_discard`. Bản sửa đầu tiên thiếu sự kiện `scene_generation` khi tắt ghi. Test đã giữ nguyên danh sách tiến độ và phát hiện lỗi này.
- Chạy toàn bộ pytest để kiểm tra luồng ghi tường minh cùng import, xuất, demo và phân quyền.
- Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Tự review và theo dõi toàn bộ CI trên head PR.

Kết quả tại checkout cách ly: 4 ca hồi quy xanh, backend 964 passed và 1 skipped, 31 suite frontend và các cổng trên đều xanh.
