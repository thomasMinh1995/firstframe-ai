Refs #894

## P35 · Giữ yêu cầu duyệt vai sau khi xác nhận thứ tự dòng

- `fix/pdf-column-role-review` → `dev` tại `bbdad63a30979f870aaece87d5b659976e242ae2`. [Kế hoạch P35–P37](p35-p37.md). Dự toán 80–180 dòng. Nền tái hiện `a28ed08c` và nền PR chỉ khác tài liệu.
- Tái hiện trên MIX-2 bằng `node tests/pdf-import.browser.cjs` rồi chạy lại sau sửa. Xác nhận cả hai vị trí vẫn còn hai dòng cần duyệt. Kiểm sửa lại, hoàn tác và điều kiện mở bản cuối.
- Từ frontend chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm giao diện VI/EN, bàn phím, mobile, 26 mẫu PDF và đếm A–E ngoại tuyến. Dừng nếu duyệt sớm, mất chữ hay thay đổi sai vai.
- Head, diff, bằng chứng trước và sau · ___
- Kết quả, giới hạn và kiểm tra sau tích hợp · ___
