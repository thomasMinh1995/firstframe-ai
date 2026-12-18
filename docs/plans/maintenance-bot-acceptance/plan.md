# Nghiệm thu và bàn giao FirstFrame Maintenance Bot

## Phạm vi

Tài liệu cho [issue tổng #428](https://github.com/thomasMinh1995/firstframe-ai/issues/428). Một PR nháp từ `docs/maintenance-bot-acceptance` vào `dev`, nền `180612ad270b23ba7fbde9b9127646e7fa4bdf8e`. Dự kiến 180–300 dòng thêm và xóa, tối đa 499 dòng kể cả kế hoạch và [mẫu PR](pr-1-body.md).

Mục tiêu là giúp người vận hành phân biệt dọn staging với đồng bộ phiên bản, biết khi nào phải dừng và truy được bằng chứng của từng tiêu chí. Dùng lại #428 sau khi các phần xây dựng #429–#434 và các task vận hành 01–09 kể cả 04.1 đã đóng. Không thay đổi mã, môi trường, WIF, lịch, quyền ghi hoặc ref được bảo vệ.

## Thứ tự và điều kiện hoàn tất

1. Đối chiếu #447, #448 và #502 với ba lượt triển khai, lịch 24 giờ, kiểm tra lặp, bảo vệ dữ liệu và báo cáo dọn. Tách rõ sự cố mô phỏng khỏi sự kiện thực tế.
2. Kiểm #497, #503, #504, biên nhận, tag, phục hồi hai mốc và CI trên main. Đọc lại trạng thái khóa bằng `python3.13 -B -m deploy.verify_main_rules --check-locked`. Không phát mã duyệt.
3. Cập nhật hướng dẫn ở `deploy/staging/README.md` và `docs/plans/staging-cleanup-bot/sync-main.md`. Gắn liên kết tới hồ sơ nghiệm thu. Kiểm nội dung, đích liên kết, lệnh, trạng thái mặc định và các bước xử lý lỗi.
4. RED/GREEN N/A vì chỉ sửa Markdown. Từ checkout sạch không nạp dotenv, chạy `python3.13 -B -m unittest discover -s deploy/staging/tests` và `GIT_ALLOW_PROTOCOL=file python3.13 -B -m unittest discover -s tests/main_sync`. Không dùng DB hay Docker của staging.
5. Trong `frontend/`, cài theo package-lock với `npm ci`, chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm `git diff --check origin/dev...HEAD`, numstat, các thay đổi và liên kết trên GitHub.
6. Tự review PR và chờ CI trên đúng head. Cập nhật #428 với kết quả kiểm chứng rồi đóng khi đủ bằng chứng. PR tài liệu chờ xác nhận riêng trước khi merge.

## Kết quả kiểm tra tại checkout cách ly

- Checkout chỉ có `backend/.env.example`. Đã tắt tự nạp dotenv. Git cho bộ đồng bộ chỉ dùng giao thức file.
- Staging đạt 73 ca cục bộ, một ca cần Docker của runner dùng riêng. Bộ đồng bộ đạt 42/42. Đã xác minh trạng thái khóa, SHA, biên nhận và 37 liên kết GitHub. Không phát phê duyệt.
- Đã thực thi ví dụ khôi phục trên hai kho bare tạm. Lần kiểm đầu phát hiện Git không giữ tham chiếu đến đối tượng chú thích, nên ví dụ lấy cả ref tag trong kho thử. Kiểm lại không còn object rời. Hai SHA và cây tệp khớp [hồ sơ](acceptance.md).
- CI dự kiến trên PR gồm Checks, trình duyệt mobile và compose vì tài liệu nằm trong `deploy/staging/`. Job deploy chỉ chạy khi push lên dev. Thay đổi Markdown không thuộc bộ lọc PR của workflow đồng bộ.
- Lưu trạng thái review, SHA và liên kết CI của đúng lượt cuối tại [#428](https://github.com/thomasMinh1995/firstframe-ai/issues/428). Chưa có quyết định merge.
