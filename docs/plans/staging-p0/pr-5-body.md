Closes #341

Đọc metadata Langfuse theo ID xuyên suốt, kiểm nguồn và phiên bản đã ghi của từng bước, cảnh Writer và PDF. Phân biệt chưa có bằng chứng với dữ liệu trái nhau. Không đổi đường sinh kịch bản hay cấu hình staging.

- Nhánh `qa/verify-trace-and-checkpoint-consistency` → `dev`, base `7ff03fe5c7da55fdb7d08f1d2e78cc79dd4d3d4f`. Tổng 478 dòng thêm và xóa.
- `python -m pytest -q tests/test_golden_run_evidence.py tests/test_golden_run_evidence_staging.py` ở base có 28 ca mới trượt và 3 ca cũ đạt. Cùng trace ID từng được đánh dấu verified dù khác release. Sau sửa 31/31 đạt, kể cả thiếu cảnh, sai phiên bản, kiểm điểm dừng muộn và PDF chữ khi có ảnh chọn.
- Tự review bản `1a16cc2` và tái hiện thêm hai lỗi. Bản mới vẫn chỉ ra sai phiên bản cục bộ khi thiếu trace và chặn một ID quan sát bị dùng lại ở hai bước. Đã kiểm cả khi mất ID toàn luồng và tệp đọc lại.
- Backend `python -m pytest -q -rs` đạt 1189 ca, bỏ qua một hợp đồng lịch sử. SQLite và dữ liệu QA tạm, tắt tự nạp dotenv. Frontend đạt `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` với 37 bộ kiểm, mobile 48/48 tại 320 và 390 px.
- Dùng SDK Langfuse thật với bộ nhận OTLP cách ly và phản hồi mô phỏng qua hai trang. Luồng thủ công có 31 quan sát, PDF một ảnh. Luồng nháp có 30 quan sát, PDF chữ. Khớp 6/6 bước cả hai lượt. Đổi phiên bản bị phát hiện tại Writer. Bỏ trace trả 6/6 bước chưa xác minh. Không gọi model bên ngoài cho các thử nghiệm này.
- [Cách lưu và kiểm hồ sơ](https://github.com/thomasMinh1995/firstframe-ai/blob/qa/verify-trace-and-checkpoint-consistency/docs/testing/golden-run-evidence.md). Sổ định danh lưu riêng trong QA. Không đưa dữ liệu kiểm cuối vào Git.
