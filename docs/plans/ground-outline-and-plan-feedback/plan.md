# Kiểm chứng góp ý bằng nguồn của tác giả

PR 1, nhánh `fix/ground-outline-and-plan-feedback` vào `dev`, nền `9d68fe56f0a7d8b81e5a5becda89a1f93c6b3e0b`. Dự toán 220 dòng, gồm kiểm thử và tài liệu. Phụ thuộc bộ kiểm hiện có trên dev.

Refs #353
Refs #356
Refs #801

1. Dùng phản hồi lưu của ca phát triển và ca tổng hợp. Trước sửa chạy từ backend `python -m pytest -q tests/test_review_source_boundaries.py`. RED khi người cùng kéo bị yêu cầu viết lại và khi nhận xét nhầm nguồn bị loại toàn bộ.
2. Chỉ loại phản đối đòi một người kéo khi nguồn và hành động cùng chứng minh sự phối hợp đúng cảnh. Chỉ giữ dạng cần làm rõ nếu có lời thoại thực và một phần cách xưng hô từ ràng buộc. Không xuất bản khẳng định sai, lời khuyên hay trích dẫn tự tạo.
3. GREEN với cùng lệnh, phát lại hai phản hồi và kiểm đối chứng sai người, sai nguồn, trích dẫn bịa. Kiểm các suite review, cảnh, tiếp tục bản thảo, frontend và mobile 320/390 với SQLite tạm. Giữ nguyên retry, hạn mức, prompt, model và dữ liệu. Không gọi dịch vụ AI.
4. Dừng nếu bỏ lọt lỗi thật, thay đổi bằng chứng gốc hoặc thêm lượt gọi. Khôi phục qua PR đảo thay đổi, kiểm lại ca đối chứng và khả năng đọc bản cũ. Chưa đóng issue. Sau tích hợp cần khóa lại SHA, chạy thử bộ sáu ca ngoại tuyến và báo trước khi nghiệm thu #353 trên staging. Không bật billing.

Trên nền đã ghi, hai ca chính đỏ do SceneCountConflict sau lần viết lại và invalid_quote khi xuất bản. Sau sửa, cả 16 ca đạt, gồm yêu cầu đích danh một người và giữ nguyên nhận xét có dẫn chứng. Phát lại nội bộ ca phát triển qua suggest_scenes dùng 2 thay vì 4 phản hồi lưu. Story Plan trả một điểm cần làm rõ, không khuyên sửa. Đây là kiểm thử xác định, chưa đo mức giảm số lượt gọi thực tế.

Tăng author_scene_policy từ 31 lên 32 theo quy ước của bộ kiểm cảnh. Bản cũ vẫn đọc được, tiếp tục với cấu hình khác bị chặn trước khi gửi. Không thay đổi mã retry hay số lần thử.
