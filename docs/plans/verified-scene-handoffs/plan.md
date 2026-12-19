# Phase 2.6 · Từ cảnh được kiểm đến bản xuất

Ngày 15/12/2026. Nền đầu `origin/dev` tại `f3d2fbc7f905387ad6b4ba1686e4006e0901cd27`. Các lỗi ban đầu có trong [báo cáo #460](https://github.com/thomasMinh1995/firstframe-ai/pull/460). Không thay `main`, không bật billing Gemini, giữ #385 nháp. Triển khai theo thứ tự dưới đây. Mỗi nhánh sửa bắt đầu từ dev đã squash bước sửa trước. Ghi chính xác SHA nền trong phiếu PR. #352 là điểm đo trên staging ở giữa, không chặn sửa độc lập #297 và #348 nếu chưa có PDF. Không gộp báo cáo chưa đạt vào dev.

Dùng checkout riêng, kiểm không có tệp môi trường tự nạp, SQLite và dữ liệu QA tạm. Ghi lỗi trước sửa và chạy lại đúng kỳ vọng. Kiểm cả backend, frontend bằng `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` và luồng kịch bản 320/390 px. Soát toàn bộ diff GitHub, nhận xét, CI và SHA. Tổng thêm và xóa mỗi PR tối đa 499 dòng. Lưu ảnh, GIF và dữ liệu đã lọc ngoài Git. Tách số liệu sinh mới, phát lại, kiểm mô phỏng.

UI dùng [brief công khai](../../../demo/evaluations/family-short-film-golden-v1/cases.json) và fixture workspace. Theo [DESIGN.md](../../../DESIGN.md), dùng lại panel, kiểu thông báo, màu nền, chữ và focus trong `draftWorkflow.css`. Trước khi có kết quả chỉ hiển thị bước đang chạy. Nếu bị chặn, chỉ phần thực sự đã lưu và lối xử lý an toàn. Khi có cảnh thật, hiện số cảnh cùng tiến độ. Kiểm ở cả dạng thẻ và tổng quan bằng bàn phím.

## 1. [#461](https://github.com/thomasMinh1995/firstframe-ai/issues/461) · Đếm đúng lượt kéo của nhân vật trước điểm dừng

`fix/count-performed-pulls-before-scene-cut` → dev · sửa lỗi · dự kiến 230 dòng · [Phiếu PR 1](pr-1-body.md)

Tái hiện lỗi từ #460. Trong cả hai ứng viên, bộ kiểm bỏ lượt kéo có cụm “dùng tay phải” nên cảnh hợp lệ về số lần bị chặn. Kiểm tay trái, tay phải, chủ thể và số lần, kể cả kéo thiếu hoặc thừa. Không tính câu thoại, phủ định, thao tác dự kiến và danh từ khóa kéo. Giữ ràng buộc điểm dừng, đối chiếu hai ứng viên thật và các ca đối chứng. Không đặc cách tên hoặc câu của một brief.

Đỏ khi tái hiện lỗi trên dev. Xanh khi đáp ứng các tiêu chí và giữ đối chứng. Kiểm `python -m pytest -q tests/test_performed_pulls.py tests/test_retry_scene_cut.py tests/test_pre_cut.py`.

## 2. [#462](https://github.com/thomasMinh1995/firstframe-ai/issues/462) · Chặn lặp hành động nối cảnh và lời dẫn trước câu cuối

`fix/prevent-repeated-handoffs-and-dialogue-cues` → dev · sửa lỗi · dự kiến 350 dòng · [Phiếu PR 2](pr-2-body.md)

Tái hiện phần chuyển của cảnh một và mở cảnh hai cùng cho một người bước đến, cùng lỗi ghép hai lời dẫn hỏi ở #460. Kiểm điểm nối và lời dẫn trước khi giữ cảnh qua lần sửa. Giữ đúng người nói, người nhận, câu khóa, hành động đã đạt và thứ tự. Phân biệt lặp thật với hai người khác nhau, hành động còn dự định hoặc các nhịp khác nhau. Không tự xóa tình tiết hợp lệ.

Đỏ khi tái hiện lỗi trên dev. Xanh khi đáp ứng các tiêu chí và giữ đối chứng. Kiểm `python -m pytest -q tests/test_outline_handoff_cues.py tests/test_preserve_valid_scenes.py tests/test_outline_cut_handoff.py`.

## 3. [#356](https://github.com/thomasMinh1995/firstframe-ai/issues/356) · Tách lời kể khỏi lời nhân vật và kiểm trích dẫn của Critic

`fix/ground-critic-quotes-and-dialogue` → dev · sửa lỗi · dự kiến 360 dòng · [Phiếu PR 3](pr-3-body.md)

Kiểm nguyên văn các dẫn chứng trong cùng đoạn. Không ghép qua đoạn khác hoặc bỏ câu giữa. Phân biệt cách gọi trong lời kể và xưng hô trong thoại. Không tự đặt thêm thoại hay thay quyền chọn của tác giả. Kiểm phản hồi Gemini lưu ở #460, đối chứng sai và đúng, hồi quy BK-07. Không nới bộ kiểm nguồn.

Đỏ khi tái hiện lỗi trên dev. Xanh khi đáp ứng các tiêu chí và giữ đối chứng. Kiểm `python -m pytest -q tests/test_critic_dialogue_evidence.py tests/test_critic_evidence_quotes.py tests/test_revision_review.py`.

## 4. [#463](https://github.com/thomasMinh1995/firstframe-ai/issues/463) · Báo đúng trạng thái khi dàn cảnh bị chặn trước Writer

`fix/report-blocked-draft-outline-accurately` → dev · sửa lỗi · dự kiến 380 dòng · [Phiếu PR 4](pr-4-body.md)

Sau #177, lượt #460 hiển thị đã lưu dàn cảnh dù chỉ có khung trống. Tách tiến độ kỹ thuật khỏi nội dung đã được chấp nhận. Đồng bộ tổng quan và thẻ. Nêu đúng bước và nguyên nhân an toàn, giữ phần đã lưu, không báo số cảnh giả. Phân biệt lỗi dịch vụ và lỗi điểm dừng. Kiểm dữ liệu trống, đang chạy, bị chặn, đã có cảnh, tiếp tục. Thử bàn phím, chiều rộng 320 và 390 px.

Đỏ khi tái hiện lỗi trên dev. Xanh khi đáp ứng các tiêu chí và giữ đối chứng. Kiểm `pnpm test && pnpm run test:browser:screenplay-mobile`.

## 5. [#352](https://github.com/thomasMinh1995/firstframe-ai/issues/352) · Nghiệm thu Chiếc khóa kéo qua giao diện staging

`docs/verify-fresh-screenplay-on-staging` → dev · báo cáo · dự kiến 200 dòng · [Phiếu PR 5](pr-5-body.md)

Chạy dự án mới bằng tài khoản Google thường, không sửa tay hoặc góp ý. Giữ brief hai cảnh 120–180 giây, tách phép thử 301 giây. Kiểm SHA, bản lưu, trace Langfuse, Writer, bản chọn và PDF. Cần 9/9 mốc v1 và 2/2 điểm dừng. Ghi bước lệch đầu cùng nguyên nhân, không tính dữ liệu thiếu thành điểm 0. Tiếp tục PR nháp #460. Không thay báo cáo #385, giữ billing tắt, lưu ảnh đã lọc cùng từng bước ngoài Git.

Tài liệu, RED/GREEN N/A. Đối chiếu bằng chứng, liên kết và từng trang PDF nếu có. Kiểm `python -m pytest -q tests/test_metric_v1.py tests/test_golden_run_evidence_staging.py`.

## 6. [#297](https://github.com/thomasMinh1995/firstframe-ai/issues/297) · Phát triển phần thân theo thời lượng đã chốt

`fix/develop-screenplay-beats-within-scene-time` → dev · sửa lỗi · dự kiến 450 dòng · [Phiếu PR 6](pr-6-body.md)

Tái hiện hai bản phát lại ngắn hơn mục tiêu. Kiểm lựa chọn, phản ứng và thay đổi nhìn thấy được trước mốc cuối. Giữ cảnh, thứ tự, đạo cụ, im lặng, tương tác và câu kết. Không kéo dài bằng cử chỉ lặp hay áp số từ và số câu thoại. Kiểm hai phim gia đình 120–180 giây. Báo riêng thời gian thoại, hành động, giả định và phần chưa được diễn thử. Tách kiểm v1 và phần được sáng tạo theo v1.1.

Sau kiểm #352 trên `2e1b999`, bổ sung đối chứng khi kéo sai vật trước Writer. Cảnh kéo cạnh nắp thay vì con trượt đã qua kiểm dù đúng số lần. Giữ nguyên các trường hợp tác giả yêu cầu di chuyển cả vật. Kiểm phân bổ nhịp vướng và phần đổi cách làm, giữ cử chỉ có căn cứ thay cho nhịp thở. So bản phát lại và kết quả mới trên staging nếu dịch vụ đáp ứng.

Đỏ khi tái hiện lỗi trên dev. Xanh khi đáp ứng các tiêu chí và giữ đối chứng. Kiểm `python -m pytest -q tests/test_scene_performance_budget.py tests/test_duration_writer.py tests/test_scene_development.py`.

## 7. [#348](https://github.com/thomasMinh1995/firstframe-ai/issues/348) · Kiểm phục hồi sau Gemini 429 và 503

`fix/recover-draft-checkpoints-after-provider-errors` → dev · sửa lỗi · dự kiến 350 dòng · [Phiếu PR 7](pr-7-body.md)

Phát lại lỗi dịch vụ với provider mô phỏng. Phân biệt từ chối rõ ràng, yêu cầu chưa gửi và kết quả chưa rõ. Giữ checkpoint, cấu hình, cảnh đã đạt, giới hạn gọi và ngân sách. Không tự gửi lại khi chưa rõ kết quả hay tạo trùng. Kiểm tiếp tục qua API và UI, không cố làm cạn quota thật. Chỉ sửa lỗi tái hiện, ghi báo cáo nếu hành vi đã đúng.

Đỏ khi tái hiện lỗi trên dev. Xanh khi đáp ứng các tiêu chí và giữ đối chứng. Kiểm `python -m pytest -q tests/test_provider_checkpoint_recovery.py`.

## Kết quả

- Bước 1 · #461 · Nền `f3d2fbc7f905387ad6b4ba1686e4006e0901cd27`. 25/48 kiểm thử mới trượt trên dev, sau sửa đạt 48/48 và 242 bài liên quan. Backend đạt 2.834 bài, bỏ qua một bài lịch sử, 7 cảnh báo.

- [#464](https://github.com/thomasMinh1995/firstframe-ai/pull/464) · #461 · Head `e09088400a46ed72c942e792bcaa1bdd8fc0eb26`. CI 4/4 đạt, squash vào dev tại `1a500e31a00d0c0a0332dd4d7640176632646707`.

- Bước 2 · #462 · Nền `1a500e31a00d0c0a0332dd4d7640176632646707`. 25/46 kiểm thử mới trượt trên dev, sau sửa đạt 46/46, nhóm liên quan đạt 381 bài, thêm 13 bài dẫn chứng. Backend đạt 2.880 bài, bỏ qua một bài lịch sử, 7 cảnh báo.

- [#465](https://github.com/thomasMinh1995/firstframe-ai/pull/465) · #462 · Head `740d1aac826427dfd131439c8c63fa470f31b6c1`. CI 4/4 đạt, squash vào dev tại `29b1f8ee3c37eda15ea4409db15c42f0821a9e98`.

- Bước 3 · #356 · Nền `29b1f8ee3c37eda15ea4409db15c42f0821a9e98`. 26/44 ca mới trượt trên dev, sau sửa đạt 44/44 và 259 bài liên quan. Backend đạt 2.924 bài, bỏ qua một bài lịch sử, 7 cảnh báo.

- [#466](https://github.com/thomasMinh1995/firstframe-ai/pull/466) · #356 · Head `3a8b190e00ac075df496e6214da6f0af7321c739`. CI 4/4 đạt, squash vào dev tại `f48e52e9104db582077e7209760753f4466f76f9`.

- Bước 4 · #463 · Nền `f48e52e9104db582077e7209760753f4466f76f9`. Backend `python -m pytest -q tests/test_draft_outline_status.py` trượt 8/10 trước sửa, sau đạt 10/10 và 54 bài liên quan. Toàn backend 2.934 đạt, bỏ qua một bài lịch sử, 7 cảnh báo. Kiểm trạng thái frontend và Chrome tái hiện dàn cảnh rỗng trước sửa, sau đạt 39 bộ frontend và 50/50 mobile.

- [#467](https://github.com/thomasMinh1995/firstframe-ai/pull/467) · #463 · Head `e5688c6142ae2a479d9128b97af6ad3fb31d670d`. CI 4/4 đạt, squash vào dev tại `2e1b999cd16f4b6e64a2974aca85560be5958a0c`.

- [#460](https://github.com/thomasMinh1995/firstframe-ai/pull/460) · #352 · Head `b325c56d0dee24dc18ed956dd9841cef641a25ed`. PR nháp. CI 4/4 đạt. Bản gốc dừng khi sửa dàn cảnh do 503. Hai lần chủ động tiếp tục giữ đúng lượt. Khớp 4/6 bản, 6 phản hồi và 3 lần từ chối. Dàn cảnh lưu đạt 3 mốc, trượt 1 do kéo nhầm cạnh nắp va-li, 5 chưa xác minh. Writer gặp 503. Đối chứng 301 giây dừng tại Story Plan với 503. Không có PDF, giữ #352 mở, AI đã tắt lại và Gemini không gắn billing.

- Bước 6 · #297 · Nền `2e1b999cd16f4b6e64a2974aca85560be5958a0c`. 35/85 bài mới trượt trên dev. Sau sửa đạt 85/85, 161 bài theo lệnh trên, 593 bài liên quan. Backend đạt 3.019 bài, bỏ qua một bài lịch sử, 7 cảnh báo.

- [#468](https://github.com/thomasMinh1995/firstframe-ai/pull/468) · #297 · Head `65a8a8fef4f06c1e02d23b6e3cb89ca761537524`. CI 4/4 đạt, squash vào dev tại `9485555280160582cae01c83efa52ca9f5e08555`.

- Bước 7 · #348 · Nền `9485555280160582cae01c83efa52ca9f5e08555`. 33/60 bài mới trượt trên dev. Sau sửa đạt 60/60, 245 bài liên quan. Toàn backend đạt 3.079 bài, bỏ qua một bài lịch sử, 7 cảnh báo. Trước sửa, kiểm tra giao diện trượt ở nhãn và phiên bản cũ. Sau sửa, Chrome ở 320, 390 và 1440 px giữ đúng tiến độ và chỉ gửi một lần sau khi xác nhận.

- [#469](https://github.com/thomasMinh1995/firstframe-ai/pull/469) · #348 · Head `8e3cd934954d4424f0530a964c6b722af80f17fe`. CI 4/4 đạt, squash vào dev tại `d10b022a3798ea9afe0828740aeb3982ea76cd2a`.

- Kiểm lại #352, #297 và #348 trên `d10b022` · [Báo cáo hai phim và các lần phục hồi](../family-film-workflow-reliability/phase-26-352.md). Ghi nhận 22 sự kiện, khớp hai phản hồi và năm lần 503. Thử lại ba lần trên đúng bước, giữ phần đã lưu khi tắt Gemini. Cả hai phim dừng ở Story Plan. Chưa có bản chọn và PDF trên bản này để chấm 9/9 cùng 2/2 mốc dừng. Giữ #460 và #385 nháp.
