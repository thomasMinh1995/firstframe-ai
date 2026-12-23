# Streaming UI 15 · Gom cập nhật React và bảo vệ vị trí đọc
P0 · Tính năng `feat/stream-preview-renderer` → `dev` từ `15ba4c222100032edd13d9cdccbb039bbe91e5b6`. [Issue #761](https://github.com/thomasMinh1995/firstframe-ai/issues/761) · Sau PR 3 và #756. Dự toán 330 dòng, tổng thêm và xóa dưới 500. [Nghiệm thu](pr-15-body.md).
Tách vùng đọc tạm khỏi trình soạn. Mỗi lượt nhận tối đa 200 khối đã kiểm. Chỉ cập nhật vùng xem một lần mỗi khung hình. Hủy lịch khi tháo vùng đọc. Thu hồi, lỗi, kết thúc sớm, tab ẩn, đổi dự án hoặc lượt khác dọn phần tạm. Trợ lý chỉ nhận dữ liệu trực tiếp từ Workspace ở PR 16.
Dùng cảnh bếp *Vải đầu mùa* từ README và `ScreenplayBlockText`. Trước khối đầu chỉ có tiến độ, khi có nội dung hiện nhãn chưa lưu, khi cuộn lên cho **Theo dõi tiếp**. Dùng màu giấy, viền, chữ, tiêu điểm và font sẵn có. Không tự lấy tiêu điểm, đọc to từng khối hay thêm chuyển động.
## Kiểm tra
Dùng frontend sạch với Node 24, pnpm 11.13.1 và `npm ci`. Trong `frontend`, trỏ `NODE_PATH` đến thư mục có Playwright và chạy các lệnh dưới đây. Bản nền chỉ hiện tiến độ khi truyền một khối thoại. Sau sửa, kiểm thứ tự, đồng hồ giả, callback cũ, kết quả về sớm và tab ẩn. Kiểm bằng React Profiler, bàn phím, cuộn, ngôn ngữ và giảm chuyển động ở 320, 390 và 1280 px.
```sh
OUT="$(mktemp -d)"
node node_modules/typescript-native/bin/tsc --ignoreConfig --rootDir app --outDir "$OUT" --module node16 --moduleResolution node16 --target es2020 --lib esnext,dom,dom.iterable --types node --jsx react-jsx --esModuleInterop --skipLibCheck css.d.ts app/SceneProgress.tsx
NODE_PATH="$PWD/node_modules" node tests/stream-renderer.cjs "$OUT"
node tests/stream-renderer.browser.cjs "$OUT"
```
Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Kiểm `pnpm test:browser:screenplay-mobile` với `backend/tests/ui_workspace_fixture.py`, SQLite tạm, `AUTH_MODE=local`, `PYTHON_DOTENV_DISABLED=1`, không nạp .env. Kiểm `git diff --check origin/dev...HEAD` và `git diff --numstat origin/dev...HEAD` ở gốc. Tự review GitHub và xác nhận mọi job trên SHA cuối.
