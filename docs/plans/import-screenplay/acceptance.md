# Nghiệm thu kỹ thuật nhập kịch bản

Đã thử với dữ liệu giả trên localhost, SQLite tạm, Chrome headless và provider giả hoặc tắt. Không gửi bản thảo tới dịch vụ AI. Chưa chạy staging, chưa đo hiệu quả với 5 tác giả. Hai cờ đều mặc định tắt.

## Cách thử

1. Dùng checkout cách ly, không có tệp môi trường tự nạp. Cài `backend/requirements-dev.txt` trong môi trường Python 3.13 riêng và chạy `npm ci` ở frontend. Cài Playwright và Chrome như job browser.
2. Ở backend chạy `PYTHON_DOTENV_DISABLED=1 FIRSTFRAME_SCREENPLAY_IMPORT=true python tests/ui_workspace_fixture.py`. Đặt `FIRSTFRAME_QA_DIRECTORY` bằng thư mục tạm do fixture in ra. Kiểm tra cổng 8034 thuộc đúng fixture. Không dùng DB đang viết.
3. Ở frontend đặt `NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8034`, `NEXT_PUBLIC_ENABLE_UI_LANGUAGE=true` và `NEXT_PUBLIC_SCREENPLAY_IMPORT=true` trước build. Chạy `pnpm typecheck && pnpm lint && pnpm test && pnpm build && git diff --check`. Khởi động Next trên 127.0.0.1 cổng 3034.
4. Trong Workspace mở menu dự án → **Nhập kịch bản** → dán hoặc chọn .txt/.fountain UTF-8 → **Phân tích cấu trúc**. Kiểm tra tên phim, ngôn ngữ, từng đoạn có nhãn cần xem. Đổi loại đoạn hoặc điền tên cảnh và người nói nếu thiếu. Phần chỉ lưu nguồn sẽ không xuất vào PDF.
5. **Xem bản sẽ nhập** → **Xác nhận & tạo dự án**. Thử sửa câu đầu. Từ menu dự án mở **Xem bản gốc**. Ở **Đọc & xuất PDF** chọn bản hiện tại hoặc **Bản đã nhập**. Để khôi phục, chọn **Mở bản đã nhập**, kiểm tra nội dung rồi dùng nút khôi phục của thư viện.
6. Chạy `node tests/screenplay-import.browser.cjs`, `node tests/screenplay-history-restore-link.browser.cjs`, `pnpm run test:browser:screenplay-mobile` trong frontend với NODE_PATH trỏ đến Playwright. Test import tạo dự án và PDF trong fixture. Dừng cả hai dịch vụ sau kiểm thử.

## Phạm vi định dạng

Nhận tiêu đề cảnh Việt/Anh, hành động, tên riêng đứng trước thoại và thoại nhiều dòng. Fountain hỗ trợ ép tiêu đề bằng dấu chấm, hành động bằng ! và người nói bằng @. Tên và thoại trên cùng một dòng có dấu hai chấm cần duyệt. Ghi chú, chỉ dẫn, song thoại và Markdown cần tác giả xem lại. Chưa hỗ trợ định dạng Fountain đầy đủ, PDF, DOCX hoặc FDX đầu vào. Nguồn dán là chuỗi trình duyệt nhận được. Tệp cần UTF-8, tối đa 1 MiB. Giới hạn nội dung 200.000 ký tự và 20.000 dòng.

## Đo trên mẫu tổng hợp v1

[24 mẫu và nhãn](../../../frontend/tests/import-acceptance.cjs) do nhóm triển khai tạo, gồm 4 mẫu văn bản chuẩn, 4 Fountain và 4 mơ hồ mỗi ngôn ngữ. Mỗi nhóm chia đôi. Nhãn ranh giới là dòng đầu cảnh, nhãn thoại là người nói và khoảng dòng bao gồm hai đầu. Tính F1 trước sửa, ngưỡng 0,95 riêng cho từng ngôn ngữ và từng loại. Cột cảnh và thoại tính sau duyệt trên cả 6 mẫu mỗi hàng. TP/FP/FN chỉ tính 4 mẫu chuẩn và Fountain. Nhóm mơ hồ tính riêng số mẫu bị chặn đúng dòng trước quyết định thủ công.

| Tập | Dòng | Cảnh | Thoại | TP/FP/FN cảnh | TP/FP/FN thoại | Mơ hồ cần duyệt |
|---|---:|---:|---:|---:|---:|---:|
| Phát triển VI | 29 | 8 | 6 | 6/0/0 | 5/0/0 | 2/2 |
| Phát triển EN | 32 | 8 | 5 | 6/0/0 | 5/0/0 | 2/2 |
| Giữ riêng VI | 34 | 8 | 6 | 6/0/0 | 5/0/0 | 2/2 |
| Giữ riêng EN | 31 | 8 | 7 | 6/0/0 | 6/0/0 | 2/2 |

F1 cảnh và thoại đều 1,00 trong từng hàng. Không cần sửa trên nhóm chuẩn. Không tinh chỉnh parser theo tập giữ riêng. Khi chạy đầu, test mô phỏng đã gộp hai thao tác chọn loại và nhập tên vào một lần gọi. Đã sửa test để thực hiện tuần tự như giao diện, giữ nguyên nhãn. Bộ nhỏ, cùng người tạo dữ liệu và triển khai, chưa đại diện cho kịch bản thực tế.

### Chạy lại đối chiếu giữa trình duyệt và API

Từ gốc checkout với môi trường Python đã kích hoạt. Mẫu JSON chỉ dùng cho thử nghiệm.

```sh
export PYTHON_DOTENV_DISABLED=1
out=$(mktemp -d)
(
  cd frontend &&
  node node_modules/typescript-native/bin/tsc --ignoreConfig --rootDir app --outDir "$out" \
    --module node16 --moduleResolution node16 --target es2020 --lib esnext,dom,dom.iterable \
    --types node --skipLibCheck app/screenplayImport/review.ts &&
  node tests/import-review.cjs "$out" &&
  node tests/import-acceptance.cjs "$out" "$out/samples.json"
) && (cd backend && python -m scripts.check_import_samples "$out/samples.json")
```

## Bằng chứng theo [plan](plan.md)

- **A1–A3** · 126 dòng có ánh xạ liên tục. 24/24 nguồn, tiêu đề, khối, người nói và văn bản trùng bản duyệt khi dựng lại bằng API. Kiểm tên trùng, tiếng Việt, CR/LF, emoji, BOM, Fountain và phần chỉ lưu nguồn. Giao diện Anh chọn phim Việt. Thẻ ảnh giả trong ghi chú không tạo phần tử ảnh hay request.
- **A4** · Tách, gộp, hoàn tác, IME, quay lại, hủy và thử lỗi PUT 503. Khi lỗi, giữ dự án cũ, 0 POST. Thử lại lưu được ý tưởng cũ trước khi tạo mới.
- **A5–A6** · Test API kiểm chủ giả lập, payload sửa lén, rollback và tranh chấp SQLite. Trình duyệt nhấp đúp chỉ 1 POST, mất phản hồi sau commit rồi tải lại tra được đúng dự án. Phát lại cùng khóa ở thẻ thứ hai nhận HTTP 200 và cùng ID. Kiểm đổi tài khoản qua test transport và hủy signal, chưa thử Google thật.
- **A7** · Kiểm 1280, 320 × 568 và 390 px. Sửa thoại, tự lưu, tải lại, khôi phục v1. Trích chữ 6 PDF, kiểm đúng tên phim, cảnh, người nói và câu thoại theo phiên bản. Xem hai trang render bằng Poppler.
- **A8** · Kiểm 60/61 cảnh, 200/201 khối trong cảnh, 1.000/1.001 khối toàn phim, độ dài văn bản, số dòng, tệp lỗi, 413. Đã sửa kiểm tra thoại cùng dòng và tên quá dài khi gán lại người nói.
- **A9** · Build với cả hai cờ tắt, tạo mới trả 404 và ẩn nút nhập. Dữ liệu đã nhập vẫn đọc nguồn, sửa, tự lưu và xuất PDF đúng câu mới. Thử backup và khôi phục SQLite sang tệp riêng, đủ 24 dự án, tra được kết quả và bản gốc. Đây là kiểm tra chức năng với mẫu nhỏ, chưa đo dung lượng vận hành.

## Bật thử và dừng

Chỉ cân nhắc thử giới hạn sau review phát hành riêng. Cờ frontend cần build lại. Cờ backend đọc lúc xử lý yêu cầu. Kiểm cấu hình bằng `docker compose -f compose.staging.yaml config` trong môi trường giả lập, tránh in cấu hình thật. Khi cần dừng, tắt FIRSTFRAME_SCREENPLAY_IMPORT trước rồi build lại với NEXT_PUBLIC_SCREENPLAY_IMPORT tắt. Giữ bảng nguồn. Đối soát mã tra cứu còn chờ rồi kiểm lịch sử, quyền và PDF trên dữ liệu thử. Không khôi phục đè bản tác giả đang sửa.

Cần thử với tác giả trước khi kết luận về tốc độ và tính dễ dùng, theo mục 6 của plan. Chưa thử với trình đọc màn hình thực hoặc đo hiệu năng trên điện thoại vật lý.

### Môi trường hồi quy

- `python -m pytest -q -n 2 --dist worksteal` với Python 3.13 và requirements-dev đạt 11.230 test, một ca hợp đồng lịch sử được bỏ qua, bảy cảnh báo. Môi trường có sẵn trên máy thiếu Langfuse nên không dùng kết quả từ môi trường đó.
- `pnpm test` đạt 57 bộ. Suite lịch sử đạt 320, 390 và 1440 px. Suite mobile đạt 62/62. Test Playwright dành riêng cho nhập chạy thủ công với cờ bật. Job browser mặc định vẫn chạy với cờ tắt.
