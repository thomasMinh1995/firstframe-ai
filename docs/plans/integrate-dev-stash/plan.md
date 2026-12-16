# Tích hợp chọn lọc thay đổi cục bộ ngày 16/12/2026

Issue #488. Một PR từ `fix/integrate-dev-stash` vào `dev` trên mốc `3d7b71ca2d02daa3497a565209dac048ea3f4eb5`. Đối chiếu 148 tệp với bản gốc `6c181d3` để chỉ lấy phần còn thiếu. Kiểm từng nhóm độc lập trước khi chạy toàn bộ test và CI.

| Phần | Mục tiêu và kiểm chứng | Dự toán thêm + xóa |
|---|---|---:|
| Backend | Thử prompt riêng theo lần tạo service, giữ bộ lọc trace, kiểm truy vấn SQLite theo chủ sở hữu. Dùng pytest với provider giả và SQLite tạm. | 140 |
| Frontend | Tải JSONL qua phiên hiện hành, đọc nháp đã lưu, chuyển đến logline và giữ bản đọc nếu lưu lỗi. Dùng giao diện và nhãn hiện tại theo DESIGN.md, kiểm Node, bàn phím và trình duyệt ở 320, 390 px và desktop. | 240 |
| Tài liệu | Tách kế hoạch dài hạn và kinh nghiệm bảo trì khỏi trạng thái triển khai hiện hành. Kiểm liên kết và đủ 28 bước. | 110 |

Kiểm trên bản xuất Git độc lập không có tệp cấu hình môi trường thực. Dùng nội dung và provider giả của các fixture FirstFrame. Giữ các điều kiện về quyền truy cập, xác thực Google, bảo vệ bản nháp, bộ lọc trace và thiết kế mới. Chạy lại typecheck, lint, test, build và kiểm diff. Không thay đổi thư viện, workflow CI hay dữ liệu đã lưu.

## Đối chiếu trên máy và [PR #489](https://github.com/thomasMinh1995/firstframe-ai/pull/489)

- Mốc kiểm đầu tiên `605f435`. Trên mã gốc, 5 ca pytest trượt do thiếu tùy chọn prompt, hàm trace và chỉ mục theo chủ dự án. Ba bộ Node phát hiện thiếu tải JSONL, nhãn làm rõ và lối đọc nháp. Chrome xác nhận thiếu lối tới logline và mất bản xem trước sau lỗi lưu.
- Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build` với gói cài theo package-lock. Đạt cả bốn bước và 40 bộ kiểm. Tại 320, 390 và 1280 px, Tab từ nút tải lại tới nút xuất JSONL, Enter tải đúng dữ liệu và Space hiển thị lỗi 403 giả. Viền focus 3 px có độ tương phản 6,47:1 với nền, chữ trên nút đạt 8,48:1.
- Bản gộp cục bộ đặt trên `3d7b71c` sau #487. Các thay đổi từ #486 và #487 không đụng 148 đường dẫn trong stash. Giữ cách xác thực, lọc trace, bố cục, nội dung phiên bản và trạng thái phản hồi mới của dev.
- Đã kiểm liên kết nội bộ, thứ tự 28 bước và lịch sử staging. Trong lúc chờ CI trên `3ac04b9`, tự review phát hiện test proxy trượt với `NO_PROXY=127.0.0.1`. Sau khi đặt rõ miền được miễn proxy trong test, `python -m pytest -q tests/test_prompt_overrides.py tests/test_project_ownership.py` đạt 10/10 ca cho từng giá trị `127.0.0.1`, `*` và chuỗi rỗng.
- Kết quả trên `3d7b71c` với Python 3.13 và các gói trong requirements-dev. Lệnh `python -m pytest -q -rs` đạt 4.069 ca, bỏ qua một hợp đồng lịch sử tại `test_harness_reference_experiment.py` và ghi 7 cảnh báo. Ruff đạt trên các tệp Python thay đổi.
- Chrome với hai fixture SQLite tạm đạt 16/16 ca streaming và 50/50 ca mobile ở 320 và 390 px. Đã kiểm focus bằng phím Enter, giữ vị trí đọc khi góp ý lỗi, giữ nội dung sau thử lưu thất bại và mở lại bản lưu mà không gửi thêm yêu cầu AI.
