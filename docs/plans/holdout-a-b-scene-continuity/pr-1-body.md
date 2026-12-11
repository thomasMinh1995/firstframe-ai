Giữ các mốc đã chốt từ Story Plan đến PDF. Dàn cảnh sửa đúng cảnh lỗi, nhận diện lần đầu thực hiện mốc dù cách diễn đạt khác, giữ hành động chuẩn bị và chặn chỉ dẫn hoặc lời thoại lẫn vào phần hành động trước Writer.

Hồi quy đỏ trên `12e29e4` cho Story Plan vượt mốc, hành động lặp và chỉ dẫn lọt. Hồi quy tiếp theo kiểm lần đầu vang, lần chạm và thao tác nằm trong cùng câu với điểm dừng. Các kiểm thử qua sau sửa.

Kiểm bằng pytest, `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check` và 48/48 lượt browser 320/390 px với SQLite tạm. A/B theo metric v1, đối chiếu Langfuse, Dataset và PDF. Chỉ squash khi đạt 5/5 và CI xanh.

Toàn PR có 499 dòng thêm và xóa.

Closes #330
