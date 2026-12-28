## Streaming UI 50 · Báo đúng bước cần duyệt phần thân trên thẻ Story plan

Refs #824

Nhánh `fix/stream-pending-plan-count` vào dev `32db8906f9bee8a483ad1370e3bc8826d3ba08cd`. Độc lập, dự toán 170 dòng, tối đa 499 gồm tài liệu. [Nghiệm thu trước](https://github.com/thomasMinh1995/firstframe-ai/issues/824#issuecomment-8141952370). Mở nháp, không merge, deploy, gọi Vertex hoặc đổi quota.

### Tiêu chí và cách kiểm

Khi pending_turn, giữ Story plan đã lưu và tính đúng một bước cần tác giả duyệt, kể cả sau tải lại. Nhãn thẻ, số đếm và chỉ báo nhất quán ở VI và EN. Không đổi trạng thái chạy hoặc bộ đếm khi hết chặn. Chạy `pnpm test` và `node tests/draft-live.browser.cjs` với fixture streaming_acceptance. RED dự kiến hiển thị 0 bước cần xem. Kiểm Tab, Enter, Page Up, focus, độ lệch ≤ 3 px, không tràn ở 320, 390 px và desktop, không gửi lại.

Yêu cầu toàn bộ ca đạt khi chạy lại. Dùng tập phát triển xác định, provider giả, SQLite tạm mới. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, Chrome mobile, suite liên quan, kiểm diff, check_pr, tự review và CI. Nếu ghép nhầm cảnh, làm mất nguồn hay phát sinh yêu cầu thừa, dừng và kiểm lại fixture. Có thể đề xuất PR hoàn tác về nền trên, kiểm lại dữ liệu và luồng đọc nháp trước phát hành. Giữ #824 mở để xác minh trên staging khi có ngân sách riêng.

### Sửa và kiểm chứng

- Dùng cùng kết quả hiển thị cho thẻ và số đếm. Khi máy chủ báo pending_turn và plan đã lưu, giữ kết quả thứ ba, hiển thị “Cần duyệt phần thân”, bỏ dấu hoàn tất và cộng một bước cần xem. Không đổi dữ liệu đã lưu, thứ tự Tab hay cơ chế theo dõi.
- Trước sửa, kiểm thử kết xuất thất bại và Chrome 320 px hiển thị 0 bước cần xem. Sau sửa, kiểm cả VI và EN, cảnh báo độc lập, không đếm trùng, không có thẻ plan, đổi lý do chặn và hết chặn.
- Chrome 159, fixture streaming_acceptance_fixture.py, NEXT_PUBLIC_WORKSPACE_STREAM_V2=draft, NEXT_PUBLIC_DRAFT_RUN_EVENTS=true và FIRSTFRAME_DRAFT_RUN_EVENTS=true. Chạy `node tests/draft-live.browser.cjs` và `node tests/draft-tab-sync.browser.cjs`. Đạt 28/28 ca, gồm đồng bộ tab. Kiểm 320 × 720, 390 × 900, 1280 × 900 với giảm chuyển động. Tạm dừng sớm giữ focus, lệch thẻ lần lượt +0,297, +0,063 và +0,141 px. Trường hợp vẫn theo dõi cho phép tự cuộn và kiểm focus riêng. Khi pending_turn, có đúng 3/8 kết quả và 1 bước cần xem, không gửi thêm sau khi tải lại. Không phát sinh dàn cảnh hay Writer. Nguồn và kịch bản không đổi.
- Kiểm bổ sung 3/3 bằng bản sao tạm của ca early với NEXT_PUBLIC_ENABLE_UI_LANGUAGE=true, cookie ff_ui_language=en và nhãn tiếng Anh. Cùng ba khung, không tràn, độ lệch tuyệt đối tối đa 0,141 px, giữ “1 step needs attention” sau khi tải lại. Bản sao QA nằm ngoài PR. Kiểm kết xuất VI/EN và Chrome VI nằm trong PR.
- Typecheck, lint, 53 bộ frontend, build và diff đạt. Chrome 159 với fixture ui_workspace_fixture.py và `pnpm test:browser:screenplay-mobile` đạt 62/62 ở 320 và 390 px. Không nạp .env, dùng dữ liệu tạm. Kết quả cục bộ chưa chứng minh chuyển cảnh thật hoặc chi phí Vertex.
