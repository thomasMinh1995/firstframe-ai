# SI-05 — Cập nhật driver ma trận Streaming Interfaces

- Ngày: 09/12/2026. Loại `fix`; nhánh `fix/streaming-acceptance-driver`, base `dev`, baseline `492ed01671fa3e8e15a3ffa06a417deb558dba75`. Dùng lại issue [#91](https://github.com/thomasMinh1995/firstframe-ai/issues/91).
- Phạm vi: driver `frontend/tests/streaming-acceptance.browser.cjs`, một dòng CSS giới hạn cột reader và tài liệu. Biến thể 320px tái hiện cột nở 12px khi thêm feedback, làm vị trí đọc lệch 39,59px; CSS `minmax(0, 1fr)` giữ đúng độ rộng. Không đổi provider, prompt, schema, dữ liệu hoặc budgets. Bảo toàn workspace chính bằng clone sạch.
- Một PR, dự toán tối đa 220 dòng thêm + xóa, trần 499. Thân PR: [pr-1-body.md](pr-1-body.md). Chỉ mở PR vào `dev`, tự review và chờ toàn bộ CI áp dụng xanh; không có bước merge trong yêu cầu này.

## Hợp đồng cần giữ

1. Đọc checkpoint trong khi critic vẫn bị barrier chặn; kiểm tra ID, snapshot, draft/feedback/PDF selection, DOM/focus/scroll và source/revision hiện có.
2. Fallback legacy chỉ bỏ query `checkpoints`, giữ `proposal_only`; bản đầu vẫn chờ tác giả chọn nhận. Không thay kỳ vọng dữ liệu để làm test xanh.
3. Đủ 13 nhóm ca SI-03: bản đầu, tạo lại/heartbeat, critic timeout/JSON lỗi, planner timeout/JSON lỗi, stream cắt, legacy, hai tab, rời màn, draft 2/6 cảnh và cảnh 2 chưa rõ kết quả. Thêm biến thể 320px và 390px cho bản đầu và critic lỗi.
4. Draft run đọc được plan/outline/cảnh trước terminal, giữ cảnh đang đọc, không báo hoàn tất sớm, nhận đúng cảnh đích, không có request giả trùng và giữ cảnh đầu khi cảnh sau lỗi.

## Đỏ → xanh và cách ly

- Cài frontend theo lockfile, Python theo requirements trong môi trường riêng. Clone không có `.env` hoạt động; `PYTHON_DOTENV_DISABLED=1`. Dùng `streaming_acceptance_fixture.py`, fake providers và SQLite/dataset tạm. Không dùng các server/dữ liệu ở 3034/8034 đang thuộc công việc khác.
- RED trước sửa: script SI-03 nguyên trạng với API 8055/frontend 3055 và `SI_CASES=initial-success` thất bại hai lần vì quan sát trạng thái critic trước khi barrier sẵn sàng. Lỗi selector ba nút đã có bằng chứng SI-04. Biến thể mới `initial-mobile-320` giữ ngưỡng 3px và thất bại vì lệch layout 39,59px trên CSS dev. Lỗi setup không phải bằng chứng RED.
- GREEN: chạy lại cùng ca rồi chạy script trong repo không đặt `SI_CASES` để không bỏ ca. Lưu số nhóm, viewport, provider-call counts, trace và tất cả lỗi lần thử.
- Từ frontend: `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Chạy thêm pytest checkpoint/recovery/projects/draft-runs/auth/sketch/isolation với HTTP thật bị chặn.
- Dùng helper điều hướng responsive hiện có; chọn nút đóng bằng tên đầy đủ, khởi động draft từ panel và kiểm tiến độ trong vị trí UI hiện hành. Chờ critic barrier bằng cơ chế polling đã có, giữ assertion critic chưa xong. Không hạ ngưỡng scroll, bỏ assertion source hoặc đổi fixture/model để né lỗi.
- Trước PR: tự review diff, đếm toàn bộ additions+deletions, kiểm baseline/head và links. Sau push: review diff GitHub, xử lý nhận xét xác thực và theo dõi mọi check trên SHA mới nhất.

## Bằng chứng

[Báo cáo local](../../testing/streaming-interfaces-si05-2026-12-09.md): RED driver race và RED layout 320px, GREEN cùng ca rồi 15/15 case không lọc; 158 pytest, 34 bộ frontend, typecheck/lint/build/diff check đạt. Raw evidence giữ ngoài diff dưới `artifacts/streaming-interfaces-si05-2026-12-09`. PR [#292](https://github.com/thomasMinh1995/firstframe-ai/pull/292) vào `dev`; đã tự review diff GitHub và không có nhận xét tồn đọng. Source đã kiểm ở `ed653c745bcd948f88f966bef8b2287c971c2434`; theo dõi toàn bộ CI trên head mới nhất tại [PR checks](https://github.com/thomasMinh1995/firstframe-ai/pull/292/checks). Không merge.
