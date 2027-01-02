# Liền mạch và thời lượng phim ngắn

**#1015 · `6e60e478`** · [Staging đạt](https://github.com/thomasMinh1995/firstframe-ai/actions/runs/53148190386). Kiểm [hành vi trên từng SHA](../verify-story-to-pdf-p0/next-p0.md#g0-behavior-v7) và giữ [hai lượt T3](../muc-adaptive-guidance/plan.md#g8-t3-scroll) riêng. Đối chiếu [nháp #1015 ↔ #1014](../verify-story-to-pdf-p0/next-p0.md#g0-v7-cross-sha) khi đổi chỉ dẫn Story Plan.

Refs #979

Một PR fix/scene-continuity-and-duration vào dev từ e59dc39dacd8a79d1a29798088a08bfd71d1c106. Dự kiến 360 dòng.
Giữ thao tác đặt trước buông khi tên vật dài hơn. Kiểm chữ hỏng trước khi giữ cảnh. Tách hướng và bước thử trong lần sửa duy nhất. Critic phải có căn cứ, không tự sửa câu đã khóa. Chỉ tính thời lượng từ bản viết thực sự giữ lại.
Kiểm đỏ rồi xanh bằng python -m pytest -q backend/tests/test_scene_continuity_duration.py. Dùng ví dụ công khai độc lập. Kiểm hồi quy nháp, dàn cảnh, Critic, Writer, frontend và mobile. Dừng và hoàn tác qua PR nếu đổi hành động, tăng lượt hay bỏ qua kiểm nguồn.
G0 sau squash, xác minh SHA và quota, sáu ca v1/v1.1 theo next-p0 mục 4, 16 lượt mỗi ca, tối đa 96 miễn phí. Không chạy bù. Giữ mở nếu chưa đủ bằng chứng.

## Đối chiếu G0

Sau #1003 (36/2/5, Writer v55) và #1012 (36/2/6, Writer v56), bản này dùng 36/2/7 và screenplay-scene-v57-performance-range. Kiểm nháp hai chiều qua từng phiên bản. Chỉ chạy khi SHA, image, cấu hình và hai cờ tắt khớp. Giữ riêng kết quả từng bản theo [mục 4](../verify-story-to-pdf-p0/next-p0.md#g0-batch).
