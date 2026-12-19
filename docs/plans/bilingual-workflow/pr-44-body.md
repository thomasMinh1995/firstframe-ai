# Đánh giá mô hình và quyết định phát hành

Closes #596

Giai đoạn 2 · [Công việc 44](giai-doan-2.md) · `docs/bilingual-release-evidence` → `dev` · nền thực hiện `52d316a70b41a09654e6beef15ede4ef76e8d90e` · sau PR 28–43 · dự toán 405 dòng.

Đối chiếu B0 với cùng mẫu sau thay đổi. Lập báo cáo từng hướng, từng mô hình và lý do thất bại. Thử quay lui trên bản sao dữ liệu. Cập nhật hướng dẫn về hai lựa chọn, giới hạn dịch và kết quả được phép công bố. Phạm vi chính gồm báo cáo trong docs/evaluations, README.md, DESIGN.md, docs/workflow.md và hướng dẫn phát hành.

- Đối chiếu tài liệu — Kiểm liên kết, tổng số ca, SHA bằng chứng, báo cáo G1/G2 và biên bản thử quay lui. Không đưa bản ghi thô vào PR.
- RED/GREEN không áp dụng. Điều kiện đạt — Ghi rõ đạt hoặc chưa đạt theo từng cấu hình. Mô hình chưa đạt không được công bố đã hỗ trợ. Giữ dữ liệu và bản xuất đã chọn khi tắt tính năng.
- [x] RED/GREEN không áp dụng cho tài liệu. Đối chiếu 8 tệp và 127 liên kết nội bộ, kiểm độc lập mã băm, bảng điểm, độ trễ và 1.012 lần gọi Ollama cục bộ. Đủ 96 lượt cùng 2 chẩn đoán. G2 và lần xác nhận trên `6a77b56` đều đạt 0/32, giữ cờ thử nghiệm AI tắt. Đánh dấu 8 lần chọn nhầm lời khoá trong 63 yêu cầu sửa, tách riêng ở báo cáo và lập #627. Không đổi mẫu hoặc ngưỡng. Phát lại ngoại tuyến, kiểm 59 ca tương thích và thử tắt cờ, sửa tay, khôi phục, tải PDF trên hai bản sao SQLite. Chỉ xác minh staging khi chưa đăng nhập. Nền `52d316a` giữ nguyên backend, bộ mẫu và prompt của bản đã đo. Kiểm lại giao diện với nền này.
- [x] Đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` trong worktree cách ly, không nạp .env. Chrome kiểm tra bộ chọn bằng bàn phím ở 320, 390, 1440 px. `pnpm test:browser:screenplay-mobile` qua với SQLite tạm và provider giả, đổi cổng thử thành 3267/8267. Kiểm thêm writing-language.browser.cjs. Tổng +391 / −19. Xem SHA và kiểm tra CI tại PR.
