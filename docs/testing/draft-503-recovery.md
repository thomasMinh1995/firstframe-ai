# Phục hồi bản nháp khi Gemini trả 503

[Phạm vi và tiêu chí](../plans/ai-reliability-recovery/plan.md) · Nền kiểm tra PR 5 là `430fb4b7`. Chỉ dùng dữ liệu hư cấu. Kết quả dưới đây đo tính đúng của việc tiếp tục, chưa đo độ ổn định của Gemini thật.

## Chạy lại trong checkout cách ly

Không dùng .env hay DB đang làm việc. Cài dependency theo lockfile và requirements-dev.txt. Từ backend chạy với SQLite fixture tạm, đồng hồ giả và HTTP giả.

```sh
PYTHON_DOTENV_DISABLED=1 python -m pytest -q tests/test_draft_recovery_pdf.py tests/test_draft_503_continue.py tests/test_provider_checkpoint_recovery.py
```

Từ frontend chạy với Chrome và Playwright như suite mobile. Khởi động backend bằng `python ../backend/tests/ui_workspace_fixture.py` trên 8034. Đặt FIRSTFRAME_QA_DIRECTORY bằng directory in ra khi fixture sẵn sàng. Build với NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8034 rồi chạy Next trên 127.0.0.1:3034. Nếu cần đổi cổng, đồng bộ cả fixture, CORS, build, DRAFT_TEST_UI và DRAFT_TEST_API.

```sh
node tests/draft-recovery.browser.cjs
```

Ca Chrome giả lập các endpoint draft trên trang Workspace. Thời hạn giả là 4 giây để kiểm UI nhanh. Test provider ở PR 1 kiểm 65 giây, Retry-After và chặn trên 90 giây. API thật cùng giao dịch SQLite được kiểm riêng ở backend.

## Bảng đối soát

| Ca | Lần gửi và trace | Bản nhận và PDF |
|---|---|---|
| Lần lượt từ chối khi đọc ý tưởng, lập kế hoạch, Critic, dàn cảnh, rà dàn cảnh hoặc viết | Mỗi lượt thêm 1 lần gửi, 1 bước lỗi trong trace, lần kế cùng key, dãy bước thành công bằng đối chứng | Khớp thứ tự khối, loại, nhân vật, văn bản và chữ trích từng trang PDF với lượt sạch |
| Từ chối khi rà kịch bản cuối | Có cảnh báo, không nối hoặc chạy lại Writer | Vẫn nhận và xuất đúng bản |
| Tắt cờ, lỗi Writer | Không đề nghị tự nối, dùng tiếp tục tay | Xuất được PDF hai cảnh |
| Hai POST cùng revision | 1 thành công, 1 xung đột, 1 worker | Không gửi trùng |
| Lần nối gặp tiếp 503, 429 hoặc timeout | Không có lần tự nối nữa, timeout giữ chặn kết quả không rõ | Giữ cảnh 1 |
| Chrome nhận lỗi hoặc mất phản hồi POST | Mỗi ca đúng 1 POST continue, không gửi bù | Kiểm riêng ở backend |
| Bỏ qua, tải lại, offline, hủy, tắt cờ lúc chờ | 0 POST continue. Hủy gửi đúng 1 POST cancel | Kiểm riêng ở backend |

Đếm theo từng lần gọi provider giả, so thứ tự trong calls. Trace của provider giả chỉ dùng tên bước và trạng thái failed. Không suy ra thành công từ việc có PDF khi phần rà soát còn thiếu.

## Vận hành khi được phép

- Mặc định tắt. Chỉ thử trên backend staging đã được duyệt bằng `FIRSTFRAME_DRAFT_AUTO_RETRY=true` rồi khởi động lại theo quy trình triển khai. Không cần đổi frontend hay cấu trúc DB. Tắt retry của runner khi kiểm luồng này.
- Chỉ tab tạo lượt còn hiển thị mới có thể tự nối. Khi tới hạn, giao diện đọc lại phiên bản. API kiểm lại quyền và hạn mức trong luồng continue hiện có. Một lần nối có thể chạy tiếp các bước còn lại.
- Dừng khi gửi trùng, vượt trần, sai phiên bản, ghi đè hoặc mất đối soát. Gỡ biến hoặc đặt false và nạp lại backend. Kiểm GET không còn auto_continue_at và POST tự động cũ bị từ chối. Kiểm không có lần tự gửi mới sau 95 giây, tiếp tục tay, mở lại bản đã lưu và so PDF. Không khôi phục đè DB.
- Chưa bật cờ trên dịch vụ dùng chung, chưa chạy lô Gemini thật. Giữ quyết định này tách khỏi việc merge code.
