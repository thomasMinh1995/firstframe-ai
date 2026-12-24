# Streaming UI 22 · Cập nhật vùng đọc nháp và tự trở về polling
P1 · `feat/draft-run-live-reader` → `dev` tại `b47919bd28e4968ad4a83c68f8faf91d9e7b8f74` · Sau PR 15 và [#795](https://github.com/thomasMinh1995/firstframe-ai/pull/795) · Dự kiến 425 dòng, tối đa 499.

Closes #794

## Hành vi
Mỗi lượt dùng một bộ điều phối trong DraftRunPanel. Nhận phiên bản v2 đã lưu qua GET events, kiểm dự án, nguồn và lượt. Gộp thông báo dồn, không làm lùi tiến độ, đọc bù bản cuối. Giữ CandidateAutosave, lựa chọn cảnh và bản đang viết. Khi luồng lỗi, thiếu API hoặc im lặng 45 giây, dùng polling 1,5–8 giây. Ngắt và dọn khi đổi lượt hoặc rời màn. Không tự gọi lại AI hay tự nhận nháp.

Chỉ thử `NEXT_PUBLIC_DRAFT_RUN_EVENTS=true` cùng `FIRSTFRAME_DRAFT_RUN_EVENTS=true` trong QA, mặc định tắt. Để quay lui, tắt cờ giao diện khi build rồi tải lại. Dùng nội dung thư của cha và con trong fixture SI của FirstFrame. Giữ nhãn, CSS và vùng đọc hiện tại.

## Kiểm tra
Trước khi sửa chạy `pnpm test` từ frontend với `draft-live.cjs`, khóa đồng hồ polling và báo cảnh mới. Giao diện cũ chưa đọc bản mới. Chạy lại cùng ca, kiểm thêm draft-follow-reader và draft-workflow-actions. Dùng lockfile, chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, kiểm diff và tổng thêm xóa với origin/dev.
Kiểm Chrome ở 320, 390 và desktop, bàn phím, focus, giảm chuyển động, hai ngôn ngữ và lệch vị trí đọc tối đa 3 px. Chạy mobile, `node tests/draft-live.browser.cjs` và đủ ma trận SI. Nháp 2/6 cảnh đọc sớm, cảnh hai lỗi vẫn giữ cảnh đầu, đợi góp ý và thao tác nhận. SQLite, dataset và provider giả cách ly, tắt dotenv.
Đo `node tests/stream-metrics.browser.cjs 30 draft2,draft6` sau làm nóng. Đối chứng polling trên cùng cây #795, p95 lưu → đọc 2.372,7 và 1.992,3 ms. Mục tiêu ≤ 1.000 ms, thời gian hoàn tất p95 tăng tối đa 10%, giữ số lượt gọi 10 và 14. Tự review, theo dõi CI và giữ PR ở dạng nháp.
