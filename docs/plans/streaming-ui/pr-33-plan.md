# Streaming UI 33 · Phân biệt lỗi người nói ở câu kết của dàn cảnh

Refs #824

Nhánh `fix/stream-outline-speaker-diagnostics` vào `dev`, SHA nền `4c80f544375dacdf55d58c2cf63cf02f578ff954`. Sau #832, độc lập với PR 32. Dự toán 290 dòng, tối đa 499 dòng. [Kết quả trước sửa](https://github.com/thomasMinh1995/firstframe-ai/issues/824#issuecomment-8096888163).

## Mục tiêu và kiểm chứng

- Phân biệt người nói không khớp danh sách nhân vật, lời dẫn không hợp lệ và hành động vượt 10.000 ký tự sau ghép. Chỉ công khai mã cho phép kèm số cảnh đã kiểm. Giữ lỗi chung cho bản cũ, không lộ dữ liệu gốc. Giữ nguyên prompt, quy tắc từ chối, số lần gọi và cơ chế thử lại.
- Từ backend chạy `python -m pytest -q tests/test_outline_speaker_diagnostics.py`. Đỏ nếu cả ba trường hợp chỉ báo kiểm người nói. Xanh khi mỗi lỗi trả đúng mã và cảnh, kể cả lỗi thay đổi sau sửa, không chuyển sang Writer. Kiểm ca hợp lệ, mã không nhận biết, dữ liệu cũ và thông báo Việt/Anh. Kiểm thử giao diện bằng fixture và bàn phím.

## Phạm vi nghiệm thu

- Checkout cách ly, tắt dotenv, SQLite mới và provider giả. Kiểm hồi quy xác định trên cùng nền, 0 lần gửi Vertex, 0 token thật, không phí mới. Không sửa staging hay production.
- Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, mobile 320/390 và các suite liên quan. Kiểm diff, issue, tự review và theo dõi CI. Giữ #824 mở chờ kiểm trên staging khi có quyền merge và ngân sách riêng.

## Kết quả trên fixture

- Trên nền `4c80f544`, pytest mới có 3 ca thất bại vì chỉ nhận `speaker`, một ca tương thích đạt. `pnpm test` đỏ tại `tests/draft-workflow.cjs` vì tiếng Anh thiếu số cảnh và lý do.
- Chỉ đổi mã khi từ chối cuối cùng. `speaker_cast` cho tên không khớp, `speaker_cue` cho lời dẫn không hợp lệ, `speaker_length` khi ghép vượt 10.000 ký tự. Lượt sửa vẫn nhận mã chung. Không thay prompt, số lần gọi, điều kiện từ chối hay quyền tiếp tục.
- Trường tùy chọn `outline_speaker_issue` chỉ chứa mã đã biết và số cảnh 1–6. Giữ `outline_rejected`, giữ nháp một phần và chặn Writer. Không đưa tên, lời thoại, gợi ý nội bộ hay đầu ra bị từ chối vào chẩn đoán. Bản cũ và mã lạ vẫn có thông báo chung.
- Xanh 4/4 ca mới, gồm thay lý do ở lượt sửa và dữ liệu giả mạo. Tổng 506/506 khi chạy `python -m pytest -q tests/test_outline_speaker_diagnostics.py tests/test_draft_outline_status.py tests/test_targeted_outline_repair.py tests/test_outline_action_sequence.py tests/test_outline_handoff_cues.py tests/test_outline_cut_handoff.py tests/test_outline_direction_handoff.py tests/test_outline_replay.py tests/test_scene_repair_evidence.py tests/test_stream_closing_gesture.py tests/test_draft_runs.py`.
- Chuỗi frontend trên đạt 53 suite và build. Chrome 159, Next production và fixture localhost 3034/8034. `node tests/draft-reader-screenplay-typography.browser.cjs` đạt ở 320, 390 và 1440 px cho cả lỗi cũ và lời dẫn. Tab, Enter, Space, focus, tổng quan và thẻ, mở lại đúng Story plan, không ghi dữ liệu và không tràn ngang. `pnpm test:browser:screenplay-mobile` đạt 62/62.
- Không suy đoán nguyên nhân của lượt staging cũ. Tự review và CI theo dõi trên PR. Chờ kiểm chứng bằng lượt mới được cấp quyền sau merge.
