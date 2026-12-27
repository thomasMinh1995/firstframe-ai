# Sau #849 · Giữ bằng chứng và kiểm trước Writer

PR 1 · Refs #353, Refs #725 · `fix/preserve-staging-evidence-and-scene-cuts` → `dev` từ `56ea79928edb503fd8f02701725c88719b6ac27f`.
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
