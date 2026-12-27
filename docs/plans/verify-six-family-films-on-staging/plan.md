# Bước 13 · Kiểm lại sáu phim gia đình sau #845

PR 1 · Refs #353 · `docs/verify-six-family-films-on-staging` → `dev` · nền `5f39446bd98ddd118fa35c834b6e3f57be4309e0` · dự toán 100–260 dòng.
Chỉ bổ sung báo cáo đã lọc. Giữ #385 ở dạng nháp. Bước này không mở hai phong bì của #367, không dùng bản dài của #409.

## Cách thực hiện

1. Lấy [lượt 01 trên a9b0148](https://github.com/thomasMinh1995/firstframe-ai/blob/e4f2497a3c906efe5be869f22410d71e06185bb3/docs/evaluations/staging-family-films-2026-12-13.md#kết-quả-trước-khi-sửa-p0) làm mốc so sánh. Kiểm hai checksum v1, 4+2 brief, 58 mốc và 13 cảnh. A/B từng được dùng trong phát triển nên chỉ tính hồi quy.
2. Đối chiếu GitHub, HTTPS, SHA, nhãn và mã ảnh VM, mã ứng dụng, worker, prompt và Langfuse. Dùng bản sao cách ly của ảnh staging, SQLite tạm. Chỉ truyền bốn trường đầu vào. Chạy khô đủ sáu và xác nhận 0 lượt gửi.
3. Trước khi sinh, xác nhận Gemini Developer không gắn billing và Flash-Lite còn ít nhất 96 lượt miễn phí. Giới hạn 16 lượt mỗi dự án, 180 giây mỗi yêu cầu, tối đa 4.096 token đầu ra. Giữ nguyên prompt và cấu hình ứng dụng.
4. Chạy tuần tự sáu dự án mới trên cùng SHA. Sinh mới Story Plan và dàn cảnh, giữ mọi lần tự sửa. Không góp ý tay. Chỉ tiếp tục cùng nháp khi cần bỏ qua câu làm rõ hoặc gặp lỗi tạm thời trong giới hạn. Không sinh bù ca trượt. Giữ mọi lần thử và dừng nếu không xác định được yêu cầu đã gửi.
5. Đối soát từng trace, yêu cầu, phản hồi, token, lỗi, bản chọn và PDF. Đối chiếu từng mốc của bản thô, bản áp dụng, Writer và bản in. Tách 2/2 điểm dừng B khỏi đúng hành động, thứ tự và trạng thái nối. Kiểm dấu vết xác minh đại từ khi có.
6. Chấm v1 và đối chiếu v1.1 trên cùng đầu ra. Dẫn chứng mở, thân, kết, thoại và nhịp. Tách ước lượng khỏi thời lượng diễn thử. Kiểm lại bộ đếm, billing, đối chiếu và dọn đúng gói QA đã lưu. Giữ hồ sơ và mã truy vết chi tiết ngoài Git.

## Điều kiện nghiệm thu và kiểm tra

- Cần 6/6 PDF khớp bản chọn, A/B đạt 5/5 mốc tại từng tầng áp dụng, Writer và PDF, đúng thứ tự và trạng thái nối. Tách kết luận kỹ thuật, liền mạch và chất lượng. Ghi rõ bước lệch đầu tiên, mục chưa đủ bằng chứng và giới hạn so sánh.
- Đỏ/xanh không áp dụng cho báo cáo đo lại. Dùng dữ liệu thật của lượt 01, giữ nguyên mã sản phẩm và thang điểm. Chạy trong bản sao riêng, tắt dotenv.
- Backend chạy `python -m pytest -q tests/test_metric_v1*.py tests/test_golden_run_evidence*.py tests/test_workflow_trace.py tests/test_stage_models.py tests/test_object_reference.py tests/test_scene_dialogue_timing.py` và kiểm bằng chứng với `scripts.golden_run_evidence`, `scripts.metric_v1`.
- Frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm diff với nền, giới hạn 499 dòng, soát nội dung riêng tư, liên kết issue và CI. Không merge PR báo cáo trong bước này.
