# Streaming UI · Bật và kiểm chứng trên staging

Refs #820

Sau #819. Nhánh `feat/staging-streaming-ui` → `dev` tại `5b136d91cfbdd66c2a003d09ab25b0a09a668e56`. Cập nhật nền sau #813 lên `c1d6c1b5560b2628717cd9ee0b69775a99811b27` để kiểm lại logic nháp. Dự kiến 240 dòng. PR cấu hình và kiểm thử. Nghiệm thu trên staging sau squash.

- Chỉ truyền cờ từ Environment staging vào frontend lúc build và backend của cùng release. Mặc định tắt nếu thiếu biến. Giữ quyền, hạn mức và model, giới hạn preview ở Vertex gemini-3.5-flash-lite. Đo trong tab QA theo yêu cầu, không lưu hay gửi dữ liệu đo.
- Đỏ rồi xanh bằng `python -m unittest discover -s deploy/staging/tests -p test_streaming_ui.py` và `pnpm test`. Kiểm biến thiếu, tắt và bật, log không kèm văn bản hoặc mã định danh. Đối chiếu bộ staging, Docker smoke, pytest stream và Vertex, chuỗi frontend, mobile và SI với fixture.
- Sau review và CI đạt, squash theo quyền đã cấp. Kiểm SHA và HTTPS, xem riêng deploy, cleanup, rollback. Muốn tắt, đặt STAGING_STREAMING_UI=false trong staging và triển khai lại đúng SHA dev, giữ dữ liệu cũ để đối chiếu.
- Dùng dự án QA mới với Vải đầu mùa. Tối đa sáu thao tác AI, gồm một lượt nháp. Không tự thử lại, không đổi hạn mức hay production. Dừng nếu sai dự án, tự gửi lại, vượt hạn mức hoặc có nguy cơ áp dụng nhầm.
- Kiểm khối xem trước Viết & sửa và bản gốc, tiến độ Góp ý, Dừng, nháp có checkpoint, v2, thao tác đọc bằng bàn phím, phục hồi khi tải lại, mốc sự kiện đầu và thời gian đọc. Tách kết quả thật, giả lập, ca bị chặn. Mẫu đơn không kết luận p95 hay chất lượng model.
