Refs #680
Refs #679

## Phân loại lỗi và chuẩn bị yêu cầu sửa có giới hạn

`fix/classify-writer-sequence-failures` → `dev` · Sau khi squash PR 2 · Dự toán 305 + 35 = 340 dòng.

Tạo kiểu lỗi nội bộ tương thích `MalformedProviderResponseError` từ kết quả kiểm sau khi nhận phản hồi trong `screenplay_writing.py`. Giữ thông báo công khai. Dựng yêu cầu sửa thuần dữ liệu với mã lỗi, đoạn nguồn, cảnh đích và bản bị từ chối. Tách dữ liệu AI khỏi hướng dẫn. Kiểm giới hạn trước gửi, kể cả khi rút gọn ngữ cảnh. Không phân loại bằng cách dò chuỗi thông báo.

## Kiểm chứng

- Nền thực tế và môi trường SQLite cách ly — `39af1495185b941336d2d0557008ace22bea29d7`, checkout tạm, SQLite riêng, tắt dotenv và dùng provider giả.
- Đỏ dự kiến — Kết quả Writer đúng schema nhưng sai hành động chỉ trả lỗi chung. Không có lý do có cấu trúc gắn với cảnh để tạo yêu cầu sửa.
- Xanh cần đạt — Chỉ lỗi hành động đủ căn cứ có mã và dữ liệu cần thiết. Yêu cầu sửa có khóa riêng, giữ ràng buộc gốc và vừa ngân sách. Luồng hiện hành chưa phát sinh lượt gọi mới.
- Lệnh kiểm trọng tâm từ `backend/`

```sh
PYTHON_DOTENV_DISABLED=1 python -B -m pytest -q tests/test_writer_repair_contract.py tests/test_screenplay_writing.py tests/test_screenplay_context.py tests/test_bilingual_screenplay_writer.py tests/test_writer_action_sequence.py
```

- Bằng chứng trước và sau sửa, tên test và kết quả — 7 ca hợp đồng đỏ trên SHA nền, gồm `test_repair_reason_is_typed_and_not_sent_automatically`. Đã chỉnh fixture quá dài thành hai khối đúng schema và xác nhận lại 7 ca đỏ. Sau sửa 111/111 đạt.
- Suite backend, frontend và mobile 320/390 px theo [kế hoạch](plan.md) — Kiểm tra trọng tâm đạt. Backend đầy đủ dùng `python -B -m pytest -q` và job backend của Checks, chỉ squash khi xanh. Typecheck, lint, build, 47 frontend suites passed, 56/56 mobile screenplay browser tests passed.
- Số lần gọi provider giả, dữ liệu được giữ và kiểm tra hồi quy — Mỗi lần từ chối có cấu trúc chỉ gọi Writer giả 1 lần. Sửa tường minh giữ schema, cùng cảnh, khóa mới ổn định. Nguồn đổi và quá ngữ cảnh không gửi thêm. Không phân loại timeout hoặc sai schema thành lỗi cần tự sửa.
- Kiểm diff, tổng dòng thêm và xóa thực tế, tối đa 499 — `git diff --check` đạt. Dự kiến theo numstat của bản đã stage 216 dòng.
- Rủi ro và cách hoàn tác — Có thể lẫn nội dung cũ với chỉ dẫn. Tách trường dữ liệu, đối chiếu nguồn và kiểm ngân sách. Hoàn tác cùng PR tích hợp nếu cần.
