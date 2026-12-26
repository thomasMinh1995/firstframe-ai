# Kiểm hành động ở mốc cảnh

Refs #725
Refs #800

Một PR `fix/check-actions-at-scene-boundaries` → `dev`, nền `b99edb2dfe62fb366508733586d455e29eee87ea`. Dự kiến 300–430 dòng kể cả kiểm thử và tài liệu.

1. Dùng lại các nhịp đã tách của câu ghép và dẫn chứng nguyên văn. Tái hiện bằng ví dụ độc lập. Đối chiếu đúng người, vật, đích và hành động cuối khi cầm rồi đặt cùng câu. Bác nhầm vật, đặt lặp, câu hỏi và hành động sau mốc.
2. Tách lời nhờ có người nghe khỏi lần nhấc thật. Giữ yêu cầu đồng ý trước khi nhấc và kiểm việc hạ vật. Tăng phiên bản kiểm, nháp cũ đọc được nhưng không tiếp tục bằng quy tắc mới.
3. Phản hồi sửa chỉ đúng câu đặt sai mặt đỡ hoặc thiếu đặt. Giữ chặn khi chỉ di chuyển về phía người nhận.
4. Đối chiếu đầu cảnh với cảnh trước về người, vật, hướng, vị trí và thứ tự, kể cả chuyển từ cạnh sang trên cùng vật. Dừng đối chiếu trạng thái cũ khi đã có hành động mới. QA kiểm riêng điều kiện vào cảnh A. Chỉ tách PR khác khi có lỗi bàn giao độc lập tái hiện được hoặc vượt 499 dòng. Không dùng nội dung kín để sửa.

## Kiểm chứng

Chạy các bài trong thân PR trước và sau sửa, toàn bộ backend với SQLite tạm, frontend và mobile. Phát lại cùng văn bản so với #813, kỳ vọng tối đa 2/9 cảnh đủ mốc bị chặn, không thêm cảnh sai lọt. Giữ hai phát hiện ở bước 05 và 44/44 đối chứng #704. Review và CI trên đúng head trước khi squash.

Sau khi Staging và HTTPS xanh, QA xác nhận SHA, ảnh, worker, prompt, 4+2 brief, billing tắt và còn ít nhất 96 lượt miễn phí. Một lô 6 nháp Gemini Developer gemini-3.5-flash-lite, tối đa 16 lượt/ca gồm retry, 180 giây/yêu cầu. Giữ một lần tự sửa, không góp ý tay hoặc chạy bù.

Chấm v1 từ brief tới PDF, đối chiếu #813, ghi v1.1 riêng. Đích 6/6, 58/58 mốc, 13/13 điểm dừng, 5/5 điểm dừng kín, 6 PDF đúng bản, 120–180 giây, không lặp thoại, khớp toàn bộ Langfuse. Tách phần chưa quan sát và phát lại cùng văn bản trước khi kết luận tác động.
