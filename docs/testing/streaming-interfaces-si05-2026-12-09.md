# SI-05 — Driver Streaming Interfaces theo UI hiện tại

- Ngày: 09/12/2026. [Plan](../plans/streaming-interfaces-si05/plan.md), issue #91. Baseline GitHub `dev`: `492ed01671fa3e8e15a3ffa06a417deb558dba75`; nhánh `fix/streaming-acceptance-driver` trong clone sạch riêng.
- Driver đã sửa nằm trong repo, không dùng bản driver ngoài source để báo GREEN. Giữ kiểm tra dữ liệu/nguồn, request giả, DOM/focus, ngưỡng scroll 3px, checkpoint trước critic và quyền nhận nháp.

## RED → GREEN

- Script gốc chạy `SI_CASES=initial-success` trước sửa thất bại hai lần ở `null !== 'critic'`: checkpoint có thể tới trước khi thread provider công bố barrier. Chờ barrier bằng polling hiện có rồi kiểm critic chưa hoàn tất; không tăng deadline hoặc bỏ assertion.
- Cập nhật selector nút đóng có tên đầy đủ, điều hướng responsive bằng helper chung, nút khởi động draft trong panel và progress value/max theo UI hiện hành. Ready status vẫn phải hiển thị, không chỉ tồn tại trong DOM.
- Fallback legacy chỉ bỏ `checkpoints`; giữ và kiểm `proposal_only=true`. Bản đầu/tạo lại, kể cả fallback, giữ draft/feedback cũ và `applied_revision=null`. Source revision/context phải khớp nguồn gửi; generation ID, source content, context và draft không đổi từ checkpoint tới terminal.
- Biến thể 320px mới tái hiện lỗi layout thật: khi thêm feedback, grid auto rộng thêm 12px, làm mốc đọc lệch 39,59px dù font/scroll đã ổn định. Một dòng CSS `grid-template-columns: minmax(0, 1fr)` giữ cột reader; không hạ ngưỡng 3px. Kiểm giả thuyết bằng CSS tạm được giữ riêng; kết quả cuối dùng build source CSS đã sửa.
- GREEN cùng ca ban đầu, rồi toàn bộ script không đặt `SI_CASES`: **15/15 case**, gồm **13 nhóm SI-03 gốc + 2 biến thể mobile 320/390px**. Có cả draft 2/6 cảnh, lỗi cảnh 2, heartbeat, disconnect, legacy, hai tab và kết quả muộn.

## Kiểm tra local

| Kiểm tra | Kết quả |
| --- | --- |
| Pytest checkpoint/recovery/projects/draft-runs/auth/sketch/isolation | 158 passed, 92,25 giây |
| `pnpm typecheck`, `pnpm lint`, `pnpm test`, `pnpm build`, `git diff --check` | Đạt; 34 bộ frontend |
| Ma trận HTTP/Chrome, không lọc ca | 15/15 đạt; đọc trước critic, reader/focus/scroll ổn định, không tự nhận đề xuất |
| Provider giả | Plan bình thường/lỗi critic: 1 planning + 1 evaluation; lỗi planner: 1 planning; draft 2/6 cảnh: 10/14 request duy nhất; lỗi cảnh 2: 6 request, không retry |

Môi trường: clone `/private/tmp/firstframe-si05-20261209-9i8dr_m8/checkout`, venv riêng; `npm ci` theo lockfile và Python theo requirements. Không có `.env` hoạt động hoặc DB mang sang; dotenv bị tắt. Pytest chặn HTTP thật, fixture SI-03 chặn outbound HTTP và chỉ dùng fake providers/SQLite/dataset tạm. Browser chỉ cho hai cổng QA 3055/8055, không dùng 3034/8034 đang thuộc công việc khác. Node 26/Python 3.14/Chrome local; CI dùng môi trường riêng.

Tái chạy: build frontend với `NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8055`, `NEXT_PUBLIC_AUTH_MODE=local`; chạy `backend/tests/streaming_acceptance_fixture.py` tại 8055 và frontend production tại 3055. Chạy `env -u SI_CASES NODE_PATH=<playwright-node-modules> SI_SCREENSHOTS=<evidence>/green-final SI_BASE_HEAD=492ed01671fa3e8e15a3ffa06a417deb558dba75 node tests/streaming-acceptance.browser.cjs` từ frontend. Không dùng server/dữ liệu ứng dụng thật.

Raw evidence ngoài diff: `artifacts/streaming-interfaces-si05-2026-12-09`, gồm các lần RED, setup lỗi vì build bắt đầu khi dependency chưa cài xong, lần full matrix bắt lỗi 320px, diagnostic (kể cả lỗi locator trong diagnostic), GREEN cuối, screenshots, trace JSON, versions và checksum. Không xóa lần lỗi hoặc cộng chúng thành kết quả đạt; không kèm SQLite/private data/node_modules trong PR.

## Bàn giao trước merge — 09/12/2026

PR [#292](https://github.com/thomasMinh1995/firstframe-ai/pull/292), base `dev`, source commit `ed653c7` đã tự review; [CI theo head PR](https://github.com/thomasMinh1995/firstframe-ai/pull/292/checks). Raw evidence ghi snapshot head/checks cuối khi bàn giao. Không gọi AI thật, đo chất lượng sáng tác, deploy, nghiệm thu pilot/VoiceOver/IME thật hoặc merge trong lượt này.

## Xác nhận đã merge — 10/12/2026

PR #292 đã squash vào `dev` tại `f9cce234243061bed78afb0491d42cf070a36796`, head cuối `3226a2c76089eaf3f7f0e37e78ae3687f76e4d84`. Toàn bộ 5 check thành công (bốn job CI và kiểm cấu hình Dependabot), không có review thread tồn đọng; diff vẫn 125 dòng, source SI-05 không đổi so với head đã chạy ma trận. Đã xác nhận squash một parent và là tổ tiên của `dev` `43b2efd` khi kiểm tra. Xem [plan và liên kết CI](../plans/streaming-interfaces-si05/plan.md#xác-nhận-squash-merge-ngày-10122026). Các số đo/test ở trên là lịch sử; PR docs chỉ xuất bản trạng thái, không chạy model hoặc chứng nhận nghiệm thu live mới.
