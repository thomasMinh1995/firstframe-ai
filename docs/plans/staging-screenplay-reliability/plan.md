# P0 · Độ tin cậy và chất lượng kịch bản staging

Ngày 13/12/2026. Nền dev `a9b0148e5b3e50bae71145ae366fbd8da5283960`. #356 và #357 đã nâng lên P0. Nối tiếp [đợt đo staging](../staging-p0/plan.md), giữ [PR #385](https://github.com/thomasMinh1995/firstframe-ai/pull/385) làm báo cáo chờ nghiệm thu. Các PR sửa lỗi được tự rà, kiểm CI và squash lần lượt vào dev. Ghi lại nền thực tế sau từng lần squash. Giữ main nguyên trạng.

## Thứ tự triển khai

| PR theo kế hoạch | Issue | Nhánh → dev | Dự toán thêm và xóa | Kiểm đỏ rồi xanh |
| --- | --- | --- | ---: | --- |
| [1](pr-1-body.md) | #353 | `fix/resume-staging-drafts-after-gemini-unavailable` | 340 | `python -m pytest -q tests/test_draft_unavailable.py` · Phản hồi 503 rõ ràng hiện bị coi như lần gọi không rõ kết quả. Khi sửa, cho tiếp tục từ bản đã lưu có giới hạn, không gửi lại yêu cầu mơ hồ. |
| [2](pr-2-body.md) | #353 | `fix/verify-scene-actions-before-preserving-cuts` | 466 | Sau 1, `python -m pytest -q tests/test_staging_scene_evidence.py` · Tái hiện sai thứ tự, lặp điểm cắt, bỏ sót tiền đề và bắt nhầm từ tương đương. Bảo toàn đúng cảnh đạt và kiểm lại sau ghép. |
| [3](pr-3-body.md) | #356 | `fix/ground-story-plan-feedback-in-author-choices` | 319 | Sau sửa #353, `python -m pytest -q tests/test_critic_author_choices.py` · Kiểm trích dẫn sai nguồn, đề xuất trái ý tác giả, câu hỏi còn mở. Giữ giới hạn về im lặng hoặc thoại tự chọn ngay cả khi mô hình tự nhận góp ý an toàn. |
| [4](pr-4-body.md) | #356 | `fix/verify-critic-edits-against-source-cards` | 447 | Sau 3, `python -m pytest -q tests/test_ordered_story_review.py` · Kiểm nhận xét của Qwen 3.5 tiếng Việt trên card gốc và kiểm hệ quả của bản sửa trước khi công bố. Đối chiếu bảy kỳ vọng BK-07 hai lượt, tách nhãn và nội dung. |
| [5](pr-5-body.md) | #357 | `fix/develop-scene-arcs-before-locked-cuts` | 480 | Sau #356, `python -m pytest -q tests/test_scene_development.py` · Tái hiện việc chỉ ghép cử chỉ mẫu. Phân bổ nhịp theo thời lượng, nối hành động và phản ứng trước mốc, chặn lặp, kể trước hoặc kể sau điểm dừng. |
| [6](pr-6-body.md) | #357 | `fix/place-dialogue-at-approved-action-beats` | 462 | Sau 5, `python -m pytest -q tests/test_scene_dialogue_timing.py` · Tái hiện mất đối đáp khi hai người có mặt và hành động không chứa từ “để”. Bảo vệ người nói, xưng hô, thứ tự, im lặng và câu khóa. Đọc diễn thử, so sáu ca staging với các lượt cũ theo v1. |

Tách #357 tại nền `bc722c4a79d549cf31afe21911160d069c241775`. Có hai đường viết cảnh, một đường ghép các hành động đã chốt và một đường viết cả cảnh. Đợt trước có cảnh giải quyết việc chung đi theo đường viết cả cảnh dù brief có điểm dừng tay. Kiểm riêng việc giữ nguồn và việc đặt thoại, tránh tăng giới hạn ngữ cảnh hoặc số lần gọi. Chỉ đo chính thức sau khi cả hai phần đã lên staging.

Khi thử lại #291, Qwen có lúc đánh dấu nội dung chưa chắc chắn trong khi kết luận đạt. Một số trích dẫn đổi kiểu dấu nháy. Tách PR 3 thành kiểm nguồn dùng chung và PR 4 kiểm bản sửa của Qwen để có thể kiểm lại từng phần. Giữ #356 mở đến khi có cả lượt xác nhận.

Giới hạn 499 dòng mỗi PR. Nếu cần chia, cập nhật kế hoạch và thêm mẫu trước khi mở PR. Không dùng dữ liệu đáp án để tạo quy tắc theo tên nhân vật hoặc theo từng đề. Dữ liệu hồi quy A/B chỉ lưu ở vùng QA.

## Điều kiện kiểm

- Checkout mới theo SHA dev. Cấm nạp dotenv. SQLite và fixture riêng trong thư mục tạm. Trước khi sửa hành vi phải thấy lỗi mong đợi trên chính nền ghi ở PR. Không hạ kỳ vọng đang có.
- Chạy kiểm thử tập trung và backend, frontend với `npm ci` theo lockfile rồi `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, kiểm mobile 320 và 390 px. So diff, mã tệp, đầu nhánh, thảo luận và mọi kiểm tra CI trước khi squash. Chờ deploy xanh trên đúng SHA.
- Giữ Gemini không gắn billing, cùng model Flash-Lite, giới hạn 24 yêu cầu mỗi dự án, 180 giây, 4.096 token đầu ra mỗi lần. Web để AI tắt. Chỉ tiến trình QA trong backend staging có khóa. Dừng ở 429, lỗi quyền hoặc kết quả chưa rõ. Ghi riêng lần tiếp tục sau 503 và không xóa lịch sử lần thất bại.
- Đối chiếu lỗi #353 trên dữ liệu đã ghi và trên staging. Sau #357 đo cả sáu ca với brief gốc, sinh mới Story Plan và dàn cảnh. Không góp ý thủ công, không dùng lại kịch bản. Kiểm checksum v1, ghép đúng trace Langfuse, bản trung gian, lựa chọn và PDF. Tách lượt đầu, tiếp tục và dự án mới.
- [Metric v1](../../evaluations/screenplay-quality-rubric-v1/README.md) cần 6/6 PDF khớp, A/B 5/5 mốc tại dàn cảnh áp dụng, Writer và PDF. Chấm từng hành động, chủ thể, thứ tự, trạng thái nối, kết cảnh. Đánh giá mở, thân, kết, quan hệ, lời thoại hoặc khoảng lặng, nhịp kết và thời lượng theo brief. Báo rõ bước lệch đầu tiên và dữ liệu còn thiếu. Không bù điểm giữa các lượt. Chưa đạt thì giữ #385 ở dạng nháp.

## Tiến độ trên dev

- [#386](https://github.com/thomasMinh1995/firstframe-ai/pull/386) · #353 · 293 dòng. Đã so toàn bộ diff, kiểm phản hồi và CI tại `93a8dc515dee1985d9f8aa48c3e535364f77ab63`. Đã squash và [deploy staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49079123853) trên `dbe03c0d1ffc8080241d457150d7e01b647858c1`, nền PR tiếp theo. Bốn job PR và ba workflow trên dev đều đạt. HTTPS trả 200 cho trang chủ và health, 401 cho API AI chưa đăng nhập.

- [#387](https://github.com/thomasMinh1995/firstframe-ai/pull/387) · #353 · 444 dòng. Đã so toàn bộ diff, kiểm phản hồi và CI tại `5a942fd3e9d31bed5875bab2c49a646d4da069af`. Đã squash và [deploy staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49080569052) trên `17ec3f8a898d73ec08a3698fcb8eaa2279b282de`, nền PR tiếp theo. Toàn bộ CI đạt. Phát lại dàn cảnh cũ bắt được hai cảnh lệch của B và phân biệt đúng lỗi từng cảnh của A.

- [#388](https://github.com/thomasMinh1995/firstframe-ai/pull/388) · #356 · 279 dòng. Đã so toàn bộ diff, kiểm phản hồi và CI tại `65c7f1a7a00331aa3d21c270672a82714a2ae7b4`. Đã squash và [deploy staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49083472741) trên `3f8bf296aa429b518ecce5ef4e688693738ead22`, nền PR tiếp theo. Đã kiểm 25/25 tình huống nguồn, lựa chọn mở và quyền im lặng. Đợi xác nhận BK-07 để kết luận #356.

- [#389](https://github.com/thomasMinh1995/firstframe-ai/pull/389) · #356 · 471 dòng. Đã so toàn bộ diff, kiểm phản hồi và CI tại `f6213c080a9e953dc98b1ef8a93d0f956b1f3f90`. Đã squash và [deploy staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49086920711) trên `bc722c4a79d549cf31afe21911160d069c241775`, nền PR tiếp theo. Bốn job PR và ba workflow dev đã đạt. Hai lượt BK-07 đều đạt 7/7 nhãn và 7/7 nội dung ở đầu ra ứng dụng. Bốn ca bổ sung đạt 3/4 nhãn. Một trường hợp giữ bí mật vẫn bị Qwen xếp chưa rõ, ứng dụng đã ngăn hỏi lặp.

- [#390](https://github.com/thomasMinh1995/firstframe-ai/pull/390) · #357 · 424 dòng. Đã so toàn bộ diff, kiểm phản hồi và CI tại `3c481e70992f34267a5b1cf094e2c96af7ed0a3e`. Đã squash và [deploy staging](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/49088515583) trên `54ba06a4e957f3eb084590ee3510172f3f661fb0`, nền PR tiếp theo. Toàn bộ CI đạt. Đã thử dựng yêu cầu trên 17 bản cảnh cũ, cả 52 tình huống phát triển diễn xuất đã qua kiểm. Tiếp tục phần thoại trên nền này.
