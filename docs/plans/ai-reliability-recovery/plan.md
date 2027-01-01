# AI Reliability & Recovery · Tự nối một lần sau Gemini 503

**Kế hoạch ngày 31/12/2026.** Mục tiêu là tác giả có thể nhận bản nháp mà không phải bấm Tiếp tục khi Gemini tạm bận. Bản đầu chỉ tự nối một lần cho cả lượt tạo trong Workspace. Giữ checkpoint và quyền quyết định của tác giả.

## Mốc đối chứng

- Cloud Monitoring của dự án Gemini dùng chung, 01–31/12 đến khoảng 14h giờ Việt Nam, GenerateContent có 745/5.201 HTTP 503 (14,32%) và 11 HTTP 429. Dùng `serviceruntime.googleapis.com/api/request_count` theo phương thức và mã HTTP. Đây là số lần gửi của cả dự án, gồm cả QA.
- Trong 18 lượt QA #353 ngày 30–31/12 qua nhiều SHA, 19/138 lần gửi trả 503. 13 lượt gặp lỗi, 12/13 lần nối sau 65–67 giây nhận 200 ở bước đó. 4 lượt dừng do 503, 5 do dàn cảnh, 9 có PDF gồm 2 thiếu rà soát cuối do 503. Đếm theo run duy nhất, ghép provider.json với status.json và PDF. Không đưa log riêng vào Git. Đối chiếu riêng với [quy trình #353](../verify-story-to-pdf-p0/plan.md).
- Mẫu nhỏ, có ca lặp và khác phiên bản. Chưa có tỷ lệ production hay bằng chứng lịch chờ ngắn tốt hơn 65 giây. Tách mục tiêu giảm gián đoạn khỏi tỷ lệ 503 thô. Tham khảo [Google](https://ai.google.dev/gemini-api/docs/troubleshooting) và [Viblo](https://viblo.asia/p/xu-ly-http-429-va-thiet-ke-retry-voi-exponential-backoff-jitter-trong-python-httpx-va-asyncio-wlVmR96l45Z).

## Quyết định thiết kế

- Tận dụng [phân loại Gemini](../../../backend/app/infrastructure/gemini_provider.py), [sổ calls và checkpoint](../../../backend/app/application/draft_workflow.py), [continuation_block](../../../backend/app/application/draft_progress.py), [POST continue](../../../backend/app/api/routes/draft_runs.py) và [continueRun](../../../frontend/app/DraftRunPanel.tsx). Một cờ backend đề xuất `FIRSTFRAME_DRAFT_AUTO_RETRY` mặc định tắt. Không thêm endpoint, bảng DB, worker, hàng đợi hay thư viện.
- Sau 503 đầu tiên được xác nhận, lưu thời điểm sớm nhất trong chính call bị từ chối. Chờ 65 giây theo mốc QA, tôn trọng Retry-After và thêm ngẫu nhiên 0–5 giây ở UI để giảm gửi cùng lúc. Chỉ một lần nên chưa cần exponential backoff. Đây là thử nghiệm giảm thao tác tay, không hứa giảm thời gian chờ.
- Backend chỉ công bố `auto_continue_at` khi cờ bật, run thuộc Gemini Developer API, chưa nhận bản, chưa hủy, không đang gửi, đúng bước bị từ chối, có thể tiếp tục và call cuối có mốc hợp lệ. Chỉ áp dụng cho phân tích, lập kế hoạch, Critic kế hoạch, dàn cảnh, rà dàn cảnh và Writer thường nếu luồng hiện tại cho nối. Không áp dụng cho sửa cảnh, stream, chat, CLI, Vertex hay đánh giá sau khi ready.
- Đếm 503 đã xác nhận từ calls, gồm cả lần xảy ra trước khi tiếp tục tay. Chỉ tự nối khi đúng một 503. Hai POST cùng candidate_revision phải tranh cùng giao dịch claim. Bên thắng tăng revision, bên còn lại không launch. Nếu lại gặp 503 ở bất kỳ bước nào, về thủ công. Giữ GEMINI_MAX_CALLS, quota tài khoản và các giới hạn token hiện có. Một lần nối có thể chạy tiếp nhiều bước bình thường của pipeline.
- Chỉ tab đã bắt đầu run và đang hiển thị mới đặt timer. Hủy timer khi bỏ qua, dừng, bắt đầu sửa, đổi run, mất kết nối, ẩn tab hoặc unmount. Không khởi động lại timer cho cùng lần lỗi sau khi quay lại. Hết giờ đọc lại trạng thái. Nếu không còn hợp lệ, dừng tự nối. Nếu POST mất phản hồi, chỉ đọc lại. Không tự lặp POST.
- Khi chờ hiển thị “AI đang bận. Sẽ thử lại bước viết cảnh 2 sau 65 giây.” Dùng tên bước thật. Cho bỏ qua tự thử để chuyển về thao tác tay hoặc dừng tạo bằng thao tác hủy hiện có. Nếu đã gửi, giữ bảo vệ phản hồi cũ. Reload hoặc đóng tab không chạy ngầm.

## Chia PR

Base dev, SHA tham chiếu local dev và origin/dev `cdb033107b21cbccf2e0ec253fc9964b39dc8d5d`. Chưa fetch. Làm tuần tự, mỗi PR sau đợi PR trước squash vào dev rồi xác minh lại SHA. Dùng Refs #353 để liên hệ nghiệm thu, không đóng issue này. Kiểm issue chuyên trách khi bắt đầu triển khai. Dự toán gồm test và docs, trần 499 dòng thêm cộng xóa mỗi PR. Gộp hồ sơ plan vào PR 1 nếu còn chỗ.

| PR | Nhánh | Dòng dự kiến | Phạm vi, tiêu chí và lệnh kiểm |
|---|---|---:|---|
| 1 | `fix/gemini-draft-retry-window` | 240 | [Nhận diện lần từ chối có thể thử lại](pr-1-body.md) |
| 2 | `feat/draft-503-continue` | 345 | [Chặn gửi lặp ngay tại API hiện có](pr-2-body.md) |
| 3 | `feat/workspace-503-wait` | 230 | [Thông báo chờ và quyền dừng trong Workspace](pr-3-body.md) |
| 4 | `feat/workspace-503-continue` | 355 | [Tự nối một lần trong tab tạo bản nháp](pr-4-body.md) |
| 5 | `feat/draft-503-acceptance` | 320 | [Chứng minh phục hồi từ brief đến PDF](pr-5-body.md) |

## Ma trận nghiệm thu bắt buộc

Dùng cùng brief hư cấu hai cảnh và output giả cố định. So với lần sạch theo bước, dấu băm input, bản chọn và nội dung PDF. Thay vị trí lỗi qua từng bước có thể nối.

| Ca | Kết quả cần thấy |
|---|---|
| Không lỗi hoặc cờ tắt | Hành vi như nền. Cờ tắt gặp 503 chỉ có tiếp tục tay. |
| 503 rồi 200 | Đúng một POST tự động và một lần gửi thêm so với lượt sạch. Không gọi lại bước đã thành công. Cảnh, thoại, thứ tự và PDF giống đối chứng. |
| 503 rồi 503 cùng bước hoặc ở bước sau | Tối đa một POST tự động cả run. Phần đã viết còn nguyên. Chỉ hiện Tiếp tục khi can_continue. |
| 429, timeout, phản hồi mâu thuẫn, stream dở, nội dung sai, repair_refused, hết lượt | Không tự gửi. Giữ chặn unknown_result, call_limit và các lý do từ API. |
| Hai tab, sửa bản, hủy trước hạn, nhận bản hoặc đổi cấu hình | Không gọi trùng, không ghi đè. Nếu hủy thắng trước khi gửi thì không có request tiếp theo. |
| Rà soát cuối gặp 503 khi ready | Không chạy lại Writer. Hiện góp ý chưa hoàn tất, vẫn đọc và xuất đúng bản đã chọn. |
| Tắt cờ khi đang chờ, client cũ và server cũ | Không tự gọi khi thiếu trường. Server kiểm lại cờ khi claim. Tiếp tục tay còn dùng được. |

## Kiểm trước khi mở từng PR

Worktree sạch, không dùng .env hay DB của repo. Xác minh fixture trỏ SQLite tạm trước khi chạy, chặn mạng provider, dùng đồng hồ giả. Viết test trước, ghi SHA và lý do đỏ, chạy lại cùng lệnh sau sửa. Không tính lỗi setup là đỏ. Giữ test hiện có. Chạy lệnh riêng trong thân PR và chuỗi chung dưới đây từ root. Thêm mobile 320/390 px khi thay đổi luồng bản thảo.

```sh
(cd backend && PYTHON_DOTENV_DISABLED=1 python -m pytest -q tests/test_draft_unavailable.py tests/test_provider_checkpoint_recovery.py tests/test_recover_plan_review.py tests/test_draft_writer_repair.py tests/test_stream_recovery.py tests/test_draft_progress.py tests/test_sqlite_recovery.py)
(cd frontend && pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check)
(cd frontend && pnpm test:browser:screenplay-mobile)
git diff --check origin/dev...HEAD
git diff --numstat origin/dev...HEAD
```

## Quyết định bật thử

Lô #353 giữ tự nối tắt. [Kiểm hai cờ backend](../verify-story-to-pdf-p0/next-p0.md#g0-backend-flags) trước và sau lô. GET thiếu `auto_continue_at` khi chưa gặp 503 đủ điều kiện không xác nhận cờ tắt. Giữ thử nghiệm bên dưới tách riêng.

1. Chỉ thử staging sau khi toàn bộ ca trên đạt, không gửi trùng, không mất nội dung, không vượt trần. Giữ cờ tắt ở production. Chưa gọi Gemini thật trong phạm vi lập plan.
2. Nếu được duyệt, dùng 6 ca hư cấu trên cùng SHA, model, prompt và rubric. Cờ bật, tắt retry của runner để tránh gửi hai lần. Giữ riêng với lô nghiệm thu #353. Trần 16 request/ca kể cả lỗi, 96 cho lô, dự toán 150–300 nghìn token và 20–35 phút. Kiểm quota trước từng ca, giữ billing tắt. Dừng khi gặp 429, không rõ kết quả, thiếu đối soát hoặc thiếu ngân sách.
3. Từ log hiện có, ghi mỗi run một dòng gồm số lần gửi, 503, có tự nối hay không, bước phục hồi, thời gian chờ, ready, PDF, góp ý thiếu, lý do dừng, token và chi phí nếu có. Đếm riêng số bước phục hồi và số bản hoàn tất. Không có 503 thật thì ghi chưa quan sát, không chạy bù. Sáu ca không đủ chứng minh tỷ lệ phục hồi 98%.
4. Nếu gửi trùng, ghi đè, vượt trần hoặc chất lượng giảm, tắt cờ, kiểm lại GET không còn mốc, chờ quá 95 giây và đối chiếu không có POST tự động mới. Thử tiếp tục tay và xuất bản đã lưu. Không rollback dữ liệu. Lần đã gửi vẫn tính chi phí.

**Dừng ở đây nếu một lần nối đã đủ.** Chỉ xem xét tăng retry nếu nhiều run vẫn dừng do 503 thứ hai. Chỉ cân nhắc Circuit Breaker khi có số liệu nhiều run đồng thời làm dịch vụ quá tải. Đổi model, billing và tối ưu prompt nằm ngoài chuỗi này.

## Tiến độ trên dev · 31/12/2026

| Phần | PR | Squash | Kết quả |
|---|---|---|---|
| 1 | [#933](https://github.com/thomasMinh1995/firstframe-ai/pull/933) | d108643b | Đã ghi mốc, chưa tự gọi |
| 2 | [#935](https://github.com/thomasMinh1995/firstframe-ai/pull/935) | 8df6d15a | Hai bên tranh quyền chỉ khởi động một worker |
| 3 | [#936](https://github.com/thomasMinh1995/firstframe-ai/pull/936) | ec15ec66 | Thông báo tiếng Việt và tiếng Anh |
| 4 | [#937](https://github.com/thomasMinh1995/firstframe-ai/pull/937) | 430fb4b7 | Thử lại một lần trong tab tạo bản nháp |
| 5 | [Kiểm chứng và khôi phục](../../testing/draft-503-recovery.md) | [#938](https://github.com/thomasMinh1995/firstframe-ai/pull/938) · `84464e99` | 8 ca PDF và 7 ca Chrome mô phỏng đạt. Chưa nghiệm thu dịch vụ thật |

Giữ cờ mặc định tắt. Các tệp pr-N-body.md là mẫu trước triển khai. Kết quả kiểm theo SHA nằm trong từng PR.

**G0 · 31/12/2026** — [staging #938](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/52932861506) thành công. Bản [dev a28ed08c](https://github.com/thomasMinh1995/firstframe-ai/commit/a28ed08c4f4a4ab9110e8fcb08dfc9e52bd24241) đã có đủ các thay đổi 503. Đã đạt 8 ca PDF và 7 ca Chrome trong [kiểm thử cách ly](https://github.com/thomasMinh1995/firstframe-ai/blob/a28ed08c4f4a4ab9110e8fcb08dfc9e52bd24241/docs/testing/draft-503-recovery.md#L19-L40) với provider giả. Chưa có bằng chứng nghiệm thu Gemini thật. Giữ lô thử phục hồi riêng với sáu dự án G0 của #353, không cộng điểm hoặc dùng chung dự phòng 96 lượt. Khi được duyệt thử riêng, xác minh cả hai image, cờ, phiên bản và quota. Khi dừng, tắt cờ và nạp lại backend. Kiểm GET không còn `auto_continue_at`, từ chối POST tự động cũ, không có lần gửi mới sau 95 giây. Xác minh tiếp tục tay và xuất bản đã lưu.
