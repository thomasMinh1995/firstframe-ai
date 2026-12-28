# Sau #849 · Giữ bằng chứng và kiểm trước Writer

PR 1 · Refs #353, Refs #725 · `fix/preserve-staging-evidence-and-scene-cuts` → `dev` từ `e5943ac779d9fc96d3b6d5fbf75a106a343ad136`.
Dự toán 350–485 dòng. [Mốc so sánh #849](https://github.com/thomasMinh1995/firstframe-ai/pull/849) có 42 lượt gọi, hai sự kiện PDF và một tệp xác minh được. A/B chưa có bản áp dụng.

## Thứ tự và tiêu chí

1. Tách gửi khỏi nhận trong bộ chạy QA. Ghi gói riêng ngoài thư mục tạm, nhận lại theo ID và checksum sau ngắt SSH. Không tạo nháp khác, không lưu khóa, không phát lại yêu cầu chưa rõ kết quả. Thử ngắt kết nối với dữ liệu giả.
2. Xác minh dấu hiệu được nhìn thấy trong cùng mệnh đề khi chủ sở hữu đứng sau. Kiểm cả sai người, sai vật, giả định và đảo thứ tự. Dùng tình huống tự soạn, không lấy nội dung A/B làm fixture.
3. Kiểm chuyển động tới đích có thao tác hoàn thành trước điểm buông. Không suy việc đặt từ trạng thái hoặc lời thoại. Giữ đúng người, vật, đích và cảnh.
4. Khi thử lại vẫn có lần dừng sớm, chỉ bỏ nhịp trùng tách biệt nếu chuỗi thao tác còn nguyên, mốc cuối vẫn đúng. Kiểm lại bằng bộ kiểm hiện có, không xóa hành động hợp lệ hoặc tự cho qua.
5. Phân biệt phản hồi sinh dàn cảnh bị cắt vì MAX_TOKENS với mất kết nối. Giữ dấu vết lần gọi, không áp dụng JSON dở, không tăng hạn mức. Kiểm tình huống lặp và dữ liệu không chắc chắn.

## Kiểm và nghiệm thu

- Mỗi phần thêm kiểm thử trên nền trước khi sửa, chạy cùng kiểm thử sau sửa. Dùng SQLite tạm và tắt dotenv. Chạy `python -m pytest -q tests/test_staging_qa_pack.py tests/test_scene_boundary_regressions.py tests/test_gemini_outline_limit.py` và các suite bị ảnh hưởng, Ruff, rồi phát lại bằng chứng đã lưu. Đo AI không có kỳ vọng xanh giả định.
- Frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` cùng bộ duyệt màn hình 320/390. Soát diff dưới 500 dòng, kiểm issue, review và CI trên head đã khóa. Không merge.
- Staging dùng bản sao cách ly của ảnh đã kiểm, đối chiếu mã ứng dụng và 16 prompt với ứng viên. Một lượt sáu dự án mới theo v1, không góp ý tay, không dùng hai ca độc lập #367. Gemini Developer Flash-Lite, billing tắt, còn ít nhất 96 lượt miễn phí. Tối đa 6 × 16 yêu cầu, 180 giây và 4.096 token đầu ra mỗi yêu cầu. Dự kiến 150–300 nghìn token tổng và 10–30 phút, chưa có số đo USD.
- Đối soát 12 trace, quota, từng yêu cầu và phản hồi, checkpoint, bản chọn và PDF. Giữ ca bị chặn trong mẫu số. Tách trạng thái kỹ thuật, liền mạch, chất lượng và thời lượng. B cần 2/2 mốc trên từng bản áp dụng, Writer và PDF. A/B cần 5/5 từng tầng cùng thứ tự và trạng thái nối, toàn lô cần 6/6 PDF đúng bản. Chỉ chia sẻ tổng hợp đã lọc.

## Đồng bộ sau khi khóa mã đo

Lượt staging duy nhất giữ mã `38894533` trên ảnh `56ea7992`. Web được cập nhật trong lúc chạy. Giữ nguyên ảnh gốc và mã thử cho các ca sau. Không nạp thay đổi từ web vào nháp đo.

#850 đã dùng policy 19 trên dev. Sau khi đồng bộ #850 và #851 vào nhánh này, dùng policy 20 để chặn nối nháp 19. Kiểm đỏ và xanh bằng `python -m pytest -q tests/test_author_action_sequence.py -k 19`, chạy lại bộ hồi quy, so kết quả kiểm trên cùng dàn đã lưu. Không dùng điểm staging của mã trước đồng bộ để xác nhận bản tích hợp đã chạy mới.

Trong phạm vi bước 3, kiểm thêm động từ ghép, tình huống có hành động đặt nhưng thiếu đích rõ ràng, và hai đích trống đánh số ngoài vật nguồn. Kiểm đỏ và xanh bằng `python -m pytest -q tests/test_scene_boundary_regressions.py`. Phát lại bản 03 đã lưu để xác nhận không gán nhầm lỗi thiếu người và không cho qua sai số lượng.
