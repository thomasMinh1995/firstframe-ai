# Giảm chặn nhầm và sửa đúng cảnh

Refs #725

Một PR `fix/verify-scene-repair-evidence` → `dev`, nền `e406f0622b61fe208633fade9bb49e7e4934816b`. Ước tính 300–400 dòng gồm cả kiểm thử và tài liệu.

1. Nhận biết thao tác mở đầu ở đúng chỗ, lần kéo có trạng ngữ và lời phân công sau cử chỉ. Giữ chặn khi sai người, sai vật, phủ định, chỉ nêu dự định hoặc chuyển vật trước lời đáp.
2. Đối chiếu người thực hiện từ mốc do tác giả đặt và câu hành động khi thiếu trường nhân vật. Trong một lần tự sửa, chỉ đủ các cảnh sai, giữ cảnh đã đạt. Phân biệt đặt sai chỗ với chưa đặt.
3. Trong hai cảnh liên tiếp, kiểm vị trí gắn lại cùng chi tiết dựa trên vị trí đã nêu. Không đoán vị trí khi chưa có căn cứ hay khi tác giả cho phép chuyển chỗ. Tăng phiên bản kiểm nháp, giữ khả năng đọc nháp cũ.

## Bằng chứng

Chạy các bài trong thân PR trên nền và bản sửa, sau đó toàn bộ backend với SQLite tạm, frontend và mobile 320/390 px. Không đổi prompt, model, số lần tự sửa hay thêm dịch vụ. Chỉ dùng ví dụ tự soạn, không dùng nội dung ca kín để chỉnh luật.

QA kiểm #704 đủ 44/44, phát lại #813 và #827. Mong giảm số cảnh đủ mốc bị chặn ở #827 từ 3 xuống tối đa 1, không tăng số cảnh trượt lọt. Dừng dùng phản hồi cũ ngay khi yêu cầu thay đổi. Review đúng diff và SHA, chỉ squash khi CI xanh. Giữ issue mở để theo dõi nghiệm thu.

Sau deploy Staging xanh và xác minh HTTPS, SHA, ảnh, worker, 16 prompt, 4+2 brief và Langfuse, QA chạy một lô sáu nháp. Gemini Developer gemini-3.5-flash-lite tắt billing, còn ít nhất 96 lượt miễn phí, tối đa 16 lượt/ca gồm retry, 180 giây/yêu cầu. Không chạy bù hoặc góp ý tay. Mục tiêu v1 liên tục 6/6, 58/58 mốc, 13/13 điểm dừng gồm 5 kín, 6 PDF đúng bản 120–180 giây, thoại không lặp, khớp 100% lượt gửi. Báo v1.1 riêng.
