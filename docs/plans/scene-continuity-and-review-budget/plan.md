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
