# Phase 2.7 · Giữ mạch diễn từ brief tới PDF

Ngày 16/12/2026. Loại sửa lỗi. Nền đầu `origin/dev` tại `d10b022a3798ea9afe0828740aeb3982ea76cd2a`. Tiếp [Phase 2.6](../verified-scene-handoffs/plan.md). Năm PR vào `dev` theo thứ tự dưới đây, mỗi nhánh phụ thuộc bắt đầu sau khi squash PR trước và xác minh lại SHA. Không thay main. Giữ #385 và #460 nháp. Dev là nhánh mặc định, dùng Refs trong PR sửa từng phần, dành lệnh đóng cho khi đạt nghiệm thu.

## Căn cứ và phạm vi

- Dùng hai brief công khai trong [bộ phim gia đình](../../../demo/evaluations/family-short-film-golden-v1/cases.json). Ở lần kiểm trên d10b022, Khóa kéo đạt 6/9, ba mốc chưa xác minh. Cúc áo đạt 7/9. Cả bốn cảnh cắt đúng lúc. Khóa kéo ước 38–73 giây và Cúc áo 54–98 giây so với 120–180 giây. Phân biệt vị trí khi dừng và thời điểm cắt.
- Hai lượt Critic Gemini cùng sai một trong sáu dẫn chứng. BK-07 cục bộ hai lượt đều 6/7. Writer chỉ giữ 7/62 câu dẫn và vẫn lọt hai câu sai nhân quả. Rà sau Writer mới gửi 15/30 khối, lưu 1/4 cảnh. 48 lần gửi cả hai nháp gồm 19 lỗi 503.
- Không dùng tên ca, tên người, đáp án metric hay danh sách câu mẫu để chọn hành vi sản phẩm. Không đổi brief, model, hạn mức, billing hoặc phiếu v1. Không chỉnh tay để cứu kết quả. Dành ảnh minh họa cho #358–#360 nếu staging chưa có ảnh khớp bản đọc.

## 1. [#352](https://github.com/thomasMinh1995/firstframe-ai/issues/352) · Giữ vị trí đạo cụ đã chốt qua Story Plan và dàn cảnh

`fix/keep-locked-prop-state-through-outline` → dev · Dự kiến 390 dòng thêm và xóa · [Phiếu 1](pr-1-body.md)

Tái hiện mất vị trí kèm mệnh đề chưa đáp. Giữ đúng phía khi đạo cụ xuất hiện, phát hiện mâu thuẫn trước Writer, giữ lời cuối đúng người và không viết sau mốc. Kiểm cả vật khác, di chuyển chủ ý, câu phủ định và xung đột.

Chạy `python -B -m pytest -q tests/test_locked_prop_location.py` trước và sau sửa trên cùng nền, sau đó chạy toàn bộ backend.

## 2. [#356](https://github.com/thomasMinh1995/firstframe-ai/issues/356) · Dùng đúng thẻ nguồn và phân biệt lời kể với thoại

`fix/ground-critic-in-exact-cards-and-author-intent` → dev · Dự kiến 360 dòng thêm và xóa · [Phiếu 2](pr-2-body.md)

Tái hiện trích nhầm thẻ con, lời kể bị coi là lời xưng hô, bỏ sót tiết lộ. Đối chiếu nhãn, nội dung và thẻ nguồn trên hai bộ BK-07 mới, giữ câu hỏi còn mở và lựa chọn không bắt buộc.

Chạy `python -B -m pytest -q tests/test_critic_card_alignment.py` trước và sau sửa trên cùng nền, sau đó chạy toàn bộ backend.

## 3. [#297](https://github.com/thomasMinh1995/firstframe-ai/issues/297) · Giữ đúng thứ tự và loại thao tác bị ghép hai lần

`fix/check-action-order-before-screenplay-handoff` → dev · Dự kiến 370 dòng thêm và xóa · [Phiếu 3](pr-3-body.md)

Tái hiện ghép trùng một lần đặt áo và lời dẫn báo kết quả trước khi khâu hoặc cắt chỉ. Chặn từ bước đầu có lỗi, giữ phản ứng hợp lệ, lần lặp có chủ ý và câu khóa.

Chạy `python -B -m pytest -q tests/test_performed_action_order.py` trước và sau sửa trên cùng nền, sau đó chạy toàn bộ backend.

## 4. [#297](https://github.com/thomasMinh1995/firstframe-ai/issues/297) · Phát triển phần thân trong thời lượng đã chọn

`fix/develop-performable-beats-within-scene-budget` → dev · Dự kiến 430 dòng thêm và xóa · [Phiếu 4](pr-4-body.md)

Tái hiện dồn chất liệu vào một vị trí và mất diễn biến sau ghép. Kiểm nhịp diễn sau lọc, phần thân, lượt đáp, thay đổi cách làm và im lặng. Giữ cắt tức thì. Không ép số câu hoặc chèn thời gian chờ.

Chạy `python -B -m pytest -q tests/test_performable_scene_time.py` trước và sau sửa trên cùng nền, sau đó chạy toàn bộ backend.

## 5. [#470](https://github.com/thomasMinh1995/firstframe-ai/issues/470) · Rà soát theo cảnh với Gemini và kiểm đủ từng khối

`fix/batch-gemini-screenplay-review-by-scene` → dev · Dự kiến 425 dòng thêm và xóa · [Phiếu 5](pr-5-body.md)

Tái hiện một lần gửi cho mỗi khối. Kiểm nhóm, trần ngữ cảnh và đầu ra, thứ tự, mã nguồn, thiếu/trùng/sai mã, phản hồi lỗi, ưu tiên quyết định tác giả và phục hồi. Hai phim ngắn hướng tới một yêu cầu cho mỗi cảnh.

Chạy `python -B -m pytest -q tests/test_gemini_scene_review.py` trước và sau sửa trên cùng nền, sau đó chạy toàn bộ backend.

## Cổng kiểm chung

1. Checkout sạch riêng trong thư mục tạm. Xác nhận không có dotenv tự nạp, tắt dotenv. Dùng SQLite và dataset trong thư mục tạm cho mỗi lần kiểm. Không dùng CSDL của workspace.
2. Ghi lỗi đỏ, cùng bài xanh, phát lại ngoại tuyến và tự review. Cài bằng `npm ci` theo lockfile. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong frontend và suite screenplay mobile 320/390 px với fixture QA.
3. Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`, trần 499 dòng mỗi PR tính cả tài liệu. Review diff GitHub, nhận xét và toàn bộ CI đúng SHA. Xác minh squash và deploy trên dev.
4. Hai dự án staging qua Google HTTPS, sinh mới từ brief, chọn và tải PDF. Khớp release, đầu vào, phản hồi, sáu bản, người nói và trang với Langfuse. Ghi số yêu cầu vật lý từng bước, 429/503, dùng lại và phê duyệt thử lại. Không tự gửi lại bước chưa rõ kết quả. Giữ Gemini không gắn billing và tắt lại sau kiểm.
5. Dùng [v1](../../evaluations/screenplay-quality-rubric-v1/README.md) kiểm đúng 9/9 và 2/2 điểm dừng từng phim, mở, thân, kết, tương tác và khoảng lặng. Đo riêng thoại, ước hành động, ghi giới hạn phép đo. [v1.1](../../evaluations/screenplay-quality-rubric-v1-1/README.md) chỉ đối chiếu nguồn. Tách lỗi sản phẩm, lỗi nhà cung cấp và điều chưa xác minh. Giữ ảnh tĩnh và GIF đã lọc trong gói QA riêng.

## Tiến độ

- Bước 1 · #352 · Nền `d10b022a3798ea9afe0828740aeb3982ea76cd2a`. Trước sửa 27/43 trượt về vị trí, sau sửa 43/43 đạt. Backend đạt 3.122 bài, bỏ qua 1 bài lịch sử. Mobile 50/50.

- [PR #471](https://github.com/thomasMinh1995/firstframe-ai/pull/471) · #352 · Đã tự review, 4 kiểm tra CI đạt trên `f6cd6e18d3c62089f8d3f4328dcb020da628d924`. Squash vào `dev` tại `6cd6caf89eda8f0ba999131f9d904b6d95eb134c`.

- Bước 2 · #356 · Nền `6cd6caf89eda8f0ba999131f9d904b6d95eb134c`. Đỏ 14/29, sau sửa đạt 29/29 và 131/131 bài liên quan. Backend đạt 3.151 bài, bỏ qua 1 bài lịch sử. Mobile 50/50.

- [PR #472](https://github.com/thomasMinh1995/firstframe-ai/pull/472) · #356 · Đã tự review, 4 kiểm tra CI đạt trên `3915ad11c7fd5f67ec549edbaeab884393d500ac`. Squash vào `dev` tại `64f6ae0dd2197620c9db2c218059dac21c25d6df`.

- Bước 3 · #297 · Nền `64f6ae0dd2197620c9db2c218059dac21c25d6df`. Đỏ 22/53 bài trên nền cũ. Sau sửa đạt 53/53 và 394/394 bài liên quan. Thêm bốn phản ví dụ khi tự review, kiểm lại thay đổi người nhận và cách đặt. Backend đạt 3.204 bài, bỏ qua 1 bài lịch sử. Mobile 50/50.

- [PR #473](https://github.com/thomasMinh1995/firstframe-ai/pull/473) · #297 · Đã tự review, 4 kiểm tra CI đạt trên `73ea8de4153f7cef6ecf7b081cfdbba181c8b7ed`. Squash vào `dev` tại `8b5361b9987b2df3b88da50a3646078221ec0e12`.

- Bước 4 · #297 · Nền `8b5361b9987b2df3b88da50a3646078221ec0e12`. Đỏ 21/31 bài trên nền cũ. Sau sửa đạt 31/31 và 580/580 bài liên quan. Đã kiểm tên theo nguồn, HTTP giả lập, cảnh 12 hành động sát trần và kết quả tức thì. Backend đạt 3.235 bài, bỏ qua 1 bài lịch sử. Mobile 50/50.

- [PR #474](https://github.com/thomasMinh1995/firstframe-ai/pull/474) · #297 · Đã tự review, 4 kiểm tra CI đạt trên `d3088c95a2d7826ff1ff33a3d95916bec4768554`. Squash vào `dev` tại `95994d2b4b4e96372032cd00cc0d7731e645b72c`.

- Bước 5 · #470 · Nền `95994d2b4b4e96372032cd00cc0d7731e645b72c`. Đỏ 29/33 bài trên nền cũ. Sau sửa đạt 33/33 và 275/275 bài liên quan. Đã kiểm phản hồi qua HTTP giả lập, API lưu kết quả, nhóm lỗi, giới hạn và dùng lại khi thử tiếp. Backend đạt 3.268 bài, bỏ qua 1 bài lịch sử. Mobile 50/50.

- [PR #475](https://github.com/thomasMinh1995/firstframe-ai/pull/475) · #470 · Đã tự review, 4 kiểm tra CI đạt trên `e1eb500974be846331cd1296ddf8cf0dd3aaed2c`. Squash vào `dev` tại `732b99a24424bc3401556884a489fab0eb527a7a`.

## Kiểm lại hai lượt mới sau #475

Nền `dev` tại `732b99a24424bc3401556884a489fab0eb527a7a`. Khóa kéo giữ vị trí nhưng dàn cảnh dùng cụm mô tả cách kéo, thêm hành động sau khi thả tay và bị chặn cả hai lần. Critic trích đúng 6/6 nhưng yêu cầu bổ sung cách xưng hô khi chưa chắc. Cúc áo trả trống bước ngoặt. Critic gặp HTTP 503 rồi góp ý trên chính ghi chú chờ duyệt. Hai phim chưa tới Writer. Lưu riêng cả hai lượt, không cộng điểm ở bước chưa chạy.

Triển khai tuần tự 6 → 7 → 8. Chỉ mở nhánh phụ thuộc sau khi squash và xác minh SHA. Dùng lại các bước kiểm dưới đây và tiêu chí ở năm bước đầu. Chạy mới cả hai brief sau triển khai cuối, so dấu vết từng lần gửi, số lần dùng lại, số khối đã rà, điểm dừng, thứ tự, thời lượng, người nói và nội dung PDF theo metric v1. Ghi nhận riêng từ chối dịch vụ và dừng đúng để xin tác giả duyệt. Không đổi billing, không mớm lời, không xóa lượt thất bại.

## 6. [#352](https://github.com/thomasMinh1995/firstframe-ai/issues/352) · Kiểm hai lần kéo và khóa đúng lúc ngừng tay

`fix/verify-slider-pulls-before-hand-stop` → dev · Dự kiến 360 dòng thêm và xóa · [Phiếu 6](pr-6-body.md)

Đếm thao tác qua cụm chỉ cách dùng tay, phân biệt kéo khóa với kéo va-li và kiểm người làm. Khi có bằng chứng dừng trên chính con trượt sau đủ hai lần kéo, bỏ phần ngồi chờ thừa. Giữ nguyên cảnh đúng. Chặn người sai, thiếu lần, phủ định, lần kéo mới và sai đối tượng.

Chạy `python -B -m pytest -q tests/test_stopped_slider.py` trên nền trước sửa để xác nhận lỗi, sau đó kiểm các ca đối chứng và chạy lại toàn bộ kiểm thử.

## 7. [#356](https://github.com/thomasMinh1995/firstframe-ai/issues/356) · Giữ đối chiếu có căn cứ khi đề xuất vượt quyền tác giả

`fix/keep-evidenced-critic-checks-without-unsafe-advice` → dev · Dự kiến 380 dòng thêm và xóa · [Phiếu 7](pr-7-body.md)

Tách câu gợi ý không an toàn khỏi kết luận có căn cứ. Không đổi câu hỏi chưa rõ thành yêu cầu thêm thoại. Kiểm lại đủ thẻ, trích nguyên văn và quyền tác giả. Không gửi Critic khi Story Plan còn ghi chú hệ thống yêu cầu tác giả chọn diễn biến.

Chạy `python -B -m pytest -q tests/test_critic_optional_advice.py` trên nền trước sửa để xác nhận lỗi, sau đó kiểm các ca đối chứng và chạy lại toàn bộ kiểm thử.

## 8. [#297](https://github.com/thomasMinh1995/firstframe-ai/issues/297) · Làm rõ phản ứng trong phần thân trước điểm dừng

`fix/guide-story-turn-before-locked-actions` → dev · Dự kiến 360 dòng thêm và xóa · [Phiếu 8](pr-8-body.md)

Phân biệt phản ứng có thể thực hiện bên trong hành động đã duyệt với tình tiết cần tác giả quyết định. Hướng dẫn lập kế hoạch thể hiện vai trò của người nhận trước khi thao tác kết thúc. Không chèn phản ứng sau mốc, không tự điền thay khi mô hình trả trống.

Chạy `python -B -m pytest -q tests/test_story_turn_guidance.py` trên nền trước sửa để xác nhận lỗi, sau đó kiểm các ca đối chứng và chạy lại toàn bộ kiểm thử.

- Bước 6 · #352 · Nền `732b99a24424bc3401556884a489fab0eb527a7a`. Đỏ 51/61 trên nền trước sửa. API lặp đề xuất rồi trả 422. Sau sửa đạt 61/61 và 343/343 bài liên quan, chỉ sinh một lần trước khi kiểm cắt trong ca API. Backend đạt 3.329 bài, bỏ qua 1 bài lịch sử. Mobile 50/50.

- [PR #476](https://github.com/thomasMinh1995/firstframe-ai/pull/476) · #352 · Đã tự review, 4 kiểm tra CI đạt trên `ca1d1562dc07f4e9e8ee963fcc77b8b95b7f07d1`. Squash vào `dev` tại `0e8a3585ec622cb877254ed09e6657ec8eda880d`.

- Bước 7 · #356 · Nền `0e8a3585ec622cb877254ed09e6657ec8eda880d`. Đỏ 9/29 bài trên nền trước sửa. Sau sửa đạt 29/29 và 250/250 bài liên quan, gồm thử lại sau 503, kiểm thẻ con, góp ý bắt buộc và bản chờ duyệt. Backend đạt 3.358 bài, bỏ qua 1 bài lịch sử. Mobile 50/50.

- [PR #477](https://github.com/thomasMinh1995/firstframe-ai/pull/477) · #356 · Đã tự review, 4 kiểm tra CI đạt trên `d40abca607d76e47ab450c76b4cebe306027da7c`. Squash vào `dev` tại `71ef6e3a01ccb69ba16aa3291eefea225424f8cd`.

### Phát hiện bổ sung trước bước 8

Phản hồi Gemini ở bản 732b99a có một hành động phối hợp mới ngay trước đoạn thử lại đã chốt. Khi lọc thao tác lặp, bộ ghép đã bỏ cả câu, làm mất phần đóng góp của người con. Ở ca còn lại, mô hình chọn để trống bước ngoặt. Nguồn giao cho Critic và dàn cảnh phải cùng giữ được lựa chọn của người nhận.

- Nêu rõ trong yêu cầu lập kế hoạch rằng một động tác phối hợp có thể làm thay đổi cách hai người làm việc. Chỉ trả trống khi thật sự thiếu căn cứ. Tôn trọng quyết định im lặng và không trả lời.
- Tách phần chuẩn bị mới khỏi phần kết quả đã có khi xác định được duy nhất thứ tự. Với nhịp phối hợp đồng thời, ghép vào động tác đang thực hiện trước khi đưa đồ vật đã xong trở lại chỗ cũ. Không tự thêm người, hành động, tình tiết hoặc câu thoại. Dừng chờ duyệt khi thiếu hoặc mâu thuẫn.
- Tái hiện cả hai lỗi, lỗi hoán đổi chủ thể, vật khác, câu lặp có chủ ý, xung đột nguồn và giới hạn ngữ cảnh. Kiểm qua API và nguồn lưu thực tế. Ghi riêng phản hồi thô, bản đã lưu và nguyên nhân đầu tiên theo từng phim.

- Bước 8 · #297 · Nền `71ef6e3a01ccb69ba16aa3291eefea225424f8cd`. Đỏ 34/64 bài trên nền trước sửa. Sau sửa đạt 64/64 và 628/628 bài liên quan. Đã thu hẹp điều kiện áp dụng chỉ dẫn sau khi phát hiện hai bài kiểm mã băm Qwen không còn khớp. Giữ nguyên toàn bộ chứng cứ tham chiếu. Backend đạt 3.422 bài, bỏ qua 1 bài lịch sử. Mobile 50/50.

- [PR #478](https://github.com/thomasMinh1995/firstframe-ai/pull/478) · #297 · Đã tự review, 4 kiểm tra CI đạt trên `f3a717030012a6131043cd6f109bbc2c9d10fd33`. Squash vào `dev` tại `01b38bb94a3f5301b9ec5788137b9a948c9b06c6`.

## Đối chiếu hai nháp trên 01b38bb và sửa tiếp

[Khóa kéo](https://jp.cloud.langfuse.com/project/cmxk4p6gn00caad0jc3nncjfe/traces?filter=traceId%3Bstring%3B%3Bcontains%3Bc63405afa5ac603124347aaf716df9d0) dừng trước Writer. Hai ứng viên thực hiện đủ hai lần kéo, cùng nới tay và dừng hẳn sau khi kẹt. Câu tả phối hợp trong lúc chà được ghép xuống sau lần kéo thử. [Cúc áo](https://jp.cloud.langfuse.com/project/cmxk4p6gn00caad0jc3nncjfe/traces?filter=traceId%3Bstring%3B%3Bcontains%3Beaa3b87c90e4ede360d85a30a3759c56) khớp 6/6 bản, 8/9 mốc v1 và 2/2 điểm dừng. Mất việc Huy đỡ vải khi ghép Story Plan. PDF có bốn lượt thoại. Ước tính 57–109 giây, giữ 5/30 câu diễn. Hai lần rà đủ 14 khối. Giữ riêng kết quả sinh mới và phát lại.

Bước 9 → kiểm #356 → 10 → 11. #356 đối chiếu được 6/6 dẫn chứng và bỏ gợi ý ép sửa trên từng trace. Kiểm hồi quy đủ bản chính và mở rộng, ghi nhận cảnh báo chưa chắc. Chỉ sửa thêm nếu thấy thay đổi ý tác giả. Đối chiếu lại hai brief trên cùng bản dev sau chuỗi sửa. Giữ #385 và #460 nháp, không sửa brief hoặc góp ý để vượt qua mốc. Không đụng main hay billing.

## 9. [#352](https://github.com/thomasMinh1995/firstframe-ai/issues/352) · Nhận diện động tác đã dừng và lời dẫn có đúng người nói

`fix/recognize-performed-stops-and-named-speakers` → dev · Dự kiến 365 dòng thêm và xóa · [Phiếu 9](pr-9-body.md)

Chấp nhận động tác nới tay rồi dừng hẳn khi cùng người đã kéo chính con trượt hai lần và khóa vẫn kẹt. Đối chiếu đúng người nói qua cử chỉ ngắn có chủ thể rõ. Kiểm sai người, sai vật, phủ định, đổi chủ thể, thừa hành động. Không thay văn bản người dùng. Không gọi lại chỉ vì diễn đạt khác.

Chạy `python -B -m pytest -q tests/test_closing_performance.py` trên nền trước sửa để xác nhận lỗi, sau đó kiểm các ca đối chứng và chạy lại toàn bộ kiểm thử.

## 10. [#297](https://github.com/thomasMinh1995/firstframe-ai/issues/297) · Ghép đóng góp của người con ngay trong việc hai người đang làm

`fix/keep-shared-actions-at-their-story-beat` → dev · Dự kiến 410 dòng thêm và xóa · [Phiếu 10](pr-10-body.md)

Giữ hành động có chứng cứ từ phản hồi thô trong đúng nhịp đã chốt, trước lần kéo thử hoặc trước khi đặt áo. Phân biệt hỗ trợ với kết quả. Đưa tín hiệu này tới dàn cảnh trong cùng cảnh. Khi thiếu căn cứ, không tự dựng hành động hoặc xoá âm thầm.

Chạy `python -B -m pytest -q tests/test_simultaneous_support.py` trên nền trước sửa để xác nhận lỗi, sau đó kiểm các ca đối chứng và chạy lại toàn bộ kiểm thử.

## 11. [#297](https://github.com/thomasMinh1995/firstframe-ai/issues/297) · Giữ nhịp diễn phù hợp bối cảnh và thoại có căn cứ trong phần thân

`fix/develop-performable-beats-without-anticipating-results` → dev · Dự kiến 435 dòng thêm và xóa · [Phiếu 11](pr-11-body.md)

Xem xét những câu thực hiện được đã bị loại, tránh cử chỉ lặp và nhận xét trước khi thấy kết quả. Phát triển phản ứng giữa hai nhân vật trong thời lượng cho phép, giữ câu kết cùng mốc cắt. Kiểm lặp, sai người, vật lạ và kết quả chưa xảy ra. Không thêm lượt Gemini để kéo dài.

Chạy `python -B -m pytest -q tests/test_scene_development_order.py` trên nền trước sửa để xác nhận lỗi, sau đó kiểm các ca đối chứng và chạy lại toàn bộ kiểm thử.

- Bước 9 · #352 · Nền `01b38bb94a3f5301b9ec5788137b9a948c9b06c6`. Đỏ 24/82 bài trên nền trước sửa, gồm API trả 422. Sau sửa đạt 82/82 và 321/321 bài liên quan. Backend đạt 3.504 bài, bỏ qua 1 bài lịch sử. Mobile 50/50.

- [PR #479](https://github.com/thomasMinh1995/firstframe-ai/pull/479) · #352 · Đã tự review, 4 kiểm tra CI đạt trên `16d2b37590ef800dd3bd7408cc9231a882886820`. Squash vào `dev` tại `a19433f9c5245daa220a2064d8db7f3d1cd62212`.

### Kiểm #356 trước bước 10

Trên `a19433f`, đạt 168/168 bài Critic. Phát lại BK-07 không gọi mô hình, nhãn cùng nội dung khớp cả hai lượt chính 7/7. Lượt mở rộng còn 3/4 nhãn vì `gate-question` bị coi là chưa rõ. Đối chiếu hai phản hồi Gemini ở `01b38bb` trên cùng dữ liệu, prompt, schema và phiên bản nguồn. Các thẻ khớp 6/6 cho mỗi phim. Chưa chắc cách xưng hô ở phim của Mai và trạng thái chưa đáp ở phim của Huy. Nhận xét được giữ dưới dạng thông tin, đề xuất buộc sửa đã bị bỏ. Cả hai bản nguồn không đổi. Kiểm tiếp trên nháp mới.

- Bước 10 · #297 · Nền `a19433f9c5245daa220a2064d8db7f3d1cd62212`. Đỏ 57/79 trên bản nền, sau sửa đạt 79/79 và 481/481 bài liên quan, gồm kiểm cả đường đi từ kế hoạch sang Critic và dàn cảnh. Backend đạt 3.583 bài, bỏ qua 1 bài lịch sử. Mobile 50/50.

- [PR #480](https://github.com/thomasMinh1995/firstframe-ai/pull/480) · #297 · Đã tự review, 4 kiểm tra CI đạt trên `2bbf68fec4f65509735645c0fa1b9c49ea37843c`. Squash vào `dev` tại `9fe55f2a8a2e7439e43b421bfaf15f6447279dff`.

- Bước 11 · #297 · Nền `9fe55f2a8a2e7439e43b421bfaf15f6447279dff`. Đỏ 44/81 trên bản nền, sau sửa đạt 81/81 và 923/923 bài liên quan, kể cả cảnh có câu hỏi cuối, trao đổi cần giữ và im lặng. Backend đạt 3.664 bài, bỏ qua 1 bài lịch sử. Mobile 50/50.

- [PR #481](https://github.com/thomasMinh1995/firstframe-ai/pull/481) · #297 · Đã tự review, 4 kiểm tra CI đạt trên `d0d55dedc1529a0af2f08ab42de9fbad55742877`. Squash vào `dev` tại `c301fd28c94e1864e9a6aaa6577cbb3bbfe07c28`.

## Kiểm lại sau #481

Nền `dev` tại `c301fd28c94e1864e9a6aaa6577cbb3bbfe07c28`. [Chiếc khóa kéo](https://jp.cloud.langfuse.com/project/cmxk4p6gn00caad0jc3nncjfe/traces?filter=traceId%3Bstring%3B%3Bcontains%3B56b67a4bd0664358ad5179b440de3813) có Story Plan 9/9. Hai ứng viên trượt kiểm dàn cảnh, lần hai có hai đầu khóa và ba lần kéo. Critic trích đúng 6/6 thẻ nhưng chính đề nghị cho thẻ chưa chắc bị đánh giá chưa chắc. [Chiếc cúc áo](https://jp.cloud.langfuse.com/project/cmxk4p6gn00caad0jc3nncjfe/traces?filter=traceId%3Bstring%3B%3Bcontains%3B826c66bbbeef78fa62e06e60433b9694) có Story Plan 8/9. Huy giữ mép áo sau khi mẹ đã đặt áo. Critic đã trả văn bản nhưng không ra cấu trúc hợp lệ. Nhật ký thiếu kết quả, bước dàn cảnh bị chặn cục bộ. Cả hai chưa có Writer hoặc PDF. Không có 503 hay 429. Không thử lại lời gọi chưa rõ.

Thứ tự 12 → 13 → 14, theo cùng điều kiện từ nhánh tới staging đã nêu. Chỉ mở nhánh tiếp theo từ bản squash đã xác minh. Sau bước 14, chạy lại hai dự án mới, đối chiếu từng nguồn, lượt gửi và bản chọn PDF, chấm v1 theo chín mốc, hai điểm dừng, chất lượng và thời lượng. Giữ Gemini không gắn billing và giữ riêng bằng chứng của mọi lượt.

## 12. [#352](https://github.com/thomasMinh1995/firstframe-ai/issues/352) · Tách số lần thao tác khỏi số vật trong dàn cảnh

`fix/anchor-repeated-attempts-to-the-same-object` → dev · Dự kiến 437 dòng thêm và xóa · [Phiếu 12](pr-12-body.md)

Từ yêu cầu đã chốt và phần mở, biểu diễn rõ hai lần thử trên cùng con trượt, tình trạng kẹt và thời điểm dừng trước khi gửi Gemini. Tách lần thử chung có chủ ý ở cảnh kế tiếp. Từ chối việc đổi hai lần kéo thành hai đầu khóa hoặc thử sai thao tác. Giữ nguyên cảnh đúng và không tự viết lại câu trả lời sai để cho qua. Không thêm lần gửi.

Chạy `python -B -m pytest -q tests/test_outline_attempt_anchors.py` trước và sau sửa. Kiểm thêm các phản ví dụ, phát lại dữ liệu đã lưu và chạy đủ các cổng chung.

## 13. [#356](https://github.com/thomasMinh1995/firstframe-ai/issues/356) · Giữ dẫn chứng hợp lệ và cách ly phản hồi Critic không dùng được

`fix/isolate-unusable-critic-feedback-in-gemini-drafts` → dev · Dự kiến 462 dòng thêm và xóa · [Phiếu 13](pr-13-body.md)

Tái hiện lời ép sửa khi chính thẻ đang chưa chắc. Chỉ giữ nhận xét đủ căn cứ sau khi kiểm lại toàn bộ lựa chọn. Phân biệt phản hồi Gemini đã trả xong nhưng sai cấu trúc ở Critic tùy chọn với lời gọi mất kết quả. Ghi nhận lỗi và ngân sách, không gửi lại hoặc nhận xét đạt, tiếp tục bước độc lập nếu đủ điều kiện. Vẫn dừng khi timeout, chưa rõ kết quả, từ chối an toàn, quá hạn mức hoặc bước bắt buộc lỗi. Kiểm cả sau khởi động lại.

Chạy `python -B -m pytest -q tests/test_completed_critic_failures.py` trước và sau sửa. Kiểm thêm các phản ví dụ, phát lại dữ liệu đã lưu và chạy đủ các cổng chung.

## 14. [#297](https://github.com/thomasMinh1995/firstframe-ai/issues/297) · Giữ hành động phối hợp trước khi đặt đồ và trước khi thử chung

`fix/keep-the-response-with-the-work-it-supports` → dev · Dự kiến 407 dòng thêm và xóa · [Phiếu 14](pr-14-body.md)

Tái hiện mất nhịp chuẩn bị khi con giữ vải để ba kéo và đặt hành động phối hợp sau khi mẹ đã đặt áo. Phân biệt đặt tay với đặt áo, việc thực sự diễn ra với mục đích. Giữ người, vật và thứ tự theo nguồn. Chặn suy diễn khi câu mơ hồ, từ chối hoặc ngược ý tác giả. Đối chiếu với dàn cảnh và Writer.

Chạy `python -B -m pytest -q tests/test_work_response_timing.py` trước và sau sửa. Kiểm thêm các phản ví dụ, phát lại dữ liệu đã lưu và chạy đủ các cổng chung.

- Bước 12 · #352 · Nền `c301fd28c94e1864e9a6aaa6577cbb3bbfe07c28`. Đỏ 30/45 trên bản nền, gồm 23 lỗi hành vi và 7 ca thiếu hàm đối chiếu. Sau sửa đạt 45/45 và 306/306 bài liên quan. Backend đạt 3.709 bài, bỏ qua 1 bài lịch sử. Mobile 50/50.

- [PR #482](https://github.com/thomasMinh1995/firstframe-ai/pull/482) · #352 · Đã tự review, 4 kiểm tra CI đạt trên `4a93a782f5b54a377610bbddbad06c20d6310340`. Squash vào `dev` tại `d2468d8f821be2b099c2a026a9c6524aa2170fa0`.

- Bước 13 · #356 · Nền `d2468d8f821be2b099c2a026a9c6524aa2170fa0`. Đỏ 12/57 trên bản nền. Sau sửa đạt 57/57 và 474/474 bài liên quan. Có kiểm SQLite sau gián đoạn, lỗi 429/503, giới hạn và lọc dữ liệu trên trace. Backend đạt 3.766 bài, bỏ qua 1 bài lịch sử. Mobile 50/50.

- [PR #483](https://github.com/thomasMinh1995/firstframe-ai/pull/483) · #356 · Đã tự review, 4 kiểm tra CI đạt trên `159bf186a04bc1edb0db3848fd67ec9b0e3a0fc8`. Squash vào `dev` tại `d082af6085610ba276a447d7b6cf9f97f3026e1a`.

- Bước 14 · #297 · Nền `d082af6085610ba276a447d7b6cf9f97f3026e1a`. Đỏ 66/79 trên nền cũ, sau sửa đạt 79/79 và 1.253/1.253 bài liên quan, gồm cả thời gian, lời thoại, điểm dừng và bàn giao trước Writer. Backend đạt 3.845 bài, bỏ qua 1 bài lịch sử. Mobile 50/50.

- [PR #484](https://github.com/thomasMinh1995/firstframe-ai/pull/484) · #297 · Đã tự review, 4 kiểm tra CI đạt trên `a774922d715e527afad2599e519c899251f53484`. Squash vào `dev` tại `cb58c290165a6db36123252a9fa9903ef0d31176`.

## Đối chiếu tại cb58c29 và kế hoạch sửa tiếp

Dùng tài khoản Google thường, mỗi ca một nháp mới, không góp ý hoặc trả lời thay tác giả. Khớp 6/6 bản ở cả hai ca. Khóa kéo 9/9, 37–78 giây. Cúc áo 8/9, 45–93 giây. Giữ 4/4 điểm cắt. Lần đầu lệch mốc v1 là Story Plan của Cúc áo, khi đặt việc phối hợp sau lúc đặt áo. Hai bộ có ba lượt thoại mỗi phim, chưa đủ thời lượng. Thời lượng ước theo hành động, cộng thoại đọc cục bộ. Chưa có buổi diễn thử.

- Tới PDF, Khóa kéo gửi 21 lần, 12 lỗi 503. Cúc áo gửi 13 lần, 5 lỗi 503. Đếm riêng 6 lượt dùng lại. Hai cảnh một không đổi sau phục hồi cảnh hai. Một từ ở lần sinh lại dàn cảnh Khóa kéo lẫn chữ Cyrillic, đi nguyên tới PDF.
- Critic lần lượt đúng nguồn 6/6 và 5/6. Hai đề nghị không được công bố. Thử ngoại tuyến với cùng đề nghị kể tiếp và chỉ thay nhãn tự đánh giá của mô hình cho thấy vẫn có thể lọt một góp ý. Không tính phản ví dụ này vào lượt staging.
- Rà tự động sau Writer đã gom 32 khối thành 4 yêu cầu. Hai yêu cầu cảnh hai bị từ chối, mới lưu 13 khối. Sau khi xuất PDF, chủ động rà riêng hai cảnh còn thiếu, khớp mã băm cảnh, đầu vào, prompt và schema. Thêm đúng hai lần gửi, lưu đủ 32 khối. Không đổi PDF. Mỗi trace ghi thêm hai sự kiện. Không coi lượt bổ sung là kết quả tự động. Trên cùng 30 khối cũ, rà đủ cần 4 thay cho 30 yêu cầu theo mô phỏng.

Thực hiện tiếp #352 → #356 → #297. Kiểm bản phát lại riêng rồi chạy mới cả hai ca sau khi triển khai. Giữ nguyên metric v1, giới hạn 24 lần mỗi nháp, trạng thái Gemini không billing, bản đối chứng cũ và hai PR báo cáo nháp.

## 15. [#352](https://github.com/thomasMinh1995/firstframe-ai/issues/352) · Không yêu cầu nhịp nối khi mọi cảnh đã khóa điểm cắt

`fix/omit-transitions-at-locked-scene-cuts` → dev · Dự kiến 208 dòng thêm và xóa · [Phiếu 15](pr-15-body.md)

Tái hiện lần sinh lại chỉ vì trường chuyển cảnh không được lưu. Khi tất cả ranh giới đã khóa và câu cuối cố định, yêu cầu Gemini chỉ sinh trường được dùng. Giữ kiểm trên hành động thật, người nói, cảnh đã đạt và chế độ chỉnh từng cảnh. Không sửa văn bản tác giả hoặc tự thay ký tự. Đo số lần gửi trên bản phát lại có kiểm soát.

Chạy `python -B -m pytest -q tests/test_direct_cut_generation.py` trước và sau sửa. Kiểm thêm các phản ví dụ, phát lại dữ liệu đã lưu và chạy đủ các cổng chung.

## 16. [#356](https://github.com/thomasMinh1995/firstframe-ai/issues/356) · Chặn đề xuất kể thêm sau câu kết dù Critic tự đánh giá là hợp lệ

`fix/check-critic-suggestions-against-the-final-cut` → dev · Dự kiến 245 dòng thêm và xóa · [Phiếu 16](pr-16-body.md)

Cố định một góp ý thêm diễn biến sau câu cuối. Đổi riêng nhãn tự chấm của Critic trong phép thử ngoại tuyến để tái hiện điểm yếu. Xác thực tại chỗ trước công bố. Không cản góp ý đặt chi tiết trước câu hỏi, bỏ phần thừa hoặc trường hợp tác giả mở. Giữ kiểm nguồn, BK-07 và không gọi thêm mô hình.

Chạy `python -B -m pytest -q tests/test_critic_final_cut.py` trước và sau sửa. Kiểm thêm các phản ví dụ, phát lại dữ liệu đã lưu và chạy đủ các cổng chung.

## 17. [#297](https://github.com/thomasMinh1995/firstframe-ai/issues/297) · Gắn hành động giữ liên tục vào lúc khâu và tránh lặp thao tác chuẩn bị

`fix/keep-continuous-support-through-the-stitch` → dev · Dự kiến 410 dòng thêm và xóa · [Phiếu 17](pr-17-body.md)

Tái hiện trường hợp giữ một phần áo rồi tiếp tục giữ gần vị trí đang khâu. Chỉ ghép khi cùng người, cùng vật và đúng hành động, không suy diễn khi có mâu thuẫn. Bảo toàn phần phối hợp tại bàn giao dàn cảnh, phân biệt xỏ chỉ với khâu và tránh lặp thao tác đã xong. Ưu tiên phản ứng có đối tượng thay vì các động từ cụt. Kiểm hai điểm cắt và độ dài từng cảnh.

Chạy `python -B -m pytest -q tests/test_continuous_support.py` trước và sau sửa. Kiểm thêm các phản ví dụ, phát lại dữ liệu đã lưu và chạy đủ các cổng chung.

- Bước 15 · #352 · Nền `cb58c290165a6db36123252a9fa9903ef0d31176`. Đỏ 6/13 trên nền dev. Sau sửa đạt 13/13 và 398/398 bài liên quan. Backend đạt 3.858 bài và bỏ qua 1 bài lịch sử. Mobile 50/50.

- [PR #485](https://github.com/thomasMinh1995/firstframe-ai/pull/485) · #352 · Đã tự review, 4 kiểm tra CI đạt trên `255f1f61a35343c5eb1d9da365e844f6884b0c0f`. Squash vào `dev` tại `2a52cd4e252ec7a79b5e451fef1940ed3e2276f4`.

- Bước 16 · #356 · Nền `2a52cd4e252ec7a79b5e451fef1940ed3e2276f4`. Đỏ 49/85 trên nền dev. Sau sửa đạt 85/85 và 448/448 bài liên quan. Backend đạt 3.943 bài, bỏ qua 1 bài lịch sử. Mobile 50/50.

- [PR #486](https://github.com/thomasMinh1995/firstframe-ai/pull/486) · #356 · Đã tự review, 4 kiểm tra CI đạt trên `71582a22e422e949bfd649b598b3597602543c9b`. Squash vào `dev` tại `605f435d14c5002acbcbfc59ac327cdfcfdb391d`.

- Bước 17 · #297 · Nền `605f435d14c5002acbcbfc59ac327cdfcfdb391d`. Đỏ 67/121 trên nền dev. Sau sửa đạt 121/121 và 1.387/1.387 bài liên quan. Backend đạt 4.064 bài, bỏ qua 1 bài lịch sử. Mobile 50/50.

- [PR #487](https://github.com/thomasMinh1995/firstframe-ai/pull/487) · #297 · Đã tự review, 4 kiểm tra CI đạt trên `460048ae4411858f91b8dc218a937fa532f5d179`. Squash vào `dev` tại `3d7b71ca2d02daa3497a565209dac048ea3f4eb5`.

## 18. [#297](https://github.com/thomasMinh1995/firstframe-ai/issues/297) · Ghép phần phối hợp theo đúng tên đạo cụ trước khi có kết quả

`fix/ground-support-in-the-named-object` → dev · Nền `9bc6e8897f8bcfc24688b6cce4c65cac0410e82b` · Dự kiến 355 dòng thêm và xóa · [Phiếu 18](pr-18-body.md)

Cố định hai phản hồi thật dưới dạng ví dụ đổi tên. Giữ trọn tên đồ vật nhiều tiếng khi nhận diện vật đã đặt và phần đang giữ. Nếu cùng người lớn kéo đúng khóa trong lần thử chung, ghép cử chỉ hỗ trợ trước kết quả. Khi có xung đột về người, vật, thời điểm hoặc ý tác giả thì chờ xác nhận. Giữ nguyên câu cuối, điểm cắt và giới hạn gọi Gemini.

Chạy `python -B -m pytest -q tests/test_support_object_phrases.py` trên nền cũ rồi trên bản sửa, cùng các cổng kiểm chung. Khi đỏ, việc giữ một phần của vật bị tách khỏi công việc hoặc được kể thêm sau kết quả. Khi xanh, đặt đúng một lần tại hành động chung và giữ nguyên các phần khác. Kiểm bàn giao sang dàn cảnh bằng cả câu khẳng định và câu cấm.

Sau bước 17, trace của hai nháp trên `3d7b71c` cho thấy phần giữa có thể ghép sai thời điểm dù đầu vào của mô hình vẫn đủ dữ kiện. Phát lại đúng hai đầu ra đã lưu, đối chiếu băm và so từng phần trước khi chạy mới. Ghi riêng lỗi 503, các lần khôi phục, điểm từng mốc và phần còn thiếu. #489 đã vào dev trong khi nghiệm thu nên kiểm độc lập bản triển khai trước mỗi lượt. Không ghép bằng chứng giữa hai phiên bản.

- Bước 18 · #297 · Nền `9bc6e8897f8bcfc24688b6cce4c65cac0410e82b`. Đỏ 55/88 trên nền dev. Sau sửa đạt 88/88 và 1.475/1.475 bài liên quan. Backend đạt 4.157 bài, bỏ qua 1 bài lịch sử. Mobile 50/50.
