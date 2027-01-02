# Phase 2.5 · Từ brief đến PDF trên staging

Ngày 15/12/2026. Nền đầu `origin/dev` tại `75915626dcbd23649fb2ad38f14c016aca7504d0`. Mỗi nhánh sau bắt đầu từ bản squash trước đã kiểm. Không đổi main, billing Gemini và trạng thái nháp #385. Thứ tự #329 → #328 → #350 → #356 → #297 → #352. Mỗi PR tối đa 499 dòng thêm và xóa.

Dùng checkout sạch, tắt dotenv, dữ liệu và SQLite tạm. Chạy kiểm thử hồi quy trước khi sửa, giữ cùng kỳ vọng sau sửa. Với tài liệu, kiểm bằng chứng và liên kết. Kiểm frontend bằng `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm luồng kịch bản ở 320/390 px. Đối chiếu toàn bộ diff GitHub, CI đúng head, squash vào dev sau khi đạt. Phân biệt lượt mới, dữ liệu phát lại và phép đọc mô phỏng. Giữ dữ liệu riêng ngoài Git.

## 1. [#329](https://github.com/thomasMinh1995/firstframe-ai/issues/329) · Sửa đúng phần vượt mốc khi sinh lại dàn cảnh

`fix/retry-outline-with-cut-violations` → dev · 350 dòng dự kiến · [Phiếu PR 1](pr-1-body.md)

Hai ứng viên cùng thêm hành động sau mốc của Mai. Khi thử lại, chỉ rõ cảnh, mốc, phần vượt và yêu cầu chấm dứt ở mốc. Nếu sai lặp lại, dừng trước Writer, giới hạn lần thử và giữ dấu vết.

Kiểm `python -m pytest -q tests/test_retry_scene_cut.py tests/test_pre_cut.py`.

## 2. [#328](https://github.com/thomasMinh1995/firstframe-ai/issues/328) · Giữ ranh giới cảnh khi chuyển từ Story Plan sang dàn cảnh

`fix/preserve-scene-boundaries-from-story-plan` → dev · 400 dòng dự kiến · [Phiếu PR 2](pr-2-body.md)

Kiểm hai cảnh khóa và brief mở. Không suy số cảnh từ số phần kể chuyện. Mai dừng tay trước khi ba sang giúp ở cảnh hai. Truyền đúng người, trạng thái vật, hành động, câu kết và trật tự trong cả hai luồng.

Kiểm `python -m pytest -q tests/test_mixed_scene_cuts.py tests/test_family_story_turns.py tests/test_outline_cut_handoff.py`.

## 3. [#350](https://github.com/thomasMinh1995/firstframe-ai/issues/350) · Giữ nguyên cảnh đạt và kiểm lại điểm nối

`fix/preserve-valid-scenes-on-outline-retry` → dev · 320 dòng dự kiến · [Phiếu PR 3](pr-3-body.md)

Kiểm lỗi đầu, giữa và cuối. Bảo toàn ID, nội dung, số giây và điểm nối của cảnh hợp lệ, đối chiếu mã băm. Nếu sửa làm thay đổi trạng thái nối, chặn trước Writer. Phát lại ba yêu cầu A/B và đối chứng hợp lệ.

Kiểm `python -m pytest -q tests/test_preserve_valid_scenes.py tests/test_pre_cut.py tests/test_staging_scene_evidence.py tests/test_scene_allocations.py`.

## 4. [#356](https://github.com/thomasMinh1995/firstframe-ai/issues/356) · Xác minh nguồn của góp ý Critic trên Gemini

`fix/validate-critic-evidence-on-gemini` → dev · 300 dòng dự kiến · [Phiếu PR 4](pr-4-body.md)

Tách lỗi nguồn, model, schema, dịch vụ và dữ liệu phát lại thiếu. Kiểm bảy kỳ vọng BK-07, phân biệt lựa chọn đã chốt với câu hỏi mở. Chỉ sửa lỗi đã tái hiện. Tách kết quả cục bộ và Gemini staging.

Kiểm `python -m pytest -q tests/test_critic_evidence_quotes.py tests/test_critic_author_choices.py tests/test_story_plan_review_contract.py tests/test_revision_review.py`.

## 5. [#297](https://github.com/thomasMinh1995/firstframe-ai/issues/297) · Phát triển diễn biến trong thời lượng từng cảnh

`fix/develop-scene-beats-for-target-duration` → dev · 450 dòng dự kiến · [Phiếu PR 5](pr-5-body.md)

So hai ca công khai, đo thoại và ước tính hành động riêng. Giữ mở, thân, kết, im lặng và mốc đã duyệt. Tránh cử chỉ lặp, không đặt số câu thoại. Thiếu chất liệu thì hỏi tác giả trước khi mở rộng.

Kiểm `python -m pytest -q tests/test_duration_writer.py tests/test_duration_pair.py tests/test_scene_development.py tests/test_response_beats.py tests/test_performance_and_conversation.py`.

## 6. [#352](https://github.com/thomasMinh1995/firstframe-ai/issues/352) · Nghiệm thu Chiếc khóa kéo trên giao diện staging

`docs/verify-fresh-screenplay-on-staging` → dev · 200 dòng dự kiến · [Phiếu PR 6](pr-6-body.md)

QA tài liệu, đỏ và xanh không áp dụng. Kiểm Google Login bằng tài khoản thường, sinh mới qua giao diện không góp ý tay, đúng 9/9 mốc v1 và 2/2 điểm dừng. So SHA, Langfuse, bản chọn và PDF. Tách lượt 301 giây, giữ ảnh và bằng chứng đã lọc.

Kiểm `python -m pytest -q tests/test_metric_v1.py tests/test_golden_run_evidence_staging.py`.

## Tiến độ

- Bước 1 · #329 · Nền `75915626dcbd23649fb2ad38f14c016aca7504d0`. 18/27 trượt trên dev, sau sửa 27/27 và 362 bài liên quan đạt. Toàn bộ backend trước lần rà khoảng trắng cuối đạt 2.698 bài, 1 bỏ qua. CI kiểm toàn bộ trên head.

- [#455](https://github.com/thomasMinh1995/firstframe-ai/pull/455) · #329 · 9a2fe8ce8e91056f68087164dd25c59d7df46257 · Đã kiểm và squash vào dev. SHA 211b8c8b8eb3965cf278db492a270c53c07ba81e. CI 4/4 đạt. 18/27 đỏ trên dev, 27/27 xanh. Phát lại xác định đúng câu 6 của cả hai bản cũ và cả hai phép đối chứng đạt. 362 kiểm thử liên quan, mobile 50/50.

- Bước 2 · #328 · Nền `211b8c8b8eb3965cf278db492a270c53c07ba81e`. 10/11 trượt trên dev. Sau sửa 11/11 và 260 bài liên quan đạt. Toàn bộ backend trước lần rà trùng thao tác cuối đạt 2.709 bài, 1 bỏ qua. CI kiểm lại trên head.

- [#456](https://github.com/thomasMinh1995/firstframe-ai/pull/456) · #328 · 69347ed42aef425eb696eddbbd00932e628f0884 · Đã kiểm và squash vào dev. SHA 818b8beed65d7021a6e4382204d3d4f98a86fe86. CI 4/4 đạt. Hai luồng cùng giữ điểm dừng trên 11 đối chứng, 260 kiểm thử liên quan. Sáu bản phát lại chuyển đúng bản cho Critic. Hai ca công khai không lặp lại thao tác ở kết.

- Bước 3 · #350 · Nền `818b8beed65d7021a6e4382204d3d4f98a86fe86`. 15/17 trượt trên dev, sau sửa 17/17 và 296 kiểm thử liên quan đạt. Backend 2.727 đạt, 1 bỏ qua.

- [#457](https://github.com/thomasMinh1995/firstframe-ai/pull/457) · #350 · 84e5418acce1a19a6bfa5cc2783decd3bbb989b3 · Đã kiểm và squash vào dev. SHA 2be67e46f24e9f0ca4a85c0fe2643ef7950fd39b. CI 4/4 đạt. Kiểm 296 bài, phát lại 3 yêu cầu A/B đều chặn. Đối chứng hợp lệ qua. Giữ riêng cảnh báo bổ sung ở B lượt một.

- Bước 4 · #356 · Nền `2be67e46f24e9f0ca4a85c0fe2643ef7950fd39b`. 18/33 trượt trên dev, sau sửa 33/33 và 188 bài liên quan đạt. Backend 2.760 đạt, 1 bỏ qua.

- [#458](https://github.com/thomasMinh1995/firstframe-ai/pull/458) · #356 · 71b62602054081aa80afceca9c4a438b55ba0913 · Đã kiểm và squash vào dev. SHA 4985cbe807e639d8bf0b32efbd4ae48c62704884. CI 4/4 đạt. BK-07 hai lần đạt 7/7. 188 kiểm thử liên quan. Giữ riêng nhóm mở rộng đạt 3/4 và chờ xác nhận Gemini trên bản mới.

- Bước 5 · #297 · Nền `4985cbe807e639d8bf0b32efbd4ae48c62704884`. 19/26 trượt trên dev, sau sửa 26/26 và 565 kiểm thử liên quan đạt. Backend 2.786 đạt, 1 bỏ qua.

- [#459](https://github.com/thomasMinh1995/firstframe-ai/pull/459) · #297 · 607dc09f3a75161ec1a3cd31f67f62c35da5199f · Đã kiểm và squash vào dev. SHA f3d2fbc7f905387ad6b4ba1686e4006e0901cd27. CI 4/4 đạt. 565 kiểm thử và 4/4 mốc dừng. Hai phim phát lại còn ngắn, giữ #297 mở để tiếp tục nghiệm thu.

- [Nghiệm thu #352](staging-352.md) · Hai lượt mới không góp ý tay. Bản 2–3 phút dừng ở kiểm dàn cảnh, bản 301 giây gặp HTTP 503 tại Story Plan. Giữ PR báo cáo nháp. Gemini đã tắt lại, không gắn billing.

- Bước 6 · #352 · Nền `f3d2fbc7f905387ad6b4ba1686e4006e0901cd27`. PR tài liệu, RED/GREEN không áp dụng. 62/62 kiểm thử metric và bằng chứng đạt. Nghiệm thu sản phẩm #352 còn mở.
