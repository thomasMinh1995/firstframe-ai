# SI-05 — Cập nhật driver ma trận Streaming Interfaces

- Ngày: 09/12/2026. Loại `fix`; nhánh `fix/streaming-acceptance-driver`, base `dev`, baseline `492ed01671fa3e8e15a3ffa06a417deb558dba75`. Dùng lại issue [#91](https://github.com/thomasMinh1995/firstframe-ai/issues/91).
- Trạng thái xác minh 10/12/2026: **hoàn tất, đã squash merge [PR #292](https://github.com/thomasMinh1995/firstframe-ai/pull/292) vào `dev`**, commit `f9cce234243061bed78afb0491d42cf070a36796`. Head cuối được kiểm là `3226a2c76089eaf3f7f0e37e78ae3687f76e4d84`.
- Phạm vi: driver `frontend/tests/streaming-acceptance.browser.cjs`, một dòng CSS giới hạn cột reader và tài liệu. Biến thể 320px tái hiện cột nở 12px khi thêm feedback, làm vị trí đọc lệch 39,59px; CSS `minmax(0, 1fr)` giữ đúng độ rộng. Không đổi provider, prompt, schema, dữ liệu hoặc budgets. Bảo toàn workspace chính bằng clone sạch.
- PR triển khai: thực tế 125 dòng thêm + xóa, dưới dự toán 220 và trần 499. Thân PR lịch sử: [pr-1-body.md](pr-1-body.md). Lượt triển khai 09/12 ban đầu dừng sau review/CI; PR #292 sau đó đã được squash vào `dev`, được kiểm lại ngày 10/12. PR docs xuất bản trạng thái được mô tả riêng bên dưới.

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

[Báo cáo](../../testing/streaming-interfaces-si05-2026-12-09.md): RED driver race và RED layout 320px, GREEN cùng ca rồi 15/15 case không lọc; 158 pytest, 34 bộ frontend, typecheck/lint/build/diff check đạt. Raw evidence lịch sử giữ ngoài diff dưới `artifacts/streaming-interfaces-si05-2026-12-09`. Các số này thuộc lượt triển khai, không phải test/model chạy mới trong PR docs.

## Xác nhận squash merge ngày 10/12/2026

- Đã đọc lại diff 125 dòng và review/comments/threads của #292: không có vấn đề chặn hoặc thread tồn đọng. Head `3226a2c` nhập `dev` vào head cũ `5653e67`; khác biệt duy nhất là `.github/dependabot.yml`, source SI-05 giữ nguyên.
- [Checks](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/48349689730) và [mobile 320/390px](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/48349689775) thành công trên `3226a2c76089eaf3f7f0e37e78ae3687f76e4d84`. Tổng 5/5 check xanh gồm bốn job và kiểm cấu hình Dependabot.
- GitHub ghi merge lúc `2026-12-09T16:34:20Z` (23:34 ngày 09/12, giờ Việt Nam). Squash [f9cce23](https://github.com/thomasMinh1995/firstframe-ai/commit/f9cce234243061bed78afb0491d42cf070a36796) có một parent `7ab0ba67e1b3f4da73b43ac9c1af068c85ed286f`; là tổ tiên của `dev` tại `43b2efda8467299784f4070bd74169450fc790a6` khi đối chiếu.
- Bằng chứng kiểm merge tại `artifacts/streaming-interfaces-si05-merge-2026-12-10`. Không merge lại #292 hoặc suy nghiệm thu model/live từ CI.

## PR docs xuất bản trạng thái — 10/12/2026

- Loại `docs`; nhánh `docs/si05-merged-status`, base `dev`, baseline `43b2efda8467299784f4070bd74169450fc790a6`, issue #91; thân PR [pr-2-body.md](pr-2-body.md). Dự toán tối đa 120 dòng thêm + xóa, trần 499.
- Phạm vi chỉ gồm trạng thái kế hoạch/báo cáo và thân PR này. Không mang các chỉnh sửa local khác vào clone/PR. Lưu hash trước/sau để xác nhận workspace gốc không đổi.
- RED/GREEN N/A vì không sửa hành vi. Kiểm nội dung/SHA/CI bằng chứng, liên kết và whitespace; chạy `pnpm typecheck`, `pnpm lint`, `pnpm test`, `pnpm build`, `git diff --check` trong clone không có `.env` hoạt động. Không thêm test giả cho docs hoặc gọi model.
- Sau khi mở PR: tự review diff, giữ tổng dòng dưới 500, đợi mọi CI áp dụng xanh trên head cuối rồi squash vào `dev` theo yêu cầu. Xác nhận commit squash là tổ tiên của `dev`; không reset/stash/checkout workspace chính.

Kiểm local cho PR docs: typecheck/lint/34 bộ frontend/build/diff check và links/anchors đều đạt trong clone cách ly. RED/GREEN N/A. Snapshot status cùng hash 54 file đang sửa trong workspace gốc khớp trước/sau kiểm.

Bằng chứng xuất bản: [PR docs #294](https://github.com/thomasMinh1995/firstframe-ai/pull/294), base `dev`; xem [CI theo head PR](https://github.com/thomasMinh1995/firstframe-ai/pull/294/checks) và commit squash trong PR. Chỉ gồm bốn file docs; không đổi source/test/lockfile.
