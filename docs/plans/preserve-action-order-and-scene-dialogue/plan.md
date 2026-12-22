# Kiểm đúng người, thứ tự và thoại trước khi in

- Loại `fix`, [#725](https://github.com/thomasMinh1995/firstframe-ai/issues/725), liên quan #330, #297 và #353. Tiếp nối [đợt kiểm Writer](../writer-opening-and-duration/plan.md).
- Một [PR độc lập](pr-1-body.md) từ `fix/preserve-action-order-and-scene-dialogue` vào `dev`. Nền ban đầu `16a1025ab8a23dd08cddce15ea1169c9f637dde6`. Dự toán ban đầu 310–450 dòng thêm và xóa, trần 499 gồm cả test và tài liệu.
- Phạm vi từ Story Plan tới ghép cảnh ngắn. Giữ nguyên mô hình, số lần tự sửa, metric v1 và thời lượng tác giả chọn.

## Thứ tự thực hiện

1. Xác minh đúng người trao và người thao tác kể cả khi có từ bổ nghĩa. Chặn sai người, mơ hồ, ý định, phát sớm hay lặp. Chỉ báo lỗi ở cảnh vi phạm.
2. Đối chiếu trình tự từ brief. Lời xin phải đi trước bước chuẩn bị đã nêu. Giữ tín hiệu tay yêu cầu dừng sau lượt diễn, chặn đề xuất thay bằng nhịp bắt đầu hoặc chạm màn hình và thao tác đặt trước khi buông. Giữ điểm cắt, giữ các cảnh đạt khi tự sửa.
3. Tách lời trực tiếp đã có trong hành động, giữ đúng cử chỉ và người nói. Tránh tạo thêm một lượt trao đáp khi ghép. Bảo toàn lời gián tiếp và câu kết đã khóa.
4. Nghiệm thu riêng sáu brief qua API trên VM staging với SQLite tạm, Gemini Developer không gắn billing và Langfuse. Sinh mới tất cả, không góp ý tay. Tách bản thô, sau sửa, Writer và PDF, ghi bước lệch đầu, thứ tự, điểm dừng và giây mỗi cảnh. Chỉ chấm mốc có bằng chứng theo [metric v1](../../evaluations/screenplay-quality-rubric-v1/README.md). Giữ hai ca kiểm cuối và kết quả từng ca ngoài Git.

## Kiểm chứng

- Chạy `cd backend && python -B -m pytest -q tests/test_action_order_and_scene_dialogue.py` trước và sau sửa trên cùng fixture độc lập. Đỏ khi bỏ sót người bấm, cho qua chuỗi đảo hoặc lặp lời. Xanh khi phân biệt đủ ca đúng và phản ví dụ.
- Kiểm toàn bộ pytest và hai khổ Workspace 320, 390 px với fixture QA. Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- Đối chiếu diff, số dòng, review và CI đúng SHA. Sau khi chốt ứng viên, kiểm billing trước và sau, khớp SHA, mã nháp, trace, bản được chọn và PDF. Báo tách lỗi dịch vụ với lỗi nội dung.

- Trong lúc kiểm, `dev` nhận #722, #723 và #724. Đã kiểm lại trên `9610f9e90eac6fb0dca5943b339acf7c62280005`, gồm cách Writer báo lỗi của #723. Các tệp sửa không giao nhau. `main` vẫn ở `180612ad27`.
- Cùng 59 phép thử trên hai nền khi chưa sửa có 32 trượt và 27 đạt. Với bản sửa, 59/59 đạt. Trong bài kiểm qua API, lần tự sửa từng giữ cảnh 1 và 2. Sau sửa, cảnh 1 được làm lại, còn cảnh 2 và 3 được giữ nguyên ngay cả khi mô hình trả về thay đổi ngoài phạm vi.

## Nghiệm thu và điều chỉnh [PR #729](https://github.com/thomasMinh1995/firstframe-ai/pull/729)

- CI của `51f500f` đạt [backend, frontend, browser](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/51088474829) và [mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/51088474827). Lượt kiểm riêng trên VM có 2/6 PDF, 17/18 mốc đọc được, 4/4 điểm cắt đọc được và 39/39 lần gọi khớp Langfuse. Billing tắt.
- Giữ hành động góp tay khi diễn đạt gộp, nhận xác nhận nhịp đếm và yêu cầu hạ vật trước khi cùng buông. Đối chiếu tên của người nhận với nguồn. Kiểm đỏ 7/17 lỗi và một lỗi đổi tên khi có danh sách vai. Sau sửa, 617 test liên quan đạt.
- [CI chính](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/51092076800) và [mobile](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/51092076781) ở `daf9790` đều đạt. Khi đọc lại, một động tác chạm màn hình trong Story Plan làm mất mục đích của tín hiệu dừng.
- Kiểm thêm trên `4631aa3` và `daf9790` với `python -B -m pytest -q tests/test_action_order_and_scene_dialogue.py -k "joint_lift or authors_signal"`. Khi nêu tên cả hai người vẫn phải đặt sau nhấc. Chấp nhận lược tên vật trong cùng một động tác. Chặn đặt nhầm vật hoặc chỉ định đặt.
- Trên hai nền, lần lượt 5 và 4 bài bổ sung trượt. Sau sửa, năm trường hợp đều đạt, 547 bài liên quan đạt. Phát lại đề xuất đã lưu xác nhận đúng một tín hiệu giữa lượt diễn và thao tác dừng.
- Chạy lại sáu ca ở SHA cuối, giữ riêng từng lượt và trạng thái chưa xác minh. Ghi kết quả, SHA và CI vào mô tả PR. Dự toán cập nhật 490–499 dòng.
