# README song ngữ · Vải đầu mùa

[Issue #552](https://github.com/thomasMinh1995/firstframe-ai/issues/552) · [Nội dung PR](pr-1-body.md)

## Mục tiêu

Người mới có thể viết lại một cảnh bếp, sửa câu thoại và chọn đúng bản tải PDF. Bản tiếng Việt và bản tiếng Anh hướng dẫn cùng một ví dụ. Dùng nhãn tiếng Việt khớp với GIF và giải thích bằng tiếng Anh.

## Phạm vi và thứ tự

1. PR tài liệu độc lập từ `docs/readme-vai-dau-mua` vào `dev`. Baseline `87b05b1e2c3c261e1d1566f2a0344d8eab1421de`. Dự toán 140 dòng thêm và xóa, tính cả kế hoạch và nội dung PR.
2. Giữ GIF của dev, nhãn thao tác, trợ lý, tour và cấu hình xác thực local. Tham khảo [#516](https://github.com/thomasMinh1995/firstframe-ai/pull/516) trên main `87a6c77963f133f4be861d7212020f3862fd0529` cho cảnh bếp, nhập lời thoại và phiên bản công cụ. Lịch sử đã được nối ở [e418782](https://github.com/thomasMinh1995/firstframe-ai/commit/e4187829c2fea9c6d5f6162dd32c66195cb7ef18).
3. Chỉ cập nhật README và hồ sơ PR. Tự review, kiểm CI rồi giữ PR ở dạng nháp. Không sửa GIF, mã ứng dụng, workflow, ruleset hay quyền ghi. Không merge hoặc chạy đồng bộ main.

## Tiêu chí nghiệm thu

- RED/GREEN không áp dụng vì chỉ sửa tài liệu. So sánh sáu bước ở mỗi ngôn ngữ, đối chiếu nhãn trong frontend và các bước GIF lược đi.
- Kiểm các liên kết, tiêu đề, neo nội bộ, ảnh và cú pháp lệnh cài đặt. Đối chiếu phiên bản với CI và chế độ local với mã xác thực. Kiểm blob GIF bằng `git rev-parse origin/dev:docs/assets/vai-dau-mua.gif` và `git hash-object docs/assets/vai-dau-mua.gif`.
- Trong checkout cách ly, chỉ cho phép tệp mẫu `backend/.env.example`. Từ frontend, chạy `npm ci` theo package-lock.json rồi `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`.
- Từ gốc chạy `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD`. Xác minh tổng dưới 500 dòng, kiểm toàn bộ diff, nhận xét và job CI trên đúng SHA.

## Kết quả trước khi mở PR

- Cập nhật nhánh tài liệu từ `b4908a9` đến `87b05b1` sau #551 và kiểm lại trình viết. Trợ lý mở từ **Hướng dẫn sử dụng**. Trong **Viết & sửa**, mở **Bắt đầu từ dàn cảnh nào?** để chọn bản dàn cảnh.
- Hai bản có cùng sáu bước và 20 nhãn khớp với mã giao diện. Kiểm tĩnh tám liên kết, gồm ba neo nội bộ. GitHub Markdown hiển thị hai danh sách sáu mục, một ảnh và hai khối lệnh. Hai khối lệnh không đổi và qua `bash -n`.
- GIF có 23 khung hình, dài 22,35 giây. Git xác nhận cùng blob `fd36c73b9715e601444fef309e698fc30b22f4df` với dev.
- Đã chạy đủ chuỗi kiểm frontend trên cả hai mốc, mỗi lượt qua 42 bộ test và build. Dùng macOS, Node.js 26.0.0, npm 11.12.1 và pnpm 11.13.1. README hướng dẫn theo CI dùng Node.js 24. Không dùng DB hay cấu hình riêng của máy.
- Tổng thay đổi 73 dòng thêm và 32 dòng xóa (105 dòng). Chỉ có README, kế hoạch và nội dung PR.
