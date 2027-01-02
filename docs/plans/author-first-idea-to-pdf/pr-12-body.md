Refs #1024

## Phạm vi

Thêm smoke API do job backend hiện tại tự thu thập qua pytest. Thêm kiểm thử Chrome riêng cho thư viện rỗng, kiểm từng dòng PDF và số lần gọi provider. Cập nhật README, hướng dẫn tour và biên bản M01–M10, A01–A10, X01–X04.

- Nhánh `feat/author-first-release` vào `dev` tại `d22f10d38b080e37fb25d703b256d835da7a6072`. Không thay runtime hoặc cấu hình phát hành.
- Bộ UI chạy trên bản tích hợp cục bộ `e39229a69de7d753e40c7e0988460f35d8859505` có 14 PR trước và các sửa khi ghép. Giữ nguyên các nhánh nguồn. Các SHA và giới hạn được ghi trong [biên bản](docs/plans/author-first-idea-to-pdf/acceptance.md).
- Smoke API dùng trực tiếp hợp đồng hiện có trên dev. Ca khôi phục từng chọn nhầm mục cuối lịch sử khi dựng hai bản trắng. Đã sửa dữ liệu kiểm thử để sửa cùng một bản và tìm đúng snapshot. Không có sửa lỗi runtime.

## Kiểm tra

- Backend dùng Python 3.13, SQLite tạm, tắt dotenv. `python -m pytest -q tests/test_author_first_release.py` đạt 3/3. Đối chiếu văn bản tiếng Việt, tiếng Anh, gợi ý ngôn ngữ mơ hồ và PDF A/B.
- Frontend đã chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- Tại cây tích hợp, chạy từng chế độ theo [cách kiểm](docs/plans/author-first-idea-to-pdf/plan.md). Số liệu của bản tổ hợp tách khỏi CI của PR độc lập.

Chưa phát hành. Chỉ xem xét tích hợp sau khi các PR phụ thuộc và sửa xung đột có mặt trên nhánh đích. Không dùng model trả phí, không triển khai staging, không merge.
