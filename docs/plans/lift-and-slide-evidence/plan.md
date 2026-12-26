# Kiểm lại việc nhấc và chuyển vật trước điểm dừng

[Issue #725](https://github.com/thomasMinh1995/firstframe-ai/issues/725) · [Kế hoạch chung](../family-scene-evidence/plan.md) · [Thân PR](pr-1-body.md)

## Phạm vi và thứ tự

Một PR độc lập `fix/track-lifts-and-authored-slides` → `dev`, Refs #725, dự toán 310 dòng gồm tài liệu, mã và kiểm thử. Nền kiểm ban đầu `1f8e9eb4e77765ea9627d8f3f9ff4aca301585a1`. Tích hợp sau 08 theo phân công. Bỏ qua lượt sinh 06 do thiếu hạn mức miễn phí theo quyết định của người dùng. Không dùng kết quả ở bước sau thay cho 06. Có thể mở PR và kiểm CI trên nền 08 trong khi chờ QA. Chỉ squash sau khi QA đã khóa lượt đo 08. Chạy riêng sáu ca cho bản vá trên SHA sau squash. Bước 08 tại `d4e48dee6292357a5d5ef501b4006e03107a2475`. Nền tích hợp `5b136d91cfbdd66c2a003d09ab25b0a09a668e56` sau #797, #816, #817 và #819. Giữ nguyên thay đổi của dev, kiểm lại trạng thái nháp khi tiếp tục. Kiểm lại trên nền này và ghi SHA thực tế khi đo. Giữ riêng SHA và số liệu cho từng đợt.

Bản thử nhận ra lần nhấc thiếu tên mặt đỡ nhưng chưa bắt được cách tả vật đang trên mặt đỡ ở lần đầu. Phát lại dàn đã chọn ở ca công khai 03 cho thấy hai cảnh lọt kiểm ở bản sau bước 05. Kiểm lại trực tiếp từng cảnh để việc chặn ở cảnh đầu không che lỗi ở cảnh sau.

- Trước điểm đặt cạnh vật khác, theo dõi các lần nhấc cùng vật bởi người duy nhất. Lần nhấc mới cần có lần đặt lại ở giữa. Phân biệt nhấc vật khác, nâng cao hơn và chỉ hạ một phần. Giữ phép kiểm vị trí khi biết rõ cả hai mặt đỡ.
- Chỉ áp dụng kiểm tra bổ sung cho động tác đẩy hoặc kéo nếu nguồn xác nhận việc chuyển vật, đúng người, cảnh, vật và người nhận. Trượt tới đúng vị trí có thể hoàn tất mà không rời mặt đỡ. Hướng đi, ý định và trạng thái được nhắc ở mốc cuối chưa chứng minh đến đích. Xét lại trên các khối hành động của Writer.
- Khi sửa, trích dẫn câu nhấc lặp thay vì câu cuối. Nếu cùng cảnh vừa thiếu đích đến vừa vượt số vật trong nguồn, giữ cả hai lỗi trong cùng yêu cầu sửa. Kiểm đúng số lượng, vật và cảnh.
- Tăng `author_scene_policy` từ 8 lên 9. Giữ nháp cũ đọc được, từ chối tiếp tục với cấu hình khác và xác nhận không phát sinh lượt gọi.
- Giữ nguyên brief, phiếu, lời thoại, model và số lượt tự sửa. Không dùng dữ liệu riêng A/B để viết kiểm thử hoặc quy tắc. Không triển khai thay đổi cho các issue 06–08 trong PR này.

## Kiểm chứng

1. Checkout sạch, SQLite tạm, tắt dotenv. Từ backend chạy `python -m pytest -q tests/test_motion_at_cut.py tests/test_placement_before_release.py tests/test_preparation_at_cut.py tests/test_author_action_sequence.py::test_incompatible_planning_checkpoint_remains_readable_without_any_new_call --tb=short` trên nền chỉ thêm test. Mong đợi đỏ vì bỏ lọt nhấc lại và thiếu hành động tới đích. Áp dụng mã và chạy lại cùng lệnh, sau đó chạy `python -m pytest -q -rs` gồm cả `test_action_order_and_scene_dialogue.py` và `test_outline_action_sequence.py`. Đối chiếu 12 mẫu đúng và 32 mẫu sai của #704, hai lượt 25–26 và hai cảnh công khai ở lượt 05.
2. Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`, sau đó `npm run test:browser:screenplay-mobile` với fixture riêng ở 320/390 px. Review toàn bộ diff. Chỉ squash sau khi kiểm lại SHA và toàn bộ CI.
3. Sau khi xác nhận HTTPS và ảnh Staging đúng SHA, một bên duy nhất chạy sáu nháp mới theo [metric v1](../../evaluations/screenplay-quality-rubric-v1/README.md). Dùng Gemini Developer không gắn billing, trần 16 lần gửi mỗi ca, đủ 96 lượt trước khi bắt đầu. Ước tính 150 nghìn token và 15–35 phút. Dừng nếu lệch SHA, trùng lô, thiếu quota hoặc lỗi dịch vụ lặp lại. Chỉ phục hồi trên chính nháp đã gửi.
4. Mục tiêu là 6 PDF khớp bản chọn, 58/58 mốc và 13/13 điểm dừng theo từng tầng, không lặp thoại, 120–180 giây, 100% lượt gửi khớp Langfuse. Ghi tách điểm v1.1, chỗ lệch đầu tiên, phần chưa xác minh và thời lượng ước tính. Chưa đóng issue khi thiếu bằng chứng.
